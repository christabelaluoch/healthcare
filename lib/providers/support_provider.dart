/// Support directory state: helplines + support centers.
library;

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/support.dart';

class SupportProvider extends ChangeNotifier {
  final ApiClient _api = ApiClient.instance;

  List<Helpline> helplines = [];
  List<SupportCenter> centers = [];
  bool loading = true;
  String? error;

  Future<void> load() async {
    loading = true;
    notifyListeners();
    try {
      final results = await Future.wait([
        _api.get('/support/helplines'),
        _api.get('/support/centers'),
      ]);
      helplines = (results[0] as List)
          .map((e) => Helpline.fromJson(e as Map<String, dynamic>))
          .toList();
      centers = (results[1] as List)
          .map((e) => SupportCenter.fromJson(e as Map<String, dynamic>))
          .toList();
    } on ApiException catch (e) {
      error = e.message;
    }
    loading = false;
    notifyListeners();
  }
}
