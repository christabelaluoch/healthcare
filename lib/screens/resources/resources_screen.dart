/// Wellness Resources — article list with favorite toggles.
library;

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../providers/resources_provider.dart';
import '../../theme/app_theme.dart';
import 'resource_detail_screen.dart';

class ResourcesScreen extends StatefulWidget {
  const ResourcesScreen({super.key});

  @override
  State<ResourcesScreen> createState() => _ResourcesScreenState();
}

class _ResourcesScreenState extends State<ResourcesScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ResourcesProvider>().load();
    });
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<ResourcesProvider>();

    return Scaffold(
      appBar: AppBar(
        leading: const BackButton(),
        title: const Text('Wellness Resources', style: TextStyle(fontWeight: FontWeight.bold)),
      ),
      body: provider.loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(20),
              children: [
                const Text(
                  'Learn, grow and take care of your mental health.',
                  style: TextStyle(color: AppColors.textMuted),
                ),
                const SizedBox(height: 16),
                for (final resource in provider.resources)
                  Card(
                    margin: const EdgeInsets.only(bottom: 12),
                    child: ListTile(
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                      leading: Container(
                        width: 48,
                        height: 48,
                        decoration: BoxDecoration(
                          color: AppColors.accentGreen.withValues(alpha: 0.18),
                          borderRadius: BorderRadius.circular(14),
                        ),
                        child: const Icon(Icons.menu_book_rounded, color: AppColors.accentGreen),
                      ),
                      title: Text(
                        resource.title,
                        style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5),
                      ),
                      subtitle: Text(
                        resource.summary,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontSize: 12.5),
                      ),
                      isThreeLine: true,
                      trailing: IconButton(
                        icon: Icon(
                          provider.isFavorite(resource.id)
                              ? Icons.favorite_rounded
                              : Icons.favorite_outline_rounded,
                          color: provider.isFavorite(resource.id)
                              ? AppColors.accentPink
                              : AppColors.textMuted,
                        ),
                        onPressed: () => provider.toggleFavorite(resource.id),
                      ),
                      onTap: () => Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (_) => ResourceDetailScreen(resource: resource),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
    );
  }
}
