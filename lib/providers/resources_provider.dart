/// Wellness resources state: articles, favorites, toggling.
library;

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/resource.dart';

class ResourcesProvider extends ChangeNotifier {
  final ApiClient _api = ApiClient.instance;

  List<Resource> resources = [];
  final Set<int> favoriteIds = {};
  bool loading = true;
  String? error;
  bool _favoritesLoaded = false;

  bool isFavorite(int resourceId) => favoriteIds.contains(resourceId);

  Future<void> load() async {
    loading = true;
    notifyListeners();
    try {
      final data = await _api.get('/resources') as List;
      resources = data.map((e) => Resource.fromJson(e as Map<String, dynamic>)).toList();

      if (!_favoritesLoaded) {
        final favs = await _api.get('/resources/favorites') as List;
        favoriteIds
          ..clear()
          ..addAll(favs.map((e) => (e as Map<String, dynamic>)['id'] as int));
        _favoritesLoaded = true;
      }
    } on ApiException catch (e) {
      error = e.message;
    }
    loading = false;
    notifyListeners();
  }

  Future<void> toggleFavorite(int resourceId) async {
    final wasFavorite = favoriteIds.contains(resourceId);
    // optimistic update
    wasFavorite ? favoriteIds.remove(resourceId) : favoriteIds.add(resourceId);
    notifyListeners();
    try {
      if (wasFavorite) {
        await _api.delete('/resources/$resourceId/favorite');
      } else {
        await _api.post('/resources/$resourceId/favorite');
      }
    } on ApiException {
      // roll back on failure
      wasFavorite ? favoriteIds.add(resourceId) : favoriteIds.remove(resourceId);
      notifyListeners();
    }
  }
}
