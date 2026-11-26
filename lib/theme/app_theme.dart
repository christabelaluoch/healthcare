/// MindCare visual theme — soft lavender surfaces, deep purple primary,
/// gentle green accents (matching the design mockups).
library;

import 'package:flutter/material.dart';

class AppColors {
  static const Color primary = Color(0xFF6C4AB6);
  static const Color primaryDark = Color(0xFF4A2D8F);
  static const Color primaryLight = Color(0xFF9B7EDE);
  static const Color lavender = Color(0xFFF3EFFA);
  static const Color cardWhite = Color(0xFFFFFFFF);
  static const Color textDark = Color(0xFF2E2A3B);
  static const Color textMuted = Color(0xFF8A8598);
  static const Color accentGreen = Color(0xFF7FB77E);
  static const Color accentOrange = Color(0xFFF6B26B);
  static const Color accentPink = Color(0xFFE5989B);
  static const Color success = Color(0xFF4CAF50);
  static const Color danger = Color(0xFFE53935);

  /// Soft mood colors used by the mood selector chips.
  static const Color moodPositive = Color(0xFFFFD166);
  static const Color moodCalm = Color(0xFFA8DADC);
  static const Color moodNeutral = Color(0xFFE0D7F0);
  static const Color moodHeavy = Color(0xFFB8C0FF);
}

ThemeData buildAppTheme() {
  final base = ThemeData(useMaterial3: true, colorScheme: ColorScheme.fromSeed(seedColor: AppColors.primary));

  return base.copyWith(
    scaffoldBackgroundColor: AppColors.lavender,
    colorScheme: base.colorScheme.copyWith(
      primary: AppColors.primary,
      secondary: AppColors.accentGreen,
      surface: AppColors.cardWhite,
      error: AppColors.danger,
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: Colors.transparent,
      foregroundColor: AppColors.textDark,
      elevation: 0,
      centerTitle: true,
    ),
    cardTheme: CardThemeData(
      color: AppColors.cardWhite,
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
    ),
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: AppColors.primary,
        foregroundColor: Colors.white,
        minimumSize: const Size.fromHeight(52),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(26)),
        textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      contentPadding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: BorderSide.none,
      ),
      hintStyle: const TextStyle(color: AppColors.textMuted),
    ),
    textTheme: base.textTheme.apply(
      bodyColor: AppColors.textDark,
      displayColor: AppColors.textDark,
    ),
    chipTheme: base.chipTheme.copyWith(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
    ),
  );
}
