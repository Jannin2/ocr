
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter/foundation.dart';
import 'package:image_picker/image_picker.dart';
import 'package:plate_recognition_system/config/app_config.dart';
import 'package:plate_recognition_system/models/api_response.dart';
import 'package:plate_recognition_system/models/vehicle.dart';

class ApiService {
  final String baseUrl = AppConfig.baseUrl;

  Future<ApiResponse<InfractionQueryResult>> queryInfractionsByImage(XFile imageFile) async {
    final url = Uri.parse('$baseUrl/plates/query');
    
    try {
      if (kDebugMode) {
        print('Iniciando solicitud a: $url');
      }
      
      var request = http.MultipartRequest('POST', url);
      
      request.files.add(await http.MultipartFile.fromPath(
        'image',
        imageFile.path,
      ));

      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);
      
      if (kDebugMode) {
        print('Respuesta HTTP recibida con estado: ${response.statusCode}');
      }

      final Map<String, dynamic> jsonResponse = jsonDecode(response.body);


      if (response.statusCode == 200 || response.statusCode == 404) {
        return ApiResponse<InfractionQueryResult>.fromJson(
          jsonResponse,
          (data) => InfractionQueryResult.fromJson(data),
        );
      } else {
        return ApiResponse.error(
          jsonResponse['message'] ?? 'Error desconocido del servidor.',
          jsonResponse['error'],
        );
      }

    } catch (e) {
      if (kDebugMode) {
        print('Excepción en ApiService: $e');
      }
      return ApiResponse.error(
        'Error de conexión. Asegúrate de que el Backend API está corriendo en ${AppConfig.baseUrl}',
        e.toString(),
      );
    }
  }
}