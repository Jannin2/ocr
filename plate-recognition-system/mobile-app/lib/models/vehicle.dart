
import 'infraction.dart';

class VehicleDetails {
  final String model;
  final String brand;
  final String color;

  VehicleDetails({required this.model, required this.brand, required this.color});

  factory VehicleDetails.fromJson(Map<String, dynamic> json) {
    return VehicleDetails(
      model: json['model'] as String,
      brand: json['brand'] as String,
      color: json['color'] as String,
    );
  }
}

class InfractionQueryResult {
  final String plate;
  final VehicleDetails? vehicleDetails;
  final int totalInfractions;
  final List<Infraction> infractions;

  InfractionQueryResult({
    required this.plate,
    this.vehicleDetails,
    required this.totalInfractions,
    required this.infractions,
  });

  factory InfractionQueryResult.fromJson(Map<String, dynamic> json) {
    final List<dynamic> infractionList = json['infractions'] ?? [];
    return InfractionQueryResult(
      plate: json['plate'] as String,
      vehicleDetails: json['vehicle_details'] != null
          ? VehicleDetails.fromJson(json['vehicle_details'] as Map<String, dynamic>)
          : null,
      totalInfractions: json['total_infractions'] as int,
      infractions: infractionList.map((i) => Infraction.fromJson(i as Map<String, dynamic>)).toList(),
    );
  }
}