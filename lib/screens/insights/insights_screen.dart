/// Mood Insights — period tabs, trend line chart, positive banner, top insights.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/insight.dart';
import '../../models/mood.dart';
import '../../providers/insights_provider.dart';
import '../../theme/app_theme.dart';

class InsightsScreen extends StatefulWidget {
  final bool embedded; // true when shown inside the bottom-nav shell

  const InsightsScreen({super.key, this.embedded = false});

  @override
  State<InsightsScreen> createState() => _InsightsScreenState();
}

class _InsightsScreenState extends State<InsightsScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<InsightsProvider>().load();
    });
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<InsightsProvider>();
    final summary = provider.summary;

    return SafeArea(
      child: ListView(
        padding: EdgeInsets.fromLTRB(20, widget.embedded ? 12 : 4, 20, 24),
        children: [
          Row(
            children: [
              if (!widget.embedded) const BackButton(),
              Expanded(
                child: Center(
                  child: Text(
                    'Mood Insights',
                    style: TextStyle(
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                      color: widget.embedded ? AppColors.textDark : null,
                    ),
                  ),
                ),
              ),
              if (!widget.embedded) const SizedBox(width: 48),
            ],
          ),
          const SizedBox(height: 16),

          // --- Period tabs ---
          Row(
            children: [
              for (final entry in {
                'week': 'This Week',
                'month': 'This Month',
                'all': 'All Time',
              }.entries)
                Expanded(
                  child: GestureDetector(
                    onTap: () => provider.load(entry.key),
                    child: Container(
                      padding: const EdgeInsets.symmetric(vertical: 10),
                      decoration: BoxDecoration(
                        color: provider.period == entry.key
                            ? AppColors.primary
                            : Colors.white,
                        borderRadius: BorderRadius.circular(14),
                      ),
                      child: Text(
                        entry.value,
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontSize: 13,
                          fontWeight: FontWeight.w600,
                          color: provider.period == entry.key
                              ? Colors.white
                              : AppColors.textMuted,
                        ),
                      ),
                    ),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 20),

          if (provider.loading)
            const Padding(
              padding: EdgeInsets.all(48),
              child: Center(child: CircularProgressIndicator()),
            )
          else if (summary == null)
            const Padding(
              padding: EdgeInsets.all(32),
              child: Center(child: Text('Could not load insights')),
            )
          else ...[
            // --- Trend chart ---
            Card(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 20, 16, 12),
                child: summary.trendPoints.isEmpty
                    ? const SizedBox(
                        height: 140,
                        child: Center(
                          child: Text(
                            'No check-ins yet this period.\nSave a mood to see your trend 💜',
                            textAlign: TextAlign.center,
                            style: TextStyle(color: AppColors.textMuted, height: 1.5),
                          ),
                        ),
                      )
                    : TrendChart(points: summary.trendPoints),
              ),
            ),
            const SizedBox(height: 16),

            // --- Streak / positivity banner ---
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: AppColors.primary.withValues(alpha: 0.1),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Row(
                children: [
                  const Icon(Icons.bar_chart_rounded, color: AppColors.primary, size: 30),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      summary.averageValence >= 3.5 && summary.totalEntries > 0
                          ? "You've been feeling positive this period! Keep it up. 🔥 "
                              'Streak: ${summary.streakDays} day(s)'
                          : 'You checked in ${summary.totalEntries} time(s) this period. '
                              '${summary.streakDays > 0 ? 'Streak: ${summary.streakDays} day(s) 🔥' : ''}',
                      style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13.5),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 20),

            // --- Top insights ---
            const Align(
              alignment: Alignment.centerLeft,
              child: Text('Top Insights', style: TextStyle(fontSize: 17, fontWeight: FontWeight.bold)),
            ),
            const SizedBox(height: 12),
            for (final insight in summary.insights)
              Card(
                child: ListTile(
                  leading: Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      color: AppColors.accentPink.withValues(alpha: 0.2),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Icon(Icons.favorite_rounded, color: AppColors.accentPink, size: 20),
                  ),
                  title: Text(insight, style: const TextStyle(fontSize: 13.5)),
                ),
              ),
          ],
        ],
      ),
    );
  }
}

