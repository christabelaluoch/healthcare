/// Mood Check-In screen — full mood selector + optional note.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/mood.dart';
import '../../providers/home_provider.dart';
import '../../theme/app_theme.dart';

class MoodCheckinScreen extends StatefulWidget {
  const MoodCheckinScreen({super.key});

  @override
  State<MoodCheckinScreen> createState() => _MoodCheckinScreenState();
}

class _MoodCheckinScreenState extends State<MoodCheckinScreen> {
  String? _selectedMood;
  final _noteController = TextEditingController();

  @override
  void initState() {
    super.initState();
    final current = context.read<HomeProvider>().latestMoodToday;
    if (current != null) _selectedMood = current.mood;
  }

  @override
  void dispose() {
    _noteController.dispose();
    super.dispose();
  }

  Future<void> _save() async {
    if (_selectedMood == null) return;
    final home = context.read<HomeProvider>();
    final ok = await home.saveMood(_selectedMood!, note: _noteController.text.trim());
    if (ok && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Mood saved 💜'),
          backgroundColor: AppColors.primary,
          behavior: SnackBarBehavior.floating,
        ),
      );
      Navigator.pop(context);
    }
  }

  @override
  Widget build(BuildContext context) {
    final home = context.watch<HomeProvider>();

    return Scaffold(
      appBar: AppBar(leading: const BackButton()),
      body: SingleChildScrollView(
        padding: const EdgeInsets.symmetric(horizontal: 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Text(
              'Mood Check-In',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            const Text(
              'How are you feeling right now?',
              textAlign: TextAlign.center,
              style: TextStyle(color: AppColors.textMuted),
            ),
            const SizedBox(height: 24),
            GridView.count(
              crossAxisCount: 3,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              mainAxisSpacing: 12,
              crossAxisSpacing: 12,
              childAspectRatio: 0.95,
              children: [
                for (final option in MoodOption.all)
                  _MoodCard(
                    option: option,
                    selected: _selectedMood == option.value,
                    onTap: () => setState(() => _selectedMood = option.value),
                  ),
              ],
            ),
            const SizedBox(height: 24),
            const Align(
              alignment: Alignment.centerLeft,
              child: Text('Add a note (optional)', style: TextStyle(fontWeight: FontWeight.w600)),
            ),
            const SizedBox(height: 8),
            TextField(
              controller: _noteController,
              maxLines: 3,
              maxLength: 500,
              decoration: const InputDecoration(
                hintText: 'e.g. work stress, family...',
                counterText: '',
              ),
            ),
            if (home.error != null)
              Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Text(home.error!, style: const TextStyle(color: AppColors.danger)),
              ),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: (_selectedMood == null || home.busy) ? null : _save,
              child: home.busy
                  ? const SizedBox(
                      height: 22,
                      width: 22,
                      child: CircularProgressIndicator(strokeWidth: 2.4, color: Colors.white),
                    )
                  : const Text('Save My Mood  →'),
            ),
            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }
}

class _MoodCard extends StatelessWidget {
  final MoodOption option;
  final bool selected;
  final VoidCallback onTap;

  const _MoodCard({required this.option, required this.selected, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Card(
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: BorderSide(
          color: selected ? AppColors.primary : Colors.transparent,
          width: 2,
        ),
      ),
      child: InkWell(
        borderRadius: BorderRadius.circular(20),
        onTap: onTap,
        child: Stack(
          children: [
            Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text(option.emoji, style: const TextStyle(fontSize: 34)),
                  const SizedBox(height: 6),
                  Text(option.label, style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600)),
                ],
              ),
            ),
            if (selected)
              const Positioned(
                top: 8,
                right: 8,
                child: Icon(Icons.check_circle_rounded, color: AppColors.primary, size: 22),
              ),
          ],
        ),
      ),
    );
  }
}
