// Basic smoke test for the MindCare app widget tree.
//
// The full app requires a running backend for session restore, so this test
// verifies the theme builder instead (fast, dependency-free).

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:mindcare/theme/app_theme.dart';

void main() {
  test('app theme builds with MindCare branding', () {
    final theme = buildAppTheme();
    expect(theme.scaffoldBackgroundColor, const Color(0xFFF3EFFA));
    expect(theme.colorScheme.primary, const Color(0xFF6C4AB6));
  });
}
