import { Bot, Pencil } from 'lucide-react';

/**
 * Chatbot processing indicator.
 *
 * The backend does not stream its internal processing stages.
 * These indicators provide visual feedback while the request is pending.
 */
export default function TypingIndicator({
  isUnderstanding = false,
  isGenerating = false,
}) {
  return (
    <div
      className="chat-processing"
      role="status"
      aria-live="polite"
      aria-atomic="true"
    >
      <div className="chat-processing-avatar" aria-hidden="true">
        <Bot size={19} />
      </div>

      <div className="chat-processing-content">
        {isUnderstanding ? (
          <>
            <div
              className="chat-understanding-dots"
              aria-hidden="true"
            >
              <span />
              <span />
              <span />
              <span />
              <span />
            </div>

            <span className="chat-processing-label">
              Understanding your request...
            </span>
          </>
        ) : (
          <>
            <div
              className="chat-pencil-animation"
              aria-hidden="true"
            >
              <Pencil size={21} />
              <span className="chat-pencil-trail" />
            </div>

            <span className="chat-processing-label">
              {isGenerating
                ? 'Gemini is preparing your response...'
                : 'Preparing your response...'}
            </span>
          </>
        )}
      </div>
    </div>
  );
}
