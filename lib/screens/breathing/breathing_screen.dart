/// Breathing Exercises — library list + full-screen animated breathing player.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/exercise.dart';
import '../../providers/exercises_provider.dart';
import '../../theme/app_theme.dart';

class BreathingScreen extends StatefulWidget {
  const BreathingScreen({super.key});

  @override
  State<BreathingScreen> createState() => _BreathingScreenState();
}

class _BreathingScreenState extends State<BreathingScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ExercisesProvider>().load();
    });
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<ExercisesProvider>();

    return Scaffold(
      appBar: AppBar(
        leading: const BackButton(),
        title: const Text('Breathing Exercise', style: TextStyle(fontWeight: FontWeight.bold)),
      ),
      body: provider.loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(20),
              children: [
                const Text(
                  'Inhale. Exhale. Feel calmer.',
                  style: TextStyle(color: AppColors.textMuted),
                ),
                const SizedBox(height: 16),
                for (final exercise in provider.exercises)
                  Card(
                    margin: const EdgeInsets.only(bottom: 12),
                    child: ListTile(
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                      leading: Container(
                        width: 48,
                        height: 48,
                        decoration: BoxDecoration(
                          color: AppColors.primaryLight.withValues(alpha: 0.2),
                          borderRadius: BorderRadius.circular(14),
                        ),
                        child: const Icon(Icons.spa_rounded, color: AppColors.primary),
                      ),
                      title: Text(exercise.name, style: const TextStyle(fontWeight: FontWeight.w700)),
                      subtitle: Text(
                        exercise.description,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontSize: 12.5),
                      ),
                      trailing: const Icon(Icons.play_circle_fill_rounded,
                          color: AppColors.primary, size: 34),
                      onTap: () => _openPlayer(context, exercise),
                    ),
                  ),
              ],
            ),
    );
  }

  void _openPlayer(BuildContext context, BreathingExercise exercise) {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => BreathingPlayerScreen(exercise: exercise)),
    );
  }
}

/// Full-screen guided breathing animation: scale circle + phase labels.
class BreathingPlayerScreen extends StatefulWidget {
  final BreathingExercise exercise;

  const BreathingPlayerScreen({super.key, required this.exercise});

  @override
  State<BreathingPlayerScreen> createState() => _BreathingPlayerScreenState();
}

class _BreathingPlayerScreenState extends State<BreathingPlayerScreen>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: Duration(seconds: widget.exercise.totalPatternSeconds),
  );

  int _currentCycle = 1;
  static const int _totalCycles = 4;
  bool _playing = true;

  @override
  void initState() {
    super.initState();
    _controller.forward(from: 0);
    _controller.addListener(_onTick);
  }

  void _onTick() {
    final total = widget.exercise.totalPatternSeconds;
    final elapsed = _controller.value * total;
    final cycle = (elapsed ~/ total) + 1;
    final effectiveCycle = ((cycle - 1) % _totalCycles) + 1;
    if (effectiveCycle != _currentCycle) {
      setState(() => _currentCycle = effectiveCycle);
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  /// Which phase of the pattern are we in right now?
  BreathPhase get _currentPhase {
    final elapsed = _controller.value * widget.exercise.totalPatternSeconds;
    var remaining = elapsed % widget.exercise.totalPatternSeconds;
    for (final phase in widget.exercise.pattern) {
      if (remaining < phase.seconds) return phase;
      remaining -= phase.seconds;
    }
    return widget.exercise.pattern.last;
  }

  /// 0..1 progress inside the current phase, for the scaling circle.
  double get _phaseProgress {
    final total = widget.exercise.totalPatternSeconds;
    final elapsed = _controller.value * total;
    var remaining = elapsed % total;
    for (final phase in widget.exercise.pattern) {
      if (remaining < phase.seconds) {
        final target = _currentPhase.phase == 'inhale' || _currentPhase.phase == 'hold'
            ? remaining / phase.seconds
            : 1 - remaining / phase.seconds;
        return target.clamp(0.0, 1.0);
      }
      remaining -= phase.seconds;
    }
    return 0;
  }

  void _togglePause() {
    if (_playing) {
      _controller.stop();
    } else {
      _controller.forward();
    }
    _playing = !_playing;
    setState(() {});
  }

  Future<void> _finish() async {
    final seconds = (_controller.value * widget.exercise.totalPatternSeconds).round();
    await context.read<ExercisesProvider>().completeSession(
          widget.exercise.id,
          seconds > 0 ? seconds : widget.exercise.totalPatternSeconds,
        );
    if (mounted) Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    final phase = _currentPhase;
    final progress = _phaseProgress;
    final scale = 0.55 + 0.45 * progress;

    return Scaffold(
      appBar: AppBar(
        leading: IconButton(
          icon: const BackButton(),
          onPressed: _finish, // finishing logs the session duration
        ),
        title: Text(widget.exercise.name, style: const TextStyle(fontWeight: FontWeight.bold)),
      ),
      body: Column(
        children: [
          const SizedBox(height: 8),
          const Text(
            'Inhale. Exhale. Feel calmer.',
            style: TextStyle(color: AppColors.textMuted),
          ),
          Expanded(
            child: Center(
              child: Stack(
                alignment: Alignment.center,
                children: [
                  // Outer halo
                  Container(
                    width: 260,
                    height: 260,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: AppColors.primaryLight.withValues(alpha: 0.15),
                    ),
                  ),
                  Container(
                    width: 210,
                    height: 210,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: AppColors.primaryLight.withValues(alpha: 0.22),
                    ),
                  ),
                  // Breathing circle (scales with the phase)
                  AnimatedBuilder(
                    animation: _controller,
                    builder: (context, _) {
                      return Container(
                        width: 160 * scale + 40,
                        height: 160 * scale + 40,
                        decoration: const BoxDecoration(
                          shape: BoxShape.circle,
                          gradient: LinearGradient(
                            colors: [AppColors.primaryLight, AppColors.primary],
                          ),
                        ),
                        child: Center(
                          child: Icon(
                            _playing ? Icons.pause_rounded : Icons.play_arrow_rounded,
                            color: Colors.white,
                            size: 44,
                          ),
                        ),
                      );
                    },
                  ),
                  // Tap target over the circle
                  GestureDetector(
                    onTap: _togglePause,
                    child: Container(width: 220, height: 220, color: Colors.transparent),
                  ),
                ],
              ),
            ),
          ),
          Text(
            phase.label,
            style: const TextStyle(fontSize: 26, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 4),
          Text(
            'for ${phase.seconds} seconds',
            style: const TextStyle(color: AppColors.textMuted),
          ),
          const SizedBox(height: 12),
          Text('$_currentCycle / $_totalCycles', style: const TextStyle(fontWeight: FontWeight.w600)),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 48, vertical: 16),
            child: LinearProgressIndicator(
              value: progress,
              minHeight: 8,
              borderRadius: BorderRadius.circular(4),
              backgroundColor: Colors.white,
              valueColor: const AlwaysStoppedAnimation(AppColors.primary),
            ),
          ),
          Container(
            margin: const EdgeInsets.fromLTRB(20, 0, 20, 28),
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(16),
            ),
            child: const Row(
              children: [
                Icon(Icons.spa_rounded, color: AppColors.primary, size: 20),
                SizedBox(width: 10),
                Expanded(
                  child: Text(
                    'This exercise can help reduce stress and anxiety.',
                    style: TextStyle(fontSize: 12.5, color: AppColors.textMuted),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
