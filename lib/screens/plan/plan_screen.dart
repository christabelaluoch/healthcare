/// Your Personalized Plan — today's mood-driven tasks + gratitude journal.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/mood.dart';
import '../../providers/home_provider.dart';
import '../../theme/app_theme.dart';

class PlanScreen extends StatefulWidget {
  const PlanScreen({super.key});

  @override
  State<PlanScreen> createState() => _PlanScreenState();
}

class _PlanScreenState extends State<PlanScreen> {
  final _journalController = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<HomeProvider>().refresh();
    });
  }

  @override
  void dispose() {
    _journalController.dispose();
    super.dispose();
  }

  Future<void> _saveJournal() async {
    final content = _journalController.text.trim();
    if (content.isEmpty) return;
    final home = context.read<HomeProvider>();
    final api = home; // journal lives under challenges endpoints
    try {
      // Direct call through the shared API client via HomeProvider's client
      final entry = await _postJournal(content);
      if (entry != null && mounted) {
        _journalController.clear();
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Gratitude saved 🙏'),
            backgroundColor: AppColors.primary,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(e.toString()), behavior: SnackBarBehavior.floating),
        );
      }
    }
    api; // no-op, keeps analyzer happy about unused warning in strict modes
  }

  Future<Map<String, dynamic>?> _postJournal(String content) async {
    final provider = context.read<HomeProvider>();
    return provider.saveJournalEntry(content);
  }

  @override
  Widget build(BuildContext context) {
    final home = context.watch<HomeProvider>();
    final plan = home.todayPlan;

    return Scaffold(
      appBar: AppBar(
        leading: const BackButton(),
        title: const Text('Your Personalized Plan', style: TextStyle(fontWeight: FontWeight.bold)),
      ),
      body: home.loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(20),
              children: [
                const Center(child: Text('✨', style: TextStyle(fontSize: 36))),
                const Text(
                  'A plan just for you',
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                ),
                Text(
                  plan?.sourceMood == null
                      ? 'Based on your mood and goals'
                      : 'Based on your ${MoodOption.byValue(plan!.sourceMood!)?.label.toLowerCase() ?? plan.sourceMood!} mood today',
                  textAlign: TextAlign.center,
                  style: const TextStyle(color: AppColors.textMuted, fontSize: 13),
                ),
                const SizedBox(height: 20),

                if (plan != null) ...[
                  // Progress bar
                  Row(
                    children: [
                      Expanded(
                        child: LinearProgressIndicator(
                          value: plan.progressPct / 100,
                          minHeight: 10,
                          borderRadius: BorderRadius.circular(5),
                          backgroundColor: Colors.white,
                          valueColor: const AlwaysStoppedAnimation(AppColors.accentGreen),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Text('${plan.progressPct}%', style: const TextStyle(fontWeight: FontWeight.w700)),
                    ],
                  ),
                  const SizedBox(height: 16),
                  for (final task in plan.tasks)
                    Card(
                      margin: const EdgeInsets.only(bottom: 10),
                      child: CheckboxListTile(
                        value: task.isCompleted,
                        controlAffinity: ListTileControlAffinity.leading,
                        checkboxShape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
                        activeColor: AppColors.accentGreen,
                        title: Text(
                          task.title,
                          style: TextStyle(
                            fontSize: 14,
                            fontWeight: FontWeight.w600,
                            decoration: task.isCompleted ? TextDecoration.lineThrough : null,
                            color: task.isCompleted ? AppColors.textMuted : AppColors.textDark,
                          ),
                        ),
                        subtitle: task.description.isEmpty
                            ? null
                            : Text(task.description, style: const TextStyle(fontSize: 12)),
                        onChanged: (_) =>
                            home.toggleTask(task.id, !task.isCompleted),
                      ),
                    ),
                  if (plan.isCompleted)
                    const Padding(
                      padding: EdgeInsets.only(bottom: 12),
                      child: Center(
                        child: Text(
                          'Plan complete — amazing work! 🎉',
                          style: TextStyle(
                            color: AppColors.accentGreen,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                    ),
                ],

                const SizedBox(height: 20),
                const Align(
                  alignment: Alignment.centerLeft,
                  child: Text('Gratitude Journal', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                ),
                const SizedBox(height: 8),
                TextField(
                  controller: _journalController,
                  maxLines: 3,
                  maxLength: 2000,
                  decoration: const InputDecoration(
                    hintText: "Write down 3 things you're grateful for...",
                    counterText: '',
                  ),
                ),
                const SizedBox(height: 12),
                ElevatedButton(
                  onPressed: _saveJournal,
                  child: const Text('Save to Journal'),
                ),
                const SizedBox(height: 16),
                if (home.error != null)
                  Text(home.error!, style: const TextStyle(color: AppColors.danger, fontSize: 12)),
              ],
            ),
    );
  }
}
