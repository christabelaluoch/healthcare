import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'api/api_client.dart';
import 'providers/auth_provider.dart';
import 'providers/chat_provider.dart';
import 'providers/exercises_provider.dart';
import 'providers/home_provider.dart';
import 'providers/insights_provider.dart';
import 'providers/resources_provider.dart';
import 'providers/support_provider.dart';
import 'screens/auth/login_screen.dart';
import 'screens/auth/onboarding_screen.dart';
import 'screens/auth/register_screen.dart';
import 'screens/home_shell.dart';
import 'screens/mood_checkin/mood_checkin_screen.dart';
import 'screens/insights/insights_screen.dart';
import 'screens/chat/chat_screen.dart';
import 'screens/breathing/breathing_screen.dart';
import 'screens/resources/resources_screen.dart';
import 'screens/resources/resource_detail_screen.dart';
import 'screens/plan/plan_screen.dart';
import 'screens/support/support_help_screen.dart';
import 'screens/profile/profile_screen.dart';
import 'theme/app_theme.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const MindCareApp());
}

class MindCareApp extends StatelessWidget {
  const MindCareApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthProvider()..restoreSession()),
        ChangeNotifierProvider(create: (_) => HomeProvider()),
        ChangeNotifierProvider(create: (_) => InsightsProvider()),
        ChangeNotifierProvider(create: (_) => ChatProvider()),
        ChangeNotifierProvider(create: (_) => ExercisesProvider()),
        ChangeNotifierProvider(create: (_) => ResourcesProvider()),
        ChangeNotifierProvider(create: (_) => SupportProvider()),
      ],
      child: Consumer<AuthProvider>(
        builder: (context, auth, _) {
          return MaterialApp(
            title: 'MindCare',
            debugShowCheckedModeBanner: false,
            theme: buildAppTheme(),
            home: const RootGate(),
            routes: {
              '/onboarding': (_) => const OnboardingScreen(),
              '/login': (_) => const LoginScreen(),
              '/register': (_) => const RegisterScreen(),
              '/home': (_) => const HomeShell(),
              '/mood-checkin': (_) => const MoodCheckinScreen(),
              '/insights': (_) => const InsightsScreen(),
              '/chat': (_) => const ChatScreen(),
              '/breathing': (_) => const BreathingScreen(),
              '/resources': (_) => const ResourcesScreen(),
              '/plan': (_) => const PlanScreen(),
              '/support-help': (_) => const SupportHelpScreen(),
              '/profile': (_) => const ProfileScreen(),
            },
          );
        },
      ),
    );
  }
}

/// Decides the first screen once token restoration completes:
/// logged-in -> Home, otherwise -> Onboarding.
class RootGate extends StatelessWidget {
  const RootGate({super.key});

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();

    if (auth.isRestoring) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator()),
      );
    }

    final loggedIn = ApiClient.instance.hasToken && auth.user != null;
    return loggedIn ? const HomeShell() : const OnboardingScreen();
  }
}
