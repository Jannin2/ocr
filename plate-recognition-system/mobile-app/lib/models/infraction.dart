
class Infraction {
  final String code;
  final DateTime date;
  final String city;
  final String details;
  final String status;
  final double amount;

  Infraction({
    required this.code,
    required this.date,
    required this.city,
    required this.details,
    required this.status,
    required this.amount,
  });

  factory Infraction.fromJson(Map<String, dynamic> json) {
    return Infraction(
      code: json['code'] as String,
      date: DateTime.parse(json['date'] as String),
      city: json['city'] as String,
      details: json['details'] as String,
      status: json['status'] as String,
      amount: (json['amount'] as num).toDouble(),
    );
  }
}