import { useEffect, useRef } from 'react';

import {
  Bot,
  MessageSquare,
  Plus,
  Sparkles,
  AlertCircle,
  RefreshCw,
} from 'lucide-react';

import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import TypingIndicator from './TypingIndicator';

function formatConversationDate(value) {
  if (!value) return '';

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return '';

  return date.toLocaleDateString([], {
    month: 'short',
    day: 'numeric',
  });
}

export default function ChatWindow({
  messages = [],
  conversations = [],
  conversationId = null,
  isLoading = false,
  isUnderstanding = false,
  isGenerating = false,
  isLoadingHistory = false,
  isLoadingConversations = false,
  error = '',
  onSend,
  onNewConversation,
  onLoadConversation,
  onRefreshConversations,
  onClearError,
}) {
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'end',
    });
  }, [messages, isLoading]);

  const handleConversationClick = (id) => {
    if (
      id &&
      id !== conversationId &&
      !isLoadingHistory &&
      !isLoading
    ) {
      onLoadConversation?.(id);
    }
  };

  const handleSuggestionClick = async (suggestion) => {
    if (isLoading || isLoadingHistory || !onSend) return;

    try {
      await onSend(suggestion, 'auto');
    } catch {
      // The chatbot hook manages and displays the API error.
    }
  };

  const handleRefresh = async () => {
    if (
      isLoadingConversations ||
      isLoading ||
      isLoadingHistory ||
      !onRefreshConversations
    ) {
      return;
    }

    try {
      await onRefreshConversations();
    } catch {
      // The chatbot hook manages the error state.
    }
  };

  const suggestions = [
    'How can I improve my financial health?',
    'Help me create a monthly budget.',
    'How can I save more money?',
    'Explain my debt repayment options.',
  ];

  return (
    <section
      className="chat-workspace"
      aria-label="AI financial assistant"
    >
      <aside
        className="chat-sidebar"
        aria-label="Conversation history"
      >
        <div className="chat-sidebar-header">
          <div className="chat-sidebar-title">
            <MessageSquare size={18} aria-hidden="true" />
            <span>Conversations</span>
          </div>

          <button
            type="button"
            className="chat-icon-button"
            onClick={onNewConversation}
            title="Start a new conversation"
            aria-label="Start a new conversation"
            disabled={isLoadingHistory || isLoading}
          >
            <Plus size={19} />
          </button>
        </div>

        <button
          type="button"
          className="chat-new-conversation"
          onClick={onNewConversation}
          disabled={isLoadingHistory || isLoading}
        >
          <Plus size={17} />
          <span>New conversation</span>
        </button>

        <div
          className="chat-conversation-list"
          aria-live="polite"
        >
          {isLoadingConversations ? (
            <div className="chat-sidebar-loading">
              <span className="chat-mini-spinner" />
              Loading conversations...
            </div>
          ) : conversations.length === 0 ? (
            <p className="chat-sidebar-empty">
              Your conversations will appear here.
            </p>
          ) : (
            conversations.map((conversation) => {
              const id = conversation.conversation_id;
              const active = id === conversationId;

              return (
                <button
                  type="button"
                  key={id}
                  className={`chat-conversation-item ${
                    active ? 'active' : ''
                  }`}
                  onClick={() => handleConversationClick(id)}
                  disabled={isLoadingHistory || isLoading}
                  aria-current={active ? 'page' : undefined}
                  title={conversation.last_message || 'Conversation'}
                >
                  <MessageSquare
                    size={16}
                    aria-hidden="true"
                  />

                  <span className="chat-conversation-label">
                    {conversation.last_message || 'Conversation'}
                  </span>

                  <span className="chat-conversation-date">
                    {formatConversationDate(
                      conversation.last_message_at
                    )}
                  </span>
                </button>
              );
            })
          )}
        </div>

        <button
          type="button"
          className="chat-refresh-history"
          onClick={handleRefresh}
          disabled={
            isLoadingConversations ||
            isLoading ||
            isLoadingHistory
          }
        >
          <RefreshCw
            size={14}
            className={
              isLoadingConversations
                ? 'chat-refresh-spinning'
                : ''
            }
          />
          Refresh history
        </button>
      </aside>

      <div className="chat-main">
        <header className="chat-header">
          <div className="chat-header-avatar">
            <Bot size={22} />
            <span className="chat-online-indicator" />
          </div>

          <div className="chat-header-copy">
            <h2>AI Financial Advisor</h2>
            <p>
              <span className="chat-status-dot" />
              Your personal financial assistant
            </p>
          </div>

          <div className="chat-header-powered">
            <Sparkles size={15} />
            <span>Gemini AI</span>
          </div>
        </header>

        <div className="chat-messages">
          {isLoadingHistory ? (
            <div className="chat-center-state" role="status">
              <span className="chat-large-spinner" />
              <p>Loading conversation...</p>
            </div>
          ) : messages.length === 0 ? (
            <div className="chat-welcome">
              <div className="chat-welcome-icon">
                <Sparkles size={31} />
              </div>

              <span className="chat-welcome-eyebrow">
                YOUR INTELLIGENT FINANCE COMPANION
              </span>

              <h3>
                Let's make smarter financial decisions.
              </h3>

              <p>
                Ask questions about your spending, budgets,
                savings goals, debts, or overall financial
                health. I can help you understand your
                financial situation and explore practical
                next steps.
              </p>

              <div className="chat-suggestion-list">
                {suggestions.map((suggestion) => (
                  <button
                    type="button"
                    key={suggestion}
                    className="chat-suggestion"
                    onClick={() =>
                      handleSuggestionClick(suggestion)
                    }
                    disabled={isLoading || isLoadingHistory}
                  >
                    <Sparkles size={14} />
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="chat-message-list">
              {messages.map((message, index) => (
                <ChatMessage
                  key={message.id ?? `${message.role}-${index}`}
                  message={message}
                />
              ))}
            </div>
          )}

          {isLoading && (
            <TypingIndicator
              isUnderstanding={isUnderstanding}
              isGenerating={isGenerating}
            />
          )}

          <div ref={messagesEndRef} />
        </div>

        {error && (
          <div className="chat-error" role="alert">
            <AlertCircle size={17} />

            <span>{error}</span>

            <button
              type="button"
              onClick={onClearError}
            >
              Dismiss
            </button>
          </div>
        )}

        <div className="chat-composer">
          <ChatInput
            onSend={onSend}
            isLoading={isLoading}
            disabled={isLoading || isLoadingHistory}
          />
        </div>
      </div>
    </section>
  );
}
