/// Home dashboard state: today's mood, plan, and daily challenge.
library;

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/challenge.dart';
import '../models/mood.dart';
import '../models/plan.dart';

class HomeProvider extends ChangeNotifier {
  final ApiClient _api = ApiClient.instance;

  MoodEntry? latestMoodToday;
  WellnessPlan? todayPlan;
  ChallengeToday? challenge;
  bool loading = true;
  bool busy = false;
  String? error;

  Future<void> refresh() async {
    loading = true;
    error = null;
    notifyListeners();
    try {
      final results = await Future.wait([
        _api.get('/moods/today'),
        _api.get('/plans/today'),
        _api.get('/challenges/today'),
      ]);
      final moods = results[0] as List;
      latestMoodToday = moods.isEmpty ? null : MoodEntry.fromJson(moods.first);
      todayPlan = WellnessPlan.fromJson(results[1] as Map<String, dynamic>);
      challenge = ChallengeToday.fromJson(results[2] as Map<String, dynamic>);
    } on ApiException catch (e) {
      error = e.message;
    }
    loading = false;
    notifyListeners();
  }

  /// Save a quick mood check-in from the Home screen.
  Future<bool> saveMood(String mood, {String? note}) async {
    _setBusy();
    try {
      final entry = await _api.post(
        '/moods',
        body: {'mood': mood, if (note != null && note.isNotEmpty) 'note': note},
      );
      latestMoodToday = MoodEntry.fromJson(entry as Map<String, dynamic>);
      return true;
    } on ApiException catch (e) {
      error = e.message;
      return false;
    } finally {
      busy = false;
      notifyListeners();
    }
  }

  /// Toggle a plan task; the backend returns the updated plan with progress.
  Future<void> toggleTask(int taskId, bool completed) async {
    try {
      final updated = await _api.patch('/plans/tasks/$taskId', body: {'is_completed': completed});
      todayPlan = WellnessPlan.fromJson(updated as Map<String, dynamic>);
      notifyListeners();
    } on ApiException catch (e) {
      error = e.message;
      notifyListeners();
    }
  }

  /// Save a gratitude journal entry (challenge domain endpoints).
  Future<Map<String, dynamic>?> saveJournalEntry(String content) async {
    final data = await _api.post('/challenges/journal', body: {'content': content});
    return data as Map<String, dynamic>?;
  }

  Future<void> completeChallenge() async {
    if (challenge == null || challenge!.completedToday) return;
    try {
      await _api.post('/challenges/${challenge!.id}/complete');
      challenge = ChallengeToday(
        id: challenge!.id,
        title: challenge!.title,
        description: challenge!.description,
        icon: challenge!.icon,
        completedToday: true,
      );
      notifyListeners();
    } on ApiException catch (e) {
      error = e.message;
      notifyListeners();
    }
  }

  void _setBusy() {
    busy = true;
    error = null;
    notifyListeners();
  }
}
