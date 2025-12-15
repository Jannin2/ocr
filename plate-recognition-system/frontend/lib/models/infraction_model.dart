


class Infraction {
  final String type;
  final String status;
  final String date;
  final String details;
  final String severity;
  final String amount;

  Infraction({
    required this.type,
    required this.status,
    required this.date,
    required this.details,
    required this.severity,
    required this.amount,
  });

  factory Infraction.fromJson(Map<String, dynamic> json) {
    return Infraction(
      type: json['type'] as String,
      status: json['status'] as String,
      date: json['date'] as String,
      details: json['details'] as String,
      severity: json['severity'] as String,
      amount: json['amount'] as String,
    );
  }
}

class InfractionResult {
  final String plate;
  final int totalCount;
  final int pendingCount;
  final int resolvedCount;
  final String totalPayment;
  final List<Infraction> infractions;

  InfractionResult({
    required this.plate,
    required this.totalCount,
    required this.pendingCount,
    required this.resolvedCount,
    required this.totalPayment,
    required this.infractions,
  });

  factory InfractionResult.fromJson(Map<String, dynamic> json) {
    var list = json['infractions'] as List;
    List<Infraction> infractionList = list.map((i) => Infraction.fromJson(i)).toList();

    return InfractionResult(
      plate: json['plate'] as String,
      totalCount: json['totalCount'] as int,
      pendingCount: json['pendingCount'] as int,
      resolvedCount: json['resolvedCount'] as int,
      totalPayment: json['totalPayment'] as String,
      infractions: infractionList,
    );
  }
}