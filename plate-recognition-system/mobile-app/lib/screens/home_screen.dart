
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:plate_recognition_system/models/api_response.dart';
import 'package:plate_recognition_system/models/vehicle.dart';
import 'package:plate_recognition_system/screens/results_screen.dart';
import 'package:plate_recognition_system/services/api_service.dart';
import 'package:plate_recognition_system/services/camera_service.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({Key? key}) : super(key: key);

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final ApiService _apiService = ApiService();
  final CameraService _cameraService = CameraService();
  bool _isLoading = false;

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
      ),
    );
  }

  Future<void> _processImage(XFile? imageFile) async {
    if (imageFile == null) return;

    setState(() {
      _isLoading = true;
    });

    try {
      final ApiResponse<InfractionQueryResult> response =
          await _apiService.queryInfractionsByImage(imageFile);

      if (response.success && response.data != null) {
        Navigator.of(context).push(
          MaterialPageRoute(
            builder: (context) => ResultsScreen(result: response.data!),
          ),
        );
      } else {
        _showError(response.message);
      }
    } catch (e) {
      _showError('Error al comunicarse con el servidor: $e');
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Consulta de Infracciones'),
        backgroundColor: Colors.indigo,
        foregroundColor: Colors.white,
      ),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: <Widget>[
              const Text(
                'Verifique el historial de un vehículo',
                style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.indigo),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 10),
              const Text(
                'Tome o suba una foto clara de la placa del vehículo.',
                style: TextStyle(fontSize: 16, color: Colors.grey),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 50),
              
              if (_isLoading)
                const Column(
                  children: [
                    CircularProgressIndicator(),
                    SizedBox(height: 20),
                    Text("Procesando imagen (OCR y Consulta DB)..."),
                  ],
                ),

              const Spacer(),

              ElevatedButton.icon(
                icon: const Icon(Icons.camera_alt),
                label: const Text('Tomar Foto de la Placa', style: TextStyle(fontSize: 18)),
                onPressed: _isLoading ? null : () async {
                  final XFile? photo = await _cameraService.takePhoto();
                  await _processImage(photo);
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.indigo,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 15),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                ),
              ),
              const SizedBox(height: 20),

              OutlinedButton.icon(
                icon: const Icon(Icons.photo_library),
                label: const Text('Subir Imagen de la Galería', style: TextStyle(fontSize: 18)),
                onPressed: _isLoading ? null : () async {
                  final XFile? image = await _cameraService.pickImageFromGallery();
                  await _processImage(image);
                },
                style: OutlinedButton.styleFrom(
                  foregroundColor: Colors.indigo,
                  padding: const EdgeInsets.symmetric(vertical: 15),
                  side: const BorderSide(color: Colors.indigo),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                ),
              ),
              
              const Spacer(),
            ],
          ),
        ),
      ),
    );
  }
}