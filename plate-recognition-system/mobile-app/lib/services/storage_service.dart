
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:plate_recognition_system/models/vehicle.dart';

class StorageService {
  static const String _historyKey = 'query_history';


  Future<void> saveHistoryItem(InfractionQueryResult result) async {
    final prefs = await SharedPreferences.getInstance();
    final List<InfractionQueryResult> history = await loadHistory();

    history.removeWhere((item) => item.plate == result.plate);

    history.insert(0, result);
    

    final List<String> historyJson = history.map((item) => jsonEncode(_toJson(item))).toList();
    await prefs.setStringList(_historyKey, historyJson);
  }

  Future<List<InfractionQueryResult>> loadHistory() async {
    final prefs = await SharedPreferences.getInstance();
    final List<String> historyJson = prefs.getStringList(_historyKey) ?? [];
    
    return historyJson.map((jsonString) {
      final Map<String, dynamic> jsonMap = jsonDecode(jsonString);
      return InfractionQueryResult.fromJson(jsonMap);
    }).toList();
  }

  Future<void> deleteHistoryItem(String plate) async {
    final prefs = await SharedPreferences.getInstance();
    final List<InfractionQueryResult> history = await loadHistory();

    history.removeWhere((item) => item.plate == plate);

    final List<String> historyJson = history.map((item) => jsonEncode(_toJson(item))).toList();
    await prefs.setStringList(_historyKey, historyJson);
  }
  
  Map<String, dynamic> _toJson(InfractionQueryResult result) {
    return {
      'plate': result.plate,
      'total_infractions': result.totalInfractions,
      'infractions': result.infractions.map((i) => {
        'code': i.code,
        'date': i.date.toIso8601String(),
        'city': i.city,
        'details': i.details,
        'status': i.status,
        'amount': i.amount,
      }).toList(),
      'vehicle_details': result.vehicleDetails != null ? {
        'model': result.vehicleDetails!.model,
        'brand': result.vehicleDetails!.brand,
        'color': result.vehicleDetails!.color,
      } : null,
    };
  }
}