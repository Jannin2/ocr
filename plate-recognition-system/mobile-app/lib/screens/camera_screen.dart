
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:plate_recognition_system/config/theme.dart';
import 'package:plate_recognition_system/services/camera_service.dart';
import 'package:plate_recognition_system/widgets/custom_button.dart';

class CameraScreen extends StatefulWidget {
  const CameraScreen({Key? key}) : super(key: key);

  @override
  State<CameraScreen> createState() => _CameraScreenState();
}

class _CameraScreenState extends State<CameraScreen> {
  final CameraService _cameraService = CameraService();
  XFile? _imageFile;

  @override
  void initState() {
    super.initState();
    _captureImage();
  }

  Future<void> _captureImage() async {
    final XFile? photo = await _cameraService.takePhoto();
    if (photo != null) {
      setState(() {
        _imageFile = photo;
      });
    } else {
      Navigator.of(context).pop();
    }
  }

  void _confirmImage() {
    Navigator.of(context).pop(_imageFile);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Confirmar Placa'),
        backgroundColor: AppTheme.primaryColor,
      ),
      body: _imageFile == null
          ? const Center(child: CircularProgressIndicator())
          : Column(
              children: [
                Expanded(
                  child: Center(
                    child: Image.file(
                      File(_imageFile!.path),
                      fit: BoxFit.contain,
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceAround,
                    children: [
                      Expanded(
                        child: CustomButton(
                          text: 'Reintentar',
                          isPrimary: false,
                          icon: const Icon(Icons.refresh),
                          onPressed: _captureImage,
                        ),
                      ),
                      const SizedBox(width: 15),
                      Expanded(
                        child: CustomButton(
                          text: 'Confirmar',
                          icon: const Icon(Icons.check),
                          onPressed: _confirmImage,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
    );
  }
}