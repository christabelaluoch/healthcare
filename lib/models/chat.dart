/// AI chat models (mirrors backend ChatMessageOut / ChatReplyOut / ChatHistoryOut).
library;

class ChatMessage {
  final int id;
  final String role; // "user" | "assistant"
  final String content;
  final bool isCrisisFlag;
  final DateTime createdAt;

  const ChatMessage({
    required this.id,
    required this.role,
    required this.content,
    required this.isCrisisFlag,
    required this.createdAt,
  });

  bool get isUser => role == 'user';

  factory ChatMessage.fromJson(Map<String, dynamic> json) {
    return ChatMessage(
      id: json['id'] as int,
      role: json['role'] as String,
      content: json['content'] as String,
      isCrisisFlag: json['is_crisis_flag'] as bool? ?? false,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}

class ChatReply {
  final ChatMessage userMessage;
  final ChatMessage reply;
  final bool crisis;
  final List<String> quickActions;

  const ChatReply({
    required this.userMessage,
    required this.reply,
    required this.crisis,
    required this.quickActions,
  });

  factory ChatReply.fromJson(Map<String, dynamic> json) {
    return ChatReply(
      userMessage: ChatMessage.fromJson(json['user_message'] as Map<String, dynamic>),
      reply: ChatMessage.fromJson(json['reply'] as Map<String, dynamic>),
      crisis: json['crisis'] as bool? ?? false,
      quickActions: (json['quick_actions'] as List).cast<String>(),
    );
  }
}
