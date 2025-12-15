
final RegExp plateRegex = RegExp(r'^[A-Z]{3}\d{3}$');

class Validators {
  static String? validatePlate(String? plate) {
    if (plate == null || plate.isEmpty) {
      return 'La placa no puede estar vacía.';
    }
    if (!plateRegex.hasMatch(plate.toUpperCase())) {
      return 'Formato de placa inválido (Esperado: AAA111)';
    }
    return null;
  }

  static String? requiredField(String? value, String fieldName) {
    if (value == null || value.trim().isEmpty) {
      return 'El campo $fieldName es requerido.';
    }
    return null;
  }
}