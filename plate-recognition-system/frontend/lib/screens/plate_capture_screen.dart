

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'dart:io';

import '../services/api_service.dart';
import 'processing_screen.dart';
import 'infraction_results_screen.dart';
import '../models/infraction_model.dart';

class PlateCaptureScreen extends StatefulWidget {
  const PlateCaptureScreen({super.key});

  @override
  State<PlateCaptureScreen> createState() => _PlateCaptureScreenState();
}

class _PlateCaptureScreenState extends State<PlateCaptureScreen> {
  File? _selectedImage;
  final ApiService _apiService = ApiService();

  Future<void> _pickImage(ImageSource source) async {
    final ImagePicker picker = ImagePicker();
    final XFile? image = await picker.pickImage(source: source);

    if (image != null) {
      setState(() {
        _selectedImage = File(image.path);
      });

      _sendImage();
    }
  }

  Future<void> _sendImage() async {
    if (_selectedImage == null) return;
    

    Navigator.of(context).push(
      MaterialPageRoute(builder: (context) => const ProcessingScreen()),
    );
    
    try {

      final response = await _apiService.sendPlateImage(_selectedImage!);
      
      Navigator.of(context).pop();

      if (response['success'] == true && response['data'] != null) {
        final result = InfractionResult.fromJson(response['data']);
        
        Navigator.of(context).push(
          MaterialPageRoute(builder: (context) => InfractionResultsScreen(result: result)),
        );
      } else {

        _showErrorDialog(response['message'] ?? 'Error desconocido del servidor.');
      }
    } catch (e) {
      Navigator.of(context).pop();
      _showErrorDialog('Fallo al conectar con la API: $e');
    }
  }

  void _showErrorDialog(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), duration: const Duration(seconds: 5), backgroundColor: Colors.red),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Paso 1: Captura la placa'),
      ),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: <Widget>[
              if (_selectedImage != null)
                Image.file(_selectedImage!, height: 250)
              else
                Container(
                  height: 250,
                  width: double.infinity,
                  color: Colors.grey[200],
                  child: const Center(
                    child: Text(
                      'Toca para capturar',
                      style: TextStyle(color: Colors.grey, fontSize: 18),
                    )
                  ),
                ),
              
              const SizedBox(height: 40),


              const Text('Toma una foto clara de la placa vehicular. Asegúrate de que esté bien iluminada y enfocada.', textAlign: TextAlign.center,),
              const SizedBox(height: 20),
              

              Row(
                mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                children: [
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: () => _pickImage(ImageSource.camera),
                      icon: const Icon(Icons.camera_alt),
                      label: const Text('Tomar Foto'),
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 15),
                      ),
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () => _pickImage(ImageSource.gallery),
                      icon: const Icon(Icons.upload_file),
                      label: const Text('Subir Imagen'),
                      style: OutlinedButton.styleFrom(
                         padding: const EdgeInsets.symmetric(vertical: 15),
                      ),
                    ),
                  ),
                ],
              ),
              
              const SizedBox(height: 50),
              

              const Text(
                'La imagen será procesada de forma segura y no será almacenada', 
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 12, color: Colors.grey),
              ),
            ],
          ),
        ),
      ),
    );
  }
}