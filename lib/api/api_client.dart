/// HTTP client for the MindCare API.
///
/// - Attaches the JWT access token to authenticated requests
/// - On 401 with a stored refresh token, tries one silent refresh + retry
/// - Maps error responses into [ApiException]
library;

import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../config.dart';

class ApiException implements Exception {
  final String message;
  final int? statusCode;

  ApiException(this.message, {this.statusCode});

  @override
  String toString() => message;
}

class ApiClient {
  ApiClient._();

  static final ApiClient instance = ApiClient._();

  final http.Client _http = http.Client();
  static const String _accessKey = 'mindcare_access_token';
  static const String _refreshKey = 'mindcare_refresh_token';

  String? _accessToken;
  String? _refreshToken;

  bool get hasToken => _accessToken != null;

  Future<void> loadStoredTokens() async {
    final prefs = await SharedPreferences.getInstance();
    _accessToken = prefs.getString(_accessKey);
    _refreshToken = prefs.getString(_refreshKey);
  }

  Future<void> _saveTokens(String? access, String? refresh) async {
    _accessToken = access;
    _refreshToken = refresh;
    final prefs = await SharedPreferences.getInstance();
    if (access == null || refresh == null) {
      await prefs.remove(_accessKey);
      await prefs.remove(_refreshKey);
    } else {
      await prefs.setString(_accessKey, access);
      await prefs.setString(_refreshKey, refresh);
    }
  }

  Future<void> storeAuthTokens(String access, String refresh) =>
      _saveTokens(access, refresh);

  Future<void> clearTokens() => _saveTokens(null, null);

  Map<String, String> get _baseHeaders => {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      };

  Map<String, String> get _authHeaders => {
        ..._baseHeaders,
        if (_accessToken != null) 'Authorization': 'Bearer $_accessToken',
      };

  dynamic _decodeBody(http.Response response) {
    if (response.body.isEmpty) return null;
    return jsonDecode(response.body);
  }

  String _errorMessage(http.Response response) {
    try {
      final body = jsonDecode(response.body);
      if (body is Map) {
        final detail = body['detail'];
        if (detail is String) return detail;
        if (detail is Map) return detail.toString();
      }
    } catch (_) {}
    return 'Request failed (${response.statusCode})';
  }

  Future<dynamic> _send(
    Future<http.Response> Function() send, {
    required bool withAuth,
    bool retried = false,
  }) async {
    http.Response response;
    try {
      response = await send();
    } on http.ClientException {
      // Browser/OS-level request failure: server down, CORS blocked, or no
      // route to host (package:http wraps SocketException into this too).
      throw ApiException(
        'Cannot reach the server. Check your connection and that the API is '
        'running at ${AppConfig.apiBaseUrl}.',
      );
    }

    if (response.statusCode >= 200 && response.statusCode < 300) {
      return _decodeBody(response);
    }

    // Access token expired -> silent refresh once, then retry the original call
    if (response.statusCode == 401 && withAuth && !retried && _refreshToken != null) {
      final refreshed = await refreshTokens();
      if (refreshed) {
        return _send(send, withAuth: withAuth, retried: true);
      }
    }

    throw ApiException(_errorMessage(response), statusCode: response.statusCode);
  }

  Future<dynamic> get(
    String path, {
    Map<String, String>? query,
    bool auth = true,
  }) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/api/v1$path').replace(
      queryParameters: query,
    );
    return _send(
      () => _http.get(uri, headers: auth ? _authHeaders : _baseHeaders),
      withAuth: auth,
    );
  }

  Future<dynamic> post(
    String path, {
    Object? body,
    bool auth = true,
  }) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/api/v1$path');
    return _send(
      () => _http.post(
            uri,
            headers: auth ? _authHeaders : _baseHeaders,
            body: body == null ? null : jsonEncode(body),
          ),
      withAuth: auth,
    );
  }

  Future<dynamic> patch(String path, {Object? body}) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/api/v1$path');
    return _send(
      () => _http.patch(uri, headers: _authHeaders, body: jsonEncode(body)),
      withAuth: true,
    );
  }

  Future<dynamic> delete(String path) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/api/v1$path');
    return _send(() => _http.delete(uri, headers: _authHeaders), withAuth: true);
  }

  /// OAuth2 form login (username field carries the email).
  Future<dynamic> loginForm(String email, String password) async {
    final uri = Uri.parse('${AppConfig.apiBaseUrl}/api/v1/auth/login');
    return _send(
      () => _http.post(
            uri,
            headers: {'Content-Type': 'application/x-www-form-urlencoded'},
            body: {'username': email, 'password': password},
          ),
      withAuth: false,
    );
  }

  /// Exchanges the refresh token for a new token pair. Returns success.
  Future<bool> refreshTokens() async {
    if (_refreshToken == null) return false;
    try {
      final response = await _http.post(
        Uri.parse('${AppConfig.apiBaseUrl}/api/v1/auth/refresh'),
        headers: _baseHeaders,
        body: jsonEncode({'refresh_token': _refreshToken}),
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        await _saveTokens(data['access_token'], data['refresh_token']);
        return true;
      }
    } catch (_) {}
    await clearTokens();
    return false;
  }
}
