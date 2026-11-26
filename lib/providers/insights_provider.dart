/// Mood insights state (week / month / all-time).
library;

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/insight.dart';

class InsightsProvider extends ChangeNotifier {
  final ApiClient _api = ApiClient.instance;

  InsightSummary? summary;
  String period = 'week';
  bool loading = true;
  String? error;

  Future<void> load([String? newPeriod]) async {
    if (newPeriod != null) period = newPeriod;
    loading = true;
    notifyListeners();
    try {
      final data = await _api.get('/insights/summary', query: {'period': period});
      summary = InsightSummary.fromJson(data as Map<String, dynamic>);
    } on ApiException catch (e) {
      error = e.message;
    }
    loading = false;
    notifyListeners();
  }
}
