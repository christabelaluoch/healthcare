/// Mood insights models (mirrors backend InsightSummaryOut).
library;

class TrendPoint {
  final DateTime date;
  final double averageValence;
  final String? dominantMood;

  const TrendPoint({
    required this.date,
    required this.averageValence,
    this.dominantMood,
  });

  factory TrendPoint.fromJson(Map<String, dynamic> json) {
    return TrendPoint(
      date: DateTime.parse(json['date'] as String),
      averageValence: (json['average_valence'] as num).toDouble(),
      dominantMood: json['dominant_mood'] as String?,
    );
  }
}

class MoodCount {
  final String mood;
  final int count;

  const MoodCount({required this.mood, required this.count});

  factory MoodCount.fromJson(Map<String, dynamic> json) {
    return MoodCount(mood: json['mood'] as String, count: json['count'] as int);
  }
}

class InsightSummary {
  final String period;
  final int totalEntries;
  final double averageValence;
  final int streakDays;
  final List<TrendPoint> trendPoints;
  final List<MoodCount> distribution;
  final List<String> insights;

  const InsightSummary({
    required this.period,
    required this.totalEntries,
    required this.averageValence,
    required this.streakDays,
    required this.trendPoints,
    required this.distribution,
    required this.insights,
  });

  factory InsightSummary.fromJson(Map<String, dynamic> json) {
    return InsightSummary(
      period: json['period'] as String,
      totalEntries: json['total_entries'] as int,
      averageValence: (json['average_valence'] as num).toDouble(),
      streakDays: json['streak_days'] as int,
      trendPoints: (json['trend_points'] as List)
          .map((e) => TrendPoint.fromJson(e as Map<String, dynamic>))
          .toList(),
      distribution: (json['distribution'] as List)
          .map((e) => MoodCount.fromJson(e as Map<String, dynamic>))
          .toList(),
      insights: (json['insights'] as List).cast<String>(),
    );
  }
}
