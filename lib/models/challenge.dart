/// Daily challenge + journal models (mirrors backend ChallengeTodayOut / JournalOut).
library;

class ChallengeToday {
  final int id;
  final String title;
  final String description;
  final String icon;
  final bool completedToday;

  const ChallengeToday({
    required this.id,
    required this.title,
    required this.description,
    required this.icon,
    required this.completedToday,
  });

  factory ChallengeToday.fromJson(Map<String, dynamic> json) {
    return ChallengeToday(
      id: json['id'] as int,
      title: json['title'] as String,
      description: json['description'] as String,
      icon: json['icon'] as String? ?? 'trophy',
      completedToday: json['completed_today'] as bool? ?? false,
    );
  }
}

class JournalEntry {
  final int id;
  final int? challengeId;
  final String content;
  final DateTime createdAt;

  const JournalEntry({
    required this.id,
    this.challengeId,
    required this.content,
    required this.createdAt,
  });

  factory JournalEntry.fromJson(Map<String, dynamic> json) {
    return JournalEntry(
      id: json['id'] as int,
      challengeId: json['challenge_id'] as int?,
      content: json['content'] as String,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}
