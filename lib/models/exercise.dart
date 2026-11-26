/// Breathing exercise models (mirrors backend ExerciseOut).
library;

class BreathPhase {
  final String phase; // inhale | hold | exhale | hold_empty
  final int seconds;

  const BreathPhase({required this.phase, required this.seconds});

  String get label {
    switch (phase) {
      case 'inhale':
        return 'Breathe In';
      case 'hold':
        return 'Hold';
      case 'exhale':
        return 'Breathe Out';
      case 'hold_empty':
        return 'Hold Empty';
      default:
        return phase;
    }
  }

  factory BreathPhase.fromJson(Map<String, dynamic> json) {
    return BreathPhase(
      phase: json['phase'] as String,
      seconds: json['seconds'] as int,
    );
  }
}

class BreathingExercise {
  final int id;
  final String name;
  final String description;
  final String icon;
  final List<BreathPhase> pattern;

  const BreathingExercise({
    required this.id,
    required this.name,
    required this.description,
    required this.icon,
    required this.pattern,
  });

  int get totalPatternSeconds =>
      pattern.fold(0, (total, phase) => total + phase.seconds);

  factory BreathingExercise.fromJson(Map<String, dynamic> json) {
    return BreathingExercise(
      id: json['id'] as int,
      name: json['name'] as String,
      description: json['description'] as String,
      icon: json['icon'] as String? ?? 'lotus',
      pattern: (json['pattern'] as List)
          .map((e) => BreathPhase.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
