/// App-wide configuration.
///
/// API base URL is chosen per platform:
/// - Android emulator uses 10.0.2.2 (the host machine's loopback)
/// - iOS simulator / desktop / web use localhost
/// On a real device, replace with your computer's LAN IP, e.g. http://192.168.x.x:8000
library;

import 'package:flutter/foundation.dart' show kIsWeb;
import 'dart:io' show Platform;

class AppConfig {
  static const String appName = 'MindCare';
  static const String tagline = 'A calmer mind. A happier you.';

  static String get apiBaseUrl {
    if (kIsWeb) return 'http://localhost:8000';
    if (Platform.isAndroid) return 'http://10.0.2.2:8000';
    return 'http://localhost:8000';
  }
}
