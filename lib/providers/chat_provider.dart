/// MindCare AI chat state: messages, sending, quick actions, clearing.
library;

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/chat.dart';

class ChatProvider extends ChangeNotifier {
  final ApiClient _api = ApiClient.instance;

  final List<ChatMessage> messages = [];
  List<String> quickActions = ['Breathing Exercise', 'Wellness Tips'];
  bool sending = false;
  bool loadingHistory = true;
  String? error;

  bool get isCrisinConversation =>
      messages.any((m) => m.isCrisisFlag);

  Future<void> loadHistory() async {
    loadingHistory = true;
    notifyListeners();
    try {
      final data = await _api.get('/chat/history') as Map<String, dynamic>;
      messages
        ..clear()
        ..addAll(
          (data['messages'] as List)
              .map((e) => ChatMessage.fromJson(e as Map<String, dynamic>)),
        );
    } on ApiException catch (e) {
      error = e.message;
    }
    loadingHistory = false;
    notifyListeners();
  }

  Future<bool> send(String content) async {
    if (content.trim().isEmpty) return false;
    sending = true;
    error = null;
    notifyListeners();
    try {
      final reply = await _api.post('/chat/messages', body: {'content': content.trim()})
          as Map<String, dynamic>;
      messages.add(ChatMessage.fromJson(reply['user_message'] as Map<String, dynamic>));
      messages.add(ChatMessage.fromJson(reply['reply'] as Map<String, dynamic>));
      quickActions = (reply['quick_actions'] as List).cast<String>();
      return true;
    } on ApiException catch (e) {
      error = e.message;
      return false;
    } finally {
      sending = false;
      notifyListeners();
    }
  }

  Future<void> clearHistory() async {
    try {
      await _api.delete('/chat/history');
      messages.clear();
      notifyListeners();
    } on ApiException catch (e) {
      error = e.message;
      notifyListeners();
    }
  }
}
