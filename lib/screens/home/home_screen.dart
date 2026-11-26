/// Home dashboard — greeting, mood quick check-in, wellness tools, daily challenge.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/mood.dart';
import '../../providers/auth_provider.dart';
import '../../providers/home_provider.dart';
import '../../theme/app_theme.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  String _greeting() {
    final hour = DateTime.now().hour;
    if (hour < 12) return 'Good morning';
    if (hour < 18) return 'Good afternoon';
    return 'Good evening';
  }

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final home = context.watch<HomeProvider>();

    return SafeArea(
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 24),
        children: [
          // --- Greeting ---
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${_greeting()}, ${auth.user?.displayName ?? 'friend'} 👋',
                      style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
                    ),
                    const Text(
                      'How are you feeling today?',
                      style: TextStyle(color: AppColors.textMuted, fontSize: 14),
                    ),
                  ],
                ),
              ),
              CircleAvatar(
                radius: 22,
                backgroundColor: AppColors.primaryLight.withValues(alpha: 0.3),
                child: const Icon(Icons.person, color: AppColors.primary),
              ),
            ],
          ),
          const SizedBox(height: 20),

          // --- Quick mood row ---
          Card(
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 8),
              child: home.busy
                  ? const Center(child: CircularProgressIndicator())
                  : Row(
                      mainAxisAlignment: MainAxisAlignment.spaceAround,
                      children: [
                        for (final value in ['great', 'happy', 'okay', 'meh', 'sad'])
                          MoodQuickButton(
                            option: MoodOption.byValue(value)!,
                            selected: home.latestMoodToday?.mood == value,
                            onTap: () => home.saveMood(value),
                          ),
                      ],
                    ),
            ),
          ),
          const SizedBox(height: 12),

          // --- Today's feeling banner ---
          _FeelingBanner(mood: home.latestMoodToday?.mood),
          const SizedBox(height: 20),

          // --- Wellness tools ---
          const Text('Your Wellness Tools', style: TextStyle(fontSize: 17, fontWeight: FontWeight.bold)),
          const SizedBox(height: 12),
          GridView.count(
            crossAxisCount: 2,
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            mainAxisSpacing: 12,
            crossAxisSpacing: 12,
            childAspectRatio: 1.5,
            children: [
              _ToolCard(
                icon: Icons.spa_rounded,
                color: AppColors.primaryLight.withValues(alpha: 0.25),
                iconColor: AppColors.primary,
                label: 'Breathing\nExercises',
                onTap: () => Navigator.pushNamed(context, '/breathing'),
              ),
              _ToolCard(
                icon: Icons.menu_book_rounded,
                color: AppColors.accentGreen.withValues(alpha: 0.2),
                iconColor: AppColors.accentGreen,
                label: 'Wellness\nResources',
                onTap: () => Navigator.pushNamed(context, '/resources'),
              ),
              _ToolCard(
                icon: Icons.favorite_rounded,
                color: AppColors.accentPink.withValues(alpha: 0.25),
                iconColor: AppColors.accentPink,
                label: 'Talk to\nMindCare AI',
                onTap: () => Navigator.pushNamed(context, '/chat'),
              ),
              _ToolCard(
                icon: Icons.edit_note_rounded,
                color: AppColors.accentOrange.withValues(alpha: 0.25),
                iconColor: AppColors.accentOrange,
                label: 'Track Your\nMood',
                onTap: () => Navigator.pushNamed(context, '/mood-checkin'),
              ),
            ],
          ),
          const SizedBox(height: 20),

          // --- Daily challenge ---
          _ChallengeCard(),
        ],
      ),
    );
  }
}

class MoodQuickButton extends StatelessWidget {
  final MoodOption option;
  final bool selected;
  final VoidCallback onTap;

  const MoodQuickButton({
    super.key,
    required this.option,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(18),
      onTap: onTap,
      child: Column(
        children: [
          Container(
            width: 48,
            height: 48,
            decoration: BoxDecoration(
              color: selected ? AppColors.primary.withValues(alpha: 0.15) : AppColors.lavender,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(
                color: selected ? AppColors.primary : Colors.transparent,
                width: 2,
              ),
            ),
            child: Center(child: Text(option.emoji, style: const TextStyle(fontSize: 24))),
          ),
          const SizedBox(height: 4),
          Text(option.label, style: const TextStyle(fontSize: 11)),
        ],
      ),
    );
  }
}

class _FeelingBanner extends StatelessWidget {
  final String? mood;

  const _FeelingBanner({this.mood});

  @override
  Widget build(BuildContext context) {
    final positive = mood != null &&
        ['great', 'happy', 'calm'].contains(mood);
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: positive
              ? [AppColors.accentGreen.withValues(alpha: 0.25), Colors.white]
              : [AppColors.primaryLight.withValues(alpha: 0.2), Colors.white],
        ),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        children: [
          Text(mood == null ? '🌱' : (positive ? '🌿' : '💜'), style: const TextStyle(fontSize: 28)),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  mood == null
                      ? 'How are you feeling?'
                      : (positive ? "You're doing great!" : 'Thanks for checking in'),
                  style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                ),
                Text(
                  mood == null
                      ? 'Take a moment for yourself.'
                      : 'Take a moment for yourself today.',
                  style: const TextStyle(color: AppColors.textMuted, fontSize: 12.5),
                ),
              ],
            ),
          ),
          IconButton(
            onPressed: () => Navigator.pushNamed(context, '/insights'),
            icon: const Icon(Icons.chevron_right_rounded, color: AppColors.primary),
          ),
        ],
      ),
    );
  }
}

class _ToolCard extends StatelessWidget {
  final IconData icon;
  final Color color;
  final Color iconColor;
  final String label;
  final VoidCallback onTap;

  const _ToolCard({
    required this.icon,
    required this.color,
    required this.iconColor,
    required this.label,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: InkWell(
        borderRadius: BorderRadius.circular(20),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Container(
                width: 44,
                height: 44,
                decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(14)),
                child: Icon(icon, color: iconColor, size: 24),
              ),
              const SizedBox(height: 8),
              Text(
                label,
                textAlign: TextAlign.center,
                style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600, height: 1.25),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _ChallengeCard extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final home = context.watch<HomeProvider>();
    final challenge = home.challenge;

    return Card(
      child: ListTile(
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        leading: Container(
          width: 46,
          height: 46,
          decoration: BoxDecoration(
            color: AppColors.accentOrange.withValues(alpha: 0.25),
            borderRadius: BorderRadius.circular(14),
          ),
          child: const Icon(Icons.emoji_events_rounded, color: AppColors.accentOrange),
        ),
        title: Text(
          challenge?.title ?? 'Daily Challenge',
          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
        ),
        subtitle: Text(
          challenge?.description ?? 'Come back tomorrow for a new one!',
          style: const TextStyle(fontSize: 12.5),
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
        ),
        trailing: challenge == null
            ? null
            : FilledButton(
                style: FilledButton.styleFrom(
                  backgroundColor: challenge.completedToday
                      ? AppColors.success
                      : AppColors.primary,
                  padding: const EdgeInsets.symmetric(horizontal: 14),
                  minimumSize: const Size(0, 38),
                ),
                onPressed:
                    challenge.completedToday ? null : () => home.completeChallenge(),
                child: Text(
                  challenge.completedToday ? 'Done ✓' : 'Done',
                  style: const TextStyle(fontSize: 13),
                ),
              ),
      ),
    );
  }
}
