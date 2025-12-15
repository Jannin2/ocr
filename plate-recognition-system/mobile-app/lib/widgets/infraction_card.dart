
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:plate_recognition_system/models/infraction.dart';

class InfractionCard extends StatelessWidget {
  final Infraction infraction;

  const InfractionCard({Key? key, required this.infraction}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final amountFormatter = NumberFormat.currency(locale: 'es_CO', symbol: '\$');

    return Card(
      elevation: 4,
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Código: ${infraction.code}',
                  style: const TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.bold,
                      color: Colors.red),
                ),
                Text(
                  infraction.status,
                  style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                      color: infraction.status.contains('Pendiente') ? Colors.orange : Colors.green),
                ),
              ],
            ),
            const Divider(),
            Text('Monto: ${amountFormatter.format(infraction.amount)}',
                style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
            const SizedBox(height: 8),
            Text('Ciudad: ${infraction.city}', style: const TextStyle(fontSize: 14)),
            Text('Fecha: ${DateFormat('dd/MM/yyyy').format(infraction.date)}',
                style: const TextStyle(fontSize: 14)),
            const SizedBox(height: 10),
            Text(infraction.details, style: const TextStyle(fontSize: 14, fontStyle: FontStyle.italic)),
          ],
        ),
      ),
    );
  }
}