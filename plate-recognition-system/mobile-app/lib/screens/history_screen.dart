
import 'package:flutter/material.dart';
import 'package:plate_recognition_system/config/theme.dart';
import 'package:plate_recognition_system/models/vehicle.dart';
import 'package:plate_recognition_system/services/storage_service.dart';
import 'package:plate_recognition_system/widgets/loading_indicator.dart';
import 'package:plate_recognition_system/widgets/error_widget.dart';
import 'package:plate_recognition_system/screens/results_screen.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({Key? key}) : super(key: key);

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  final StorageService _storageService = StorageService();
  Future<List<InfractionQueryResult>>? _historyFuture;

  @override
  void initState() {
    super.initState();
    _loadHistory();
  }

  void _loadHistory() {
    setState(() {
      _historyFuture = _storageService.loadHistory();
    });
  }

  void _deleteItem(InfractionQueryResult item) {
    _storageService.deleteHistoryItem(item.plate).then((_) {
      _loadHistory();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Historial de Consultas'),
        backgroundColor: AppTheme.primaryColor,
      ),
      body: FutureBuilder<List<InfractionQueryResult>>(
        future: _historyFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const LoadingIndicator(message: 'Cargando historial...');
          } else if (snapshot.hasError) {
            return CustomErrorWidget(
              title: 'Error al cargar',
              message: 'No se pudo cargar el historial: ${snapshot.error}',
              onRetry: _loadHistory,
            );
          } else if (!snapshot.hasData || snapshot.data!.isEmpty) {
            return const Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.history, size: 80, color: Colors.grey),
                  SizedBox(height: 10),
                  Text('Aún no tienes consultas guardadas.', style: TextStyle(fontSize: 18)),
                ],
              ),
            );
          } else {
            final history = snapshot.data!;
            return ListView.builder(
              itemCount: history.length,
              itemBuilder: (context, index) {
                final item = history[index];
                return Dismissible(
                  key: Key(item.plate),
                  direction: DismissDirection.endToStart,
                  onDismissed: (direction) => _deleteItem(item),
                  background: Container(
                    color: Colors.red,
                    alignment: Alignment.centerRight,
                    padding: const EdgeInsets.only(right: 20.0),
                    child: const Icon(Icons.delete, color: Colors.white),
                  ),
                  child: ListTile(
                    leading: Icon(
                      item.totalInfractions > 0 ? Icons.gavel : Icons.check_circle_outline,
                      color: item.totalInfractions > 0 ? Colors.red : Colors.green,
                    ),
                    title: Text('Placa: ${item.plate}'),
                    subtitle: Text('Infracciones: ${item.totalInfractions}'),
                    onTap: () {
                      Navigator.of(context).push(MaterialPageRoute(
                        builder: (context) => ResultsScreen(result: item),
                      ));
                    },
                  ),
                );
              },
            );
          }
        },
      ),
    );
  }
}