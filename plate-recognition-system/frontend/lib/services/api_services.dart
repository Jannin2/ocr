import 'dart:io';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';

class ApiService {
  final String baseUrl = AppConfig.backendUrl;
  final String ocrUrl = AppConfig.ocrServiceUrl;

  /// MÉTODO PRINCIPAL: Consulta completa (imagen → placa → infracciones)
  Future<Map<String, dynamic>> queryInfractionsByImage(File imageFile) async {
    try {
      print('📤 Enviando imagen al backend: $baseUrl/api/v1/plates/query');

      // Crear multipart request
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/api/v1/plates/query'),
      );

      // Agregar headers
      request.headers.addAll({
        'Accept': 'application/json',
      });

      // Adjuntar imagen con el nombre de campo correcto
      var multipartFile = await http.MultipartFile.fromPath(
        'image', // ⚠️ IMPORTANTE: Debe coincidir con el backend Go
        imageFile.path,
        // filename: 'plate.jpg', // Opcional
      );

      request.files.add(multipartFile);

      print('📦 Archivo adjunto: ${multipartFile.filename} (${multipartFile.length} bytes)');

      // Enviar request con timeout
      var streamedResponse = await request.send().timeout(
        const Duration(seconds: 30),
        onTimeout: () {
          throw Exception('Timeout: El servidor tardó demasiado en responder');
        },
      );

      print('📥 Respuesta recibida: ${streamedResponse.statusCode}');

      // Convertir a Response
      var response = await http.Response.fromStream(streamedResponse);

      print('📄 Body: ${response.body}');

      // Parsear respuesta
      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else if (response.statusCode == 404) {
        var errorData = json.decode(response.body);
        return {
          'success': false,
          'message': errorData['message'] ?? 'No se encontraron datos',
          'error': errorData['error'] ?? 'Not found',
        };
      } else {
        return {
          'success': false,
          'message': 'Error del servidor',
          'error': 'Status code: ${response.statusCode}',
        };
      }
    } on SocketException {
      return {
        'success': false,
        'message': 'Error de conexión',
        'error': 'No se pudo conectar al servidor. Verifica que los servicios estén corriendo.',
      };
    } on TimeoutException {
      return {
        'success': false,
        'message': 'Timeout',
        'error': 'El servidor tardó demasiado en responder',
      };
    } catch (e) {
      print('❌ Error en queryInfractionsByImage: $e');
      return {
        'success': false,
        'message': 'Error inesperado',
        'error': e.toString(),
      };
    }
  }

  /// Detectar placa desde imagen (directo al OCR Service)
  Future<Map<String, dynamic>> detectPlate(File imageFile) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$ocrUrl/api/v1/ocr/detect/'),
      );

      request.files.add(
        await http.MultipartFile.fromPath(
          'file', // OCR Service espera 'file'
          imageFile.path,
        ),
      );

      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        return {
          'success': false,
          'message': 'Error al detectar placa',
          'error': 'Status code: ${response.statusCode}',
        };
      }
    } catch (e) {
      return {
        'success': false,
        'message': 'Error de conexión con OCR',
        'error': e.toString(),
      };
    }
  }

  /// Obtener infracciones por placa
  Future<Map<String, dynamic>> getInfractions(String plate) async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/v1/infractions/$plate'),
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else if (response.statusCode == 404) {
        return {
          'success': true,
          'message': 'No se encontraron infracciones',
          'data': {
            'plate': plate,
            'infractions': [],
            'total': 0,
            'pending': 0,
            'resolved': 0,
          },
        };
      } else {
        return {
          'success': false,
          'message': 'Error al consultar infracciones',
          'error': 'Status code: ${response.statusCode}',
        };
      }
    } catch (e) {
      return {
        'success': false,
        'message': 'Error de conexión',
        'error': e.toString(),
      };
    }
  }

  /// Health check del backend
  Future<bool> checkBackendHealth() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/health'),
      ).timeout(const Duration(seconds: 5));

      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  /// Health check del servicio OCR
  Future<bool> checkOcrHealth() async {
    try {
      final response = await http.get(
        Uri.parse('$ocrUrl/health'),
      ).timeout(const Duration(seconds: 5));

      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }
}

class TimeoutException implements Exception {
  final String message;
  TimeoutException(this.message);

  @override
  String toString() => message;
}