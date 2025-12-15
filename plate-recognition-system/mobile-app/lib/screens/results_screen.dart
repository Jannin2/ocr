
import 'package:flutter/material.dart';
import 'package:plate_recognition_system/models/vehicle.dart';
import 'package:plate_recognition_system/widgets/infraction_card.dart';

class ResultsScreen extends StatelessWidget {
  final InfractionQueryResult result;

  const ResultsScreen({Key? key, required this.result}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Resultado de Consulta'),
        backgroundColor: Colors.indigo,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Colors.indigo.shade50,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.indigo.shade200),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    result.plate,
                    style: TextStyle(
                        fontSize: 32,
                        fontWeight: FontWeight.w900,
                        color: Colors.indigo.shade800),
                  ),
                  const Divider(height: 15),
                  if (result.vehicleDetails != null) ...[
                    Text('Marca: ${result.vehicleDetails!.brand}', style: const TextStyle(fontSize: 16)),
                    Text('Modelo: ${result.vehicleDetails!.model}', style: const TextStyle(fontSize: 16)),
                    Text('Color: ${result.vehicleDetails!.color}', style: const TextStyle(fontSize: 16)),
                  ] else ...[
                    const Text('Detalles del vehículo no registrados.',
                        style: TextStyle(fontSize: 16, fontStyle: FontStyle.italic)),
                  ],
                ],
              ),
            ),
            const SizedBox(height: 20),

            if (result.totalInfractions > 0) ...[
              Text(
                '🚨 Infracciones Encontradas (${result.totalInfractions})',
                style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Colors.red),
              ),
              const SizedBox(height: 10),
              ...result.infractions.map((i) => InfractionCard(infraction: i)).toList(),
            ] else 
              Container(
                alignment: Alignment.center,
                padding: const EdgeInsets.symmetric(vertical: 40),
                child: Column(
                  children: [
                    Icon(Icons.check_circle_outline, size: 80, color: Colors.green.shade700),
                    const SizedBox(height: 10),
                    Text(
                      '¡Felicitaciones!',
                      style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.green.shade700),
                    ),
                    const Text('Este vehículo no tiene infracciones registradas.',
                        style: TextStyle(fontSize: 16)),
                  ],
                ),
              ),
            ]
          ,
        ),
      ),
    );
  }
}