import { Bot, User, Sparkles } from 'lucide-react';

function formatTime(value) {
  if (!value) return '';

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return '';

  return date.toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
  });
}

function formatLabel(value) {
  return String(value || '')
    .split('_')
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
}

function MessageContent({ content }) {
  const paragraphs = String(content || '').split(/\n{2,}/);

  return (
    <div className="chat-message-text">
      {paragraphs.map((paragraph, index) => {
        const lines = paragraph.split('\n');

        return (
          <p key={index}>
            {lines.map((line, lineIndex) => (
              <span key={lineIndex}>
                {line}
                {lineIndex < lines.length - 1 && <br />}
              </span>
            ))}
          </p>
        );
      })}
    </div>
  );
}

export default function ChatMessage({ message }) {
  if (!message) return null;

  const isUser = message.role === 'user';
  const content = message.message ?? '';
  const time = formatTime(message.created_at);

  const validDate =
    message.created_at &&
    !Number.isNaN(new Date(message.created_at).getTime());

  return (
    <article
      className={`chat-message ${
        isUser
          ? 'chat-message-user'
          : 'chat-message-assistant'
      }`}
      aria-label={
        isUser ? 'Your message' : 'AI assistant response'
      }
    >
      <div
        className="chat-message-avatar"
        aria-hidden="true"
      >
        {isUser ? (
          <User size={19} />
        ) : (
          <Bot size={20} />
        )}
      </div>

      <div className="chat-message-content">
        <div className="chat-message-heading">
          <span className="chat-message-author">
            {isUser ? 'You' : 'AI Financial Advisor'}
          </span>

          {time && validDate && (
            <time
              className="chat-message-time"
              dateTime={message.created_at}
              title={new Date(message.created_at).toLocaleString()}
            >
              {time}
            </time>
          )}
        </div>

        <div className="chat-message-bubble">
          <MessageContent content={content} />
        </div>

        {!isUser &&
          (message.intent || message.detected_scenario) && (
            <div className="chat-message-context">
              <Sparkles size={13} aria-hidden="true" />

              {message.intent && (
                <span>
                  Intent: {formatLabel(message.intent)}
                </span>
              )}

              {message.detected_scenario && (
                <span>
                  Scenario: {formatLabel(message.detected_scenario)}
                </span>
              )}
            </div>
          )}
      </div>
    </article>
  );
}
