/// Support tab — helplines you can call + support centers near you.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../providers/support_provider.dart';
import '../../theme/app_theme.dart';

class SupportDirectoryScreen extends StatefulWidget {
  const SupportDirectoryScreen({super.key});

  @override
  State<SupportDirectoryScreen> createState() => _SupportDirectoryScreenState();
}

class _SupportDirectoryScreenState extends State<SupportDirectoryScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<SupportProvider>().load();
    });
  }

  Future<void> _call(String phone) async {
    final uri = Uri(scheme: 'tel', path: phone);
    if (await canLaunchUrl(uri)) {
      await launchUrl(uri);
    }
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<SupportProvider>();

    return SafeArea(
      child: provider.loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.fromLTRB(20, 12, 20, 24),
              children: [
                const Text(
                  "You're not alone 💜",
                  style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
                ),
                const Text(
                  'Reach out whenever you need support.',
                  style: TextStyle(color: AppColors.textMuted, fontSize: 13),
                ),
                const SizedBox(height: 20),

                const Text('Crisis Helplines', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                const SizedBox(height: 10),
                for (final helpline in provider.helplines)
                  Card(
                    margin: const EdgeInsets.only(bottom: 10),
                    child: ListTile(
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                      leading: Container(
                        width: 44,
                        height: 44,
                        decoration: BoxDecoration(
                          color: AppColors.accentGreen.withValues(alpha: 0.18),
                          borderRadius: BorderRadius.circular(13),
                        ),
                        child: const Icon(Icons.call_rounded, color: AppColors.accentGreen),
                      ),
                      title: Text(helpline.name,
                          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
                      subtitle: Text(
                        '${helpline.description}\n${helpline.hours}',
                        style: const TextStyle(fontSize: 11.5, height: 1.3),
                      ),
                      isThreeLine: true,
                      trailing: FilledButton.tonal(
                        style: FilledButton.styleFrom(
                          backgroundColor: AppColors.accentGreen,
                          foregroundColor: Colors.white,
                          minimumSize: const Size(0, 38),
                        ),
                        onPressed: () => _call(helpline.phone),
                        child: Text(helpline.phone, style: const TextStyle(fontSize: 13)),
                      ),
                    ),
                  ),

                const SizedBox(height: 16),
                const Text('Support Centers', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                const SizedBox(height: 10),
                for (final center in provider.centers)
                  Card(
                    margin: const EdgeInsets.only(bottom: 10),
                    child: ListTile(
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                      leading: Container(
                        width: 44,
                        height: 44,
                        decoration: BoxDecoration(
                          color: AppColors.primaryLight.withValues(alpha: 0.2),
                          borderRadius: BorderRadius.circular(13),
                        ),
                        child: const Icon(Icons.place_rounded, color: AppColors.primary),
                      ),
                      title: Text(center.name,
                          style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13.5)),
                      subtitle: Text(
                        '${center.address}\n${center.services}',
                        style: const TextStyle(fontSize: 11.5, height: 1.3),
                      ),
                      isThreeLine: true,
                    ),
                  ),
              ],
            ),
    );
  }
}
