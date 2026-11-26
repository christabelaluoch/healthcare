/// Full article view.
library;

import 'package:flutter/material.dart';

import '../../models/resource.dart';
import '../../theme/app_theme.dart';

class ResourceDetailScreen extends StatelessWidget {
  final Resource resource;

  const ResourceDetailScreen({super.key, required this.resource});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        leading: const BackButton(),
        title: const Text('Wellness Resources'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(24),
        children: [
          Text(
            resource.title,
            style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold, height: 1.2),
          ),
          const SizedBox(height: 10),
          Row(
            children: [
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(
                  color: AppColors.accentGreen.withValues(alpha: 0.18),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(
                  resource.category,
                  style: const TextStyle(
                      fontSize: 11, fontWeight: FontWeight.w600, color: AppColors.accentGreen),
                ),
              ),
              const SizedBox(width: 10),
              Text(
                '${resource.readMinutes} min read',
                style: const TextStyle(color: AppColors.textMuted, fontSize: 12),
              ),
            ],
          ),
          const SizedBox(height: 20),
          ...resource.content.split('\n\n').map(
                (paragraph) => Padding(
                  padding: const EdgeInsets.only(bottom: 14),
                  child: Text(
                    paragraph.trim(),
                    style: const TextStyle(fontSize: 14.5, height: 1.55),
                  ),
                ),
              ),
        ],
      ),
    );
  }
}
