/// Authentication state: session restore, login, register, logout, profile.
library;

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/user.dart';

class AuthProvider extends ChangeNotifier {
  final ApiClient _api = ApiClient.instance;

  User? user;
  bool isRestoring = true;
  bool busy = false;
  String? error;

  Future<void> restoreSession() async {
    await _api.loadStoredTokens();
    if (!_api.hasToken) {
      isRestoring = false;
      notifyListeners();
      return;
    }
    try {
      final data = await _api.get('/auth/me');
      user = User.fromJson(data as Map<String, dynamic>);
    } on ApiException catch (_) {
      // Refresh already attempted inside ApiClient; token is unusable now.
      user = null;
    }
    isRestoring = false;
    notifyListeners();
  }

  Future<bool> login(String email, String password) async {
    _setBusy();
    try {
      final tokens = await _api.loginForm(email, password) as Map<String, dynamic>;
      await _api.storeAuthTokens(
        tokens['access_token'] as String,
        tokens['refresh_token'] as String,
      );
      final me = await _api.get('/auth/me');
      user = User.fromJson(me as Map<String, dynamic>);
      error = null;
      return true;
    } on ApiException catch (e) {
      error = e.message;
      return false;
    } finally {
      busy = false;
      notifyListeners();
    }
  }

  Future<bool> register({
    required String email,
    required String password,
    String? firstName,
    String? lastName,
  }) async {
    _setBusy();
    try {
      await _api.post(
        '/auth/register',
        body: {
          'email': email,
          'password': password,
          if (firstName != null && firstName.isNotEmpty) 'first_name': firstName,
          if (lastName != null && lastName.isNotEmpty) 'last_name': lastName,
        },
        auth: false,
      );
      error = null;
      // Auto-login right after successful registration
      return login(email, password);
    } on ApiException catch (e) {
      error = e.message;
      busy = false;
      notifyListeners();
      return false;
    }
  }

  Future<void> updateProfile({String? firstName, String? lastName, String? avatarUrl}) async {
    _setBusy();
    try {
      final updated = await _api.patch('/users/me', body: {
        'first_name': ?firstName,
        'last_name': ?lastName,
        'avatar_url': ?avatarUrl,
      });
      user = User.fromJson(updated as Map<String, dynamic>);
      error = null;
    } on ApiException catch (e) {
      error = e.message;
    } finally {
      busy = false;
      notifyListeners();
    }
  }

  Future<void> logout() async {
    await _api.clearTokens();
    user = null;
    notifyListeners();
  }

  void _setBusy() {
    busy = true;
    error = null;
    notifyListeners();
  }
}
