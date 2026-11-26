/// Breathing exercises state: library loading + session completion.
library;

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/exercise.dart';

class ExercisesProvider extends ChangeNotifier {
  final ApiClient _api = ApiClient.instance;

  List<BreathingExercise> exercises = [];
  bool loading = true;
  String? error;

  Future<void> load() async {
    loading = true;
    notifyListeners();
    try {
      final data = await _api.get('/exercises') as List;
      exercises = data.map((e) => BreathingExercise.fromJson(e as Map<String, dynamic>)).toList();
    } on ApiException catch (e) {
      error = e.message;
    }
    loading = false;
    notifyListeners();
  }

  Future<void> completeSession(int exerciseId, int durationSeconds) async {
    try {
      await _api.post('/exercises/$exerciseId/complete', body: {'duration_seconds': durationSeconds});
    } on ApiException catch (e) {
      error = e.message;
      notifyListeners();
    }
  }
}
