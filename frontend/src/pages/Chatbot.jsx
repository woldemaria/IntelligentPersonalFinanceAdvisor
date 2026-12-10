import { useCallback, useEffect } from 'react';

import useChatbot from '../hooks/useChatbot';
import ChatWindow from '../components/chatbot/ChatWindow';

import './Chatbot.css';

export default function Chatbot() {
  const chatbot = useChatbot();

  const {
    messages,
    conversations,
    conversationId,
    isLoading,
    isUnderstanding,
    isGenerating,
    isLoadingHistory,
    isLoadingConversations,
    error,
    sendMessage,
    refreshConversations,
    startNewConversation,
    loadConversation,
    clearError,
  } = chatbot;

  // Load the authenticated user's conversation history.
  useEffect(() => {
    refreshConversations().catch(() => {
      // The hook manages the visible error.
    });
  }, [refreshConversations]);

  const handleNewConversation = useCallback(() => {
    startNewConversation();
  }, [startNewConversation]);

  const handleLoadConversation = useCallback(
    async (id) => {
      try {
        await loadConversation(id);
      } catch {
        // The hook manages the visible error.
      }
    },
    [loadConversation],
  );

  const handleRefreshConversations = useCallback(async () => {
    try {
      await refreshConversations();
    } catch {
      // The hook manages the visible error.
    }
  }, [refreshConversations]);

  return (
    <main className="chatbot-page">
      <div className="chatbot-page-heading">
        <div>
          <span className="chatbot-eyebrow">
            INTELLIGENT FINANCE ADVISOR
          </span>

          <h1>Your AI Financial Assistant</h1>

          <p>
            Get personalized insights and guidance to make
            more informed financial decisions.
          </p>
        </div>
      </div>

      <ChatWindow
        messages={messages}
        conversations={conversations}
        conversationId={conversationId}
        isLoading={isLoading}
        isUnderstanding={isUnderstanding}
        isGenerating={isGenerating}
        isLoadingHistory={isLoadingHistory}
        isLoadingConversations={isLoadingConversations}
        error={error}
        onSend={sendMessage}
        onNewConversation={handleNewConversation}
        onLoadConversation={handleLoadConversation}
        onRefreshConversations={handleRefreshConversations}
        onClearError={clearError}
      />
    </main>
  );
}
