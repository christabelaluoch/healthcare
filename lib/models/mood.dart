/// Mood models (mirrors backend MoodOut / MoodListOut).
library;

/// The unified mood set, with emoji + display names for the selector UI.
class MoodOption {
  final String value;
  final String label;
  final String emoji;

  const MoodOption(this.value, this.label, this.emoji);

  static const List<MoodOption> all = [
    MoodOption('great', 'Great', '😄'),
    MoodOption('happy', 'Happy', '😊'),
    MoodOption('calm', 'Calm', '😌'),
    MoodOption('okay', 'Okay', '🙂'),
    MoodOption('meh', 'Meh', '😐'),
    MoodOption('anxious', 'Anxious', '😰'),
    MoodOption('sad', 'Sad', '🙁'),
    MoodOption('stressed', 'Stressed', '😣'),
    MoodOption('overwhelmed', 'Overwhelmed', '😵'),
  ];

  static MoodOption? byValue(String value) {
    for (final option in all) {
      if (option.value == value) return option;
    }
    return null;
  }
}

class MoodEntry {
  final int id;
  final String mood;
  final int valenceScore;
  final String? note;
  final DateTime createdAt;

  const MoodEntry({
    required this.id,
    required this.mood,
    required this.valenceScore,
    this.note,
    required this.createdAt,
  });

  factory MoodEntry.fromJson(Map<String, dynamic> json) {
    return MoodEntry(
      id: json['id'] as int,
      mood: json['mood'] as String,
      valenceScore: json['valence_score'] as int,
      note: json['note'] as String?,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}

class MoodList {
  final List<MoodEntry> items;
  final int total;

  const MoodList({required this.items, required this.total});

  factory MoodList.fromJson(Map<String, dynamic> json) {
    return MoodList(
      items: (json['items'] as List)
          .map((e) => MoodEntry.fromJson(e as Map<String, dynamic>))
          .toList(),
      total: json['total'] as int,
    );
  }
}
