/// Wellness resource model (mirrors backend ResourceOut).
library;

class Resource {
  final int id;
  final String title;
  final String category;
  final String summary;
  final String content;
  final String icon;
  final int readMinutes;
  final DateTime createdAt;

  const Resource({
    required this.id,
    required this.title,
    required this.category,
    required this.summary,
    required this.content,
    required this.icon,
    required this.readMinutes,
    required this.createdAt,
  });

  factory Resource.fromJson(Map<String, dynamic> json) {
    return Resource(
      id: json['id'] as int,
      title: json['title'] as String,
      category: json['category'] as String,
      summary: json['summary'] as String,
      content: json['content'] as String,
      icon: json['icon'] as String? ?? 'book',
      readMinutes: json['read_minutes'] as int? ?? 3,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}
