/// Support directory models (mirrors backend HelplineOut / SupportCenterOut).
library;

class Helpline {
  final int id;
  final String name;
  final String phone;
  final String description;
  final String hours;

  const Helpline({
    required this.id,
    required this.name,
    required this.phone,
    required this.description,
    required this.hours,
  });

  factory Helpline.fromJson(Map<String, dynamic> json) {
    return Helpline(
      id: json['id'] as int,
      name: json['name'] as String,
      phone: json['phone'] as String,
      description: json['description'] as String,
      hours: json['hours'] as String? ?? '24/7',
    );
  }
}

class SupportCenter {
  final int id;
  final String name;
  final String address;
  final String phone;
  final String city;
  final double lat;
  final double lng;
  final String services;

  const SupportCenter({
    required this.id,
    required this.name,
    required this.address,
    required this.phone,
    required this.city,
    required this.lat,
    required this.lng,
    required this.services,
  });

  factory SupportCenter.fromJson(Map<String, dynamic> json) {
    return SupportCenter(
      id: json['id'] as int,
      name: json['name'] as String,
      address: json['address'] as String,
      phone: json['phone'] as String? ?? '',
      city: json['city'] as String,
      lat: (json['lat'] as num).toDouble(),
      lng: (json['lng'] as num).toDouble(),
      services: json['services'] as String? ?? '',
    );
  }
}
