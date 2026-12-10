import api from './api';

/**
 * Send a message to the AI financial advisor.
 *
 * @param {{message: string, conversation_id?: string, language?: 'en'|'am'|'auto'}} payload
 */
export async function sendChatMessage(payload) {
  const response = await api.post('/chatbot/chat', {
    message: payload.message,
    ...(payload.conversation_id
      ? { conversation_id: payload.conversation_id }
      : {}),
    language: payload.language || 'auto',
  });

  return response.data;
}

/**
 * Retrieve the user's conversations.
 */
export async function getConversations({ limit = 50, offset = 0 } = {}) {
  const response = await api.get('/chatbot/conversations', {
    params: { limit, offset },
  });

  return response.data;
}

/**
 * Retrieve messages from one conversation.
 */
export async function getConversationHistory(
  conversationId,
  { limit = 100, offset = 0 } = {},
) {
  if (!conversationId) {
    throw new Error('A conversation ID is required.');
  }

  const response = await api.get(
    `/chatbot/conversations/${encodeURIComponent(conversationId)}`,
    { params: { limit, offset } },
  );

  return response.data;
}

/**
 * Analyze a message without sending it as a chat conversation.
 */
export async function analyzeChatMessage(message, language = 'auto') {
  const response = await api.post('/chatbot/analyze', {
    message,
    language,
  });

  return response.data;
}

/**
 * Retrieve the chatbot's stored memory context.
 */
export async function getChatbotMemory() {
  const response = await api.get('/chatbot/memory');
  return response.data;
}

/**
 * Clear the chatbot's stored conversation memory.
 */
export async function clearChatbotMemory() {
  const response = await api.delete('/chatbot/memory');
  return response.data;
}

const chatbotService = {
  sendChatMessage,
  getConversations,
  getConversationHistory,
  analyzeChatMessage,
  getChatbotMemory,
  clearChatbotMemory,
};

export default chatbotService;
