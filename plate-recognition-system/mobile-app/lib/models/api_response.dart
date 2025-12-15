

import 'package:flutter/foundation.dart';

class ApiResponse<T> {
  final bool success;
  final String message;
  final T? data;
  final dynamic error;

  ApiResponse({
    required this.success,
    required this.message,
    this.data,
    this.error,
  });

  factory ApiResponse.fromJson(Map<String, dynamic> json, T Function(dynamic) dataConverter) {
    T? convertedData;
    if (json['data'] != null && json['success'] == true) {
      try {
        convertedData = dataConverter(json['data']);
      } catch (e) {
        if (kDebugMode) {
          print('Error al convertir los datos: $e');
        }
      }
    }

    return ApiResponse<T>(
      success: json['success'] as bool,
      message: json['message'] as String,
      data: convertedData,
      error: json['error'],
    );
  }

  factory ApiResponse.error(String message, [dynamic errorDetails]) {
    return ApiResponse<T>(
      success: false,
      message: message,
      error: errorDetails,
    );
  }
}