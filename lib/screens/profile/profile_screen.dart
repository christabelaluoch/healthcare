/// Profile tab — user info, quick links, logout.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/user.dart';
import '../../providers/auth_provider.dart';
import '../../theme/app_theme.dart';

class ProfileScreen extends StatelessWidget {
  final User? user;

  const ProfileScreen({super.key, this.user});

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthProvider>();
    final effectiveUser = user ?? auth.user;

    return SafeArea(
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 24, 20, 24),
        children: [
          Center(
            child: Column(
              children: [
                CircleAvatar(
                  radius: 44,
                  backgroundColor: AppColors.primary.withValues(alpha: 0.14),
                  child: const Icon(Icons.person_rounded, size: 44, color: AppColors.primary),
                ),
                const SizedBox(height: 12),
                Text(
                  effectiveUser?.displayName ?? 'MindCare user',
                  style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                ),
                Text(
                  effectiveUser?.email ?? '',
                  style: const TextStyle(color: AppColors.textMuted, fontSize: 13),
                ),
              ],
            ),
          ),
          const SizedBox(height: 28),
          _SectionCard(
            children: [
              _Tile(
                icon: Icons.edit_rounded,
                label: 'Edit Profile',
                onTap: () => _showEditSheet(context, auth),
              ),
              _Tile(
                icon: Icons.map_rounded,
                label: 'Your Personalized Plan',
                onTap: () => Navigator.pushNamed(context, '/plan'),
              ),
              _Tile(
                icon: Icons.favorite_outline_rounded,
                label: 'Support & Help',
                onTap: () => Navigator.pushNamed(context, '/support-help'),
              ),
            ],
          ),
          const SizedBox(height: 16),
          _SectionCard(
            children: [
              _Tile(
                icon: Icons.logout_rounded,
                label: 'Sign Out',
                color: AppColors.danger,
                onTap: () async {
                  final confirmed = await showDialog<bool>(
                    context: context,
                    builder: (ctx) => AlertDialog(
                      title: const Text('Sign out?'),
                      content: const Text('You can sign back in anytime.'),
                      actions: [
                        TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
                        TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Sign Out')),
                      ],
                    ),
                  );
                  if (confirmed == true && context.mounted) {
                    await context.read<AuthProvider>().logout();
                    if (context.mounted) {
                      Navigator.pushNamedAndRemoveUntil(context, '/onboarding', (route) => false);
                    }
                  }
                },
              ),
            ],
          ),
          const SizedBox(height: 24),
          const Center(
            child: Text(
              'MindCare v0.1.0 · Your data stays private',
              style: TextStyle(color: AppColors.textMuted, fontSize: 11.5),
            ),
          ),
        ],
      ),
    );
  }

  void _showEditSheet(BuildContext context, AuthProvider auth) {
    final firstController = TextEditingController(text: auth.user?.firstName ?? '');
    final lastController = TextEditingController(text: auth.user?.lastName ?? '');

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
      ),
      builder: (sheetContext) => Padding(
        padding: EdgeInsets.fromLTRB(
          24,
          24,
          24,
          24 + MediaQuery.of(sheetContext).viewInsets.bottom,
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Text('Edit Profile', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 16),
            TextField(
              controller: firstController,
              decoration: const InputDecoration(hintText: 'First name'),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: lastController,
              decoration: const InputDecoration(hintText: 'Last name'),
            ),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: () async {
                await auth.updateProfile(
                  firstName: firstController.text.trim(),
                  lastName: lastController.text.trim(),
                );
                if (sheetContext.mounted) Navigator.pop(sheetContext);
              },
              child: const Text('Save'),
            ),
          ],
        ),
      ),
    );
  }
}

class _SectionCard extends StatelessWidget {
  final List<Widget> children;

  const _SectionCard({required this.children});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Column(children: children),
    );
  }
}

class _Tile extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color? color;
  final VoidCallback onTap;

  const _Tile({required this.icon, required this.label, this.color, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: Icon(icon, color: color ?? AppColors.primary),
      title: Text(
        label,
        style: TextStyle(
          fontSize: 14,
          fontWeight: FontWeight.w600,
          color: color ?? AppColors.textDark,
        ),
      ),
      trailing: const Icon(Icons.chevron_right_rounded, color: AppColors.textMuted),
      onTap: onTap,
    );
  }
}
