
import 'package:flutter/material.dart';
import '../models/infraction_model.dart';
import 'plate_capture_screen.dart';

class InfractionResultsScreen extends StatelessWidget {
  final InfractionResult result;

  const InfractionResultsScreen({super.key, required this.result});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Paso 3: Resultados'),
        automaticallyImplyLeading: false,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: <Widget>[
            _buildPlateHeader(context),
            const SizedBox(height: 24),
            _buildSummaryCards(),
            const SizedBox(height: 24),
            _buildTotalPayment(),
            const SizedBox(height: 32),
            _buildInfractionHistory(),
            const SizedBox(height: 20),
            _buildNewQueryButton(context),
            const SizedBox(height: 20),
            _buildDisclaimer(),
          ],
        ),
      ),
    );
  }

  Widget _buildPlateHeader(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Placa detectada:',
          style: TextStyle(fontSize: 16, color: Colors.grey),
        ),
        const SizedBox(height: 4),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
          decoration: BoxDecoration(
            color: Colors.blue.shade50,
            borderRadius: BorderRadius.circular(8),
            border: Border.all(color: Colors.blue, width: 2),
          ),
          child: Text(
            result.plate,
            style: const TextStyle(
              fontSize: 32,
              fontWeight: FontWeight.bold,
              color: Colors.black,
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildSummaryCards() {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceAround,
      children: [
        _summaryCard('Total', result.totalCount.toString(), Colors.blue),
        _summaryCard('Pendientes', result.pendingCount.toString(), Colors.red),
        _summaryCard('Resueltas', result.resolvedCount.toString(), Colors.green),
      ],
    );
  }

  Widget _summaryCard(String title, String count, Color color) {
    return Column(
      children: [
        Text(
          count,
          style: TextStyle(
            fontSize: 34,
            fontWeight: FontWeight.bold,
            color: color,
          ),
        ),
        Text(
          title,
          style: const TextStyle(fontSize: 16, color: Colors.grey),
        ),
      ],
    );
  }


  Widget _buildTotalPayment() {
    return Container(
      padding: const EdgeInsets.all(16.0),
      decoration: BoxDecoration(
        color: Colors.orange.shade50,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: Colors.orange),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          const Text(
            'Total a pagar:',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
          ),
          Text(
            result.totalPayment,
            style: const TextStyle(
              fontSize: 22,
              fontWeight: FontWeight.w900,
              color: Colors.orange,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildInfractionHistory() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          'Historial de Infracciones',
          style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 8),
        ...result.infractions.map((infraction) => _buildInfractionTile(infraction)).toList(),
      ],
    );
  }

  Widget _buildInfractionTile(Infraction infraction) {
    Color statusColor;
    if (infraction.status == 'Pendiente') {
      statusColor = Colors.red;
    } else if (infraction.status == 'Pagada') {
      statusColor = Colors.green;
    } else {
      statusColor = Colors.blue;
    }

    return Card(
      margin: const EdgeInsets.only(bottom: 15),
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(12.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Flexible(
                  child: Text(
                    infraction.type,
                    style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                  ),
                ),
                Text(
                  infraction.status,
                  style: TextStyle(color: statusColor, fontWeight: FontWeight.bold),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text('Fecha: ${infraction.date}', style: const TextStyle(color: Colors.grey)),
            Text(infraction.details),
            const Divider(height: 15),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  infraction.severity,
                  style: const TextStyle(fontWeight: FontWeight.w500),
                ),
                Text(
                  infraction.amount,
                  style: const TextStyle(fontWeight: FontWeight.bold, color: Colors.black87),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }


  Widget _buildNewQueryButton(BuildContext context) {
    return Center(
      child: ElevatedButton(
        onPressed: () {

          Navigator.of(context).pushAndRemoveUntil(
            MaterialPageRoute(builder: (context) => const PlateCaptureScreen()),
            (Route<dynamic> route) => false,
          );
        },
        style: ElevatedButton.styleFrom(
          backgroundColor: Colors.blue.shade900,
          minimumSize: const Size(double.infinity, 50),
          padding: const EdgeInsets.symmetric(vertical: 15),
        ),
        child: const Text('Nueva Consulta', style: TextStyle(fontSize: 18, color: Colors.white)),
      ),
    );
  }


  Widget _buildDisclaimer() {
    return const Padding(
      padding: EdgeInsets.only(top: 10),
      child: Text(
        'Esta información es de carácter preventivo. Para verificar el estado oficial de las infracciones, consulta con las autoridades de tránsito correspondientes. '
        'Esta herramienta es de uso preventivo e informativo. Protegemos tus datos según la Ley 1581 de 2012',
        textAlign: TextAlign.center,
        style: TextStyle(fontSize: 12, color: Colors.grey),
      ),
    );
  }
}