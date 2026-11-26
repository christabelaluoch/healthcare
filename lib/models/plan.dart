/// Personalized plan models (mirrors backend PlanOut / PlanTaskOut).
library;

class PlanTask {
  final int id;
  final String title;
  final String description;
  final String taskType;
  final int position;
  final bool isCompleted;
  final DateTime? completedAt;

  const PlanTask({
    required this.id,
    required this.title,
    required this.description,
    required this.taskType,
    required this.position,
    required this.isCompleted,
    this.completedAt,
  });

  factory PlanTask.fromJson(Map<String, dynamic> json) {
    return PlanTask(
      id: json['id'] as int,
      title: json['title'] as String,
      description: json['description'] as String? ?? '',
      taskType: json['task_type'] as String? ?? 'general',
      position: json['position'] as int? ?? 0,
      isCompleted: json['is_completed'] as bool? ?? false,
      completedAt: json['completed_at'] == null
          ? null
          : DateTime.parse(json['completed_at'] as String),
    );
  }
}

class WellnessPlan {
  final int id;
  final DateTime planDate;
  final String? sourceMood;
  final int progressPct;
  final String status;
  final List<PlanTask> tasks;

  const WellnessPlan({
    required this.id,
    required this.planDate,
    this.sourceMood,
    required this.progressPct,
    required this.status,
    required this.tasks,
  });

  bool get isCompleted => status == 'completed';

  factory WellnessPlan.fromJson(Map<String, dynamic> json) {
    return WellnessPlan(
      id: json['id'] as int,
      planDate: DateTime.parse(json['plan_date'] as String),
      sourceMood: json['source_mood'] as String?,
      progressPct: json['progress_pct'] as int,
      status: json['status'] as String,
      tasks: (json['tasks'] as List)
          .map((e) => PlanTask.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
