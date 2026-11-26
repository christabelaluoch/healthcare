/// Support & Help screen (route '/support-help') — heart art + quick actions.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../providers/support_provider.dart';
import '../../theme/app_theme.dart';

class SupportHelpScreen extends StatefulWidget {
  const SupportHelpScreen({super.key});

  @override
  State<SupportHelpScreen> createState() => _SupportHelpScreenState();
}

class _SupportHelpScreenState extends State<SupportHelpScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<SupportProvider>().load();
    });
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<SupportProvider>();
    final emergency = provider.helplines.isEmpty
        ? null
        : provider.helplines.firstWhere(
            (h) => h.phone == '112',
            orElse: () => provider.helplines.first,
          );

    return Scaffold(
      appBar: AppBar(leading: const BackButton()),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          const SizedBox(height: 8),
          const Center(child: Text('💜🤲', style: TextStyle(fontSize: 54))),
          const SizedBox(height: 12),
          const Text(
            'Support & Help',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
          ),
          const Text(
            "You're not alone.\nReach out whenever you need support.",
            textAlign: TextAlign.center,
            style: TextStyle(color: AppColors.textMuted, height: 1.4),
          ),
          const SizedBox(height: 28),

          // --- Call 112 ---
          if (emergency != null)
            Card(
              child: ListTile(
                leading: Container(
                  width: 46,
                  height: 46,
                  decoration: BoxDecoration(
                    color: AppColors.accentGreen.withValues(alpha: 0.2),
                    borderRadius: BorderRadius.circular(14),
                  ),
                  child: const Icon(Icons.call_rounded, color: AppColors.accentGreen),
                ),
                title: Text(emergency.phone,
                    style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 17)),
                subtitle: Text(emergency.description, style: const TextStyle(fontSize: 12.5)),
                trailing: const Icon(Icons.chevron_right_rounded),
                onTap: () => launchUrl(Uri(scheme: 'tel', path: emergency.phone)),
              ),
            ),
          const SizedBox(height: 12),

          // --- Chat with a counselor (info card) ---
          Card(
            child: ListTile(
              leading: Container(
                width: 46,
                height: 46,
                decoration: BoxDecoration(
                  color: AppColors.primaryLight.withValues(alpha: 0.2),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: const Icon(Icons.chat_rounded, color: AppColors.primary),
              ),
              title: const Text('Chat with a Counselor',
                  style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5)),
              subtitle: const Text(
                'Professional support is available 9am - 5pm.\n(Call coming in a future update)',
                style: TextStyle(fontSize: 12),
              ),
            ),
          ),
          const SizedBox(height: 12),

          // --- Find a support center ---
          Card(
            child: ListTile(
              leading: Container(
                width: 46,
                height: 46,
                decoration: BoxDecoration(
                  color: AppColors.accentOrange.withValues(alpha: 0.22),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: const Icon(Icons.place_rounded, color: AppColors.accentOrange),
              ),
              title: const Text('Find a Support Center',
                  style: TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5)),
              subtitle: const Text('Browse centers near you.', style: TextStyle(fontSize: 12)),
              trailing: const Icon(Icons.chevron_right_rounded),
              onTap: () {
                // Pop back to the shell and jump to the Support tab is complex;
                // simplest reliable path: open the directory screen.
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) => const _CenterListView(),
                  ),
                );
              },
            ),
          ),
          const SizedBox(height: 24),
          FilledButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Go Back Home'),
          ),
        ],
      ),
    );
  }
}

class _CenterListView extends StatelessWidget {
  const _CenterListView();

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<SupportProvider>();
    return Scaffold(
      appBar: AppBar(
        leading: const BackButton(),
        title: const Text('Support Centers', style: TextStyle(fontWeight: FontWeight.bold)),
      ),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          for (final center in provider.centers)
            Card(
              margin: const EdgeInsets.only(bottom: 10),
              child: ListTile(
                title: Text(center.name, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13.5)),
                subtitle: Text('${center.address}\n${center.services}',
                    style: const TextStyle(fontSize: 11.5, height: 1.3)),
                isThreeLine: true,
              ),
            ),
        ],
      ),
    );
  }
}