/// Lightweight custom line chart — no external chart dependency needed.
class TrendChart extends StatelessWidget {
  final List<TrendPoint> points;

  const TrendChart({super.key, required this.points});

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 170,
      child: CustomPaint(painter: _TrendPainter(points)),
    );
  }
}

class _TrendPainter extends CustomPainter {
  final List<TrendPoint> points;

  _TrendPainter(this.points);

  @override
  void paint(Canvas canvas, Size size) {
    if (points.isEmpty) return;

    final leftPad = 12.0, rightPad = 12.0, topPad = 30.0, bottomPad = 24.0;
    final chartWidth = size.width - leftPad - rightPad;
    final chartHeight = size.height - topPad - bottomPad;

    double xFor(int i) => leftPad + (points.length == 1
        ? chartWidth / 2
        : chartWidth * i / (points.length - 1));
    double yFor(double valence) =>
        topPad + chartHeight * (1 - (valence - 1) / 4); // valence 1..5 -> bottom..top

    final linePaint = Paint()
      ..color = AppColors.primary
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3
      ..strokeCap = StrokeCap.round;

    final fillPaint = Paint()
      ..color = AppColors.primary.withValues(alpha: 0.10)
      ..style = PaintingStyle.fill;

    final path = Path();
    final fillPath = Path();

    if (points.length == 1) {
      final center = Offset(xFor(0), yFor(points[0].averageValence));
      canvas.drawCircle(center, 6, linePaint);
      _drawEmoji(canvas, center, points[0].dominantMood);
      return;
    }

    for (var i = 0; i < points.length; i++) {
      final point = Offset(xFor(i), yFor(points[i].averageValence));
      if (i == 0) {
        path.moveTo(point.dx, point.dy);
        fillPath.moveTo(point.dx, size.height - bottomPad);
        fillPath.lineTo(point.dx, point.dy);
      } else {
        final previous = Offset(xFor(i - 1), yFor(points[i - 1].averageValence));
        final controlX = (previous.dx + point.dx) / 2;
        path.cubicTo(controlX, previous.dy, controlX, point.dy, point.dx, point.dy);
        fillPath.cubicTo(controlX, previous.dy, controlX, point.dy, point.dx, point.dy);
      }
    }
    fillPath.lineTo(xFor(points.length - 1), size.height - bottomPad);
    fillPath.close();

    canvas.drawPath(fillPath, fillPaint);
    canvas.drawPath(path, linePaint);

    for (var i = 0; i < points.length; i++) {
      final point = Offset(xFor(i), yFor(points[i].averageValence));
      canvas.drawCircle(point, 5, Paint()..color = Colors.white);
      canvas.drawCircle(point, 5, linePaint..strokeWidth = 2.5);
      _drawEmoji(canvas, Offset(point.dx, point.dy - 18), points[i].dominantMood);
      _drawDayLabel(canvas, Offset(point.dx, size.height - 8), points[i].date);
    }
  }

  void _drawEmoji(Canvas canvas, Offset center, String? mood) {
    if (mood == null) return;
    final option = MoodOption.byValue(mood);
    if (option == null) return;
    final textPainter = TextPainter(
      text: TextSpan(text: option.emoji, style: const TextStyle(fontSize: 15)),
      textDirection: TextDirection.ltr,
    )..layout();
    textPainter.paint(canvas, center - Offset(textPainter.width / 2, textPainter.height / 2));
  }

  void _drawDayLabel(Canvas canvas, Offset center, DateTime date) {
    const weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    final textPainter = TextPainter(
      text: TextSpan(
        text: weekdays[date.weekday - 1],
        style: const TextStyle(fontSize: 10, color: AppColors.textMuted),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    textPainter.paint(canvas, center - Offset(textPainter.width / 2, 0));
  }

  @override
  bool shouldRepaint(covariant _TrendPainter oldDelegate) => oldDelegate.points != points;
}
