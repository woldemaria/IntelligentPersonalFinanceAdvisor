import { useRef, useState } from 'react';
import { Send, Globe2 } from 'lucide-react';

const MAX_MESSAGE_LENGTH = 10000;

export default function ChatInput({
  onSend,
  isLoading = false,
  disabled = false,
}) {
  const [message, setMessage] = useState('');
  const [language, setLanguage] = useState('auto');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const textareaRef = useRef(null);
  const submittingRef = useRef(false);

  const trimmedMessage = message.trim();

  const canSend =
    trimmedMessage.length > 0 &&
    trimmedMessage.length <= MAX_MESSAGE_LENGTH &&
    !isLoading &&
    !disabled &&
    !isSubmitting;

  const resizeTextarea = () => {
    const textarea = textareaRef.current;

    if (!textarea) return;

    textarea.style.height = 'auto';
    textarea.style.height = `${Math.min(textarea.scrollHeight, 180)}px`;
  };

  const handleMessageChange = (event) => {
    setMessage(event.target.value);
    resizeTextarea();
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!canSend || submittingRef.current || !onSend) {
      return;
    }

    submittingRef.current = true;
    setIsSubmitting(true);

    try {
      await onSend(trimmedMessage, language);

      setMessage('');

      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    } catch {
      // Preserve the message so the user can retry.
      // The chatbot hook displays the API error.
    } finally {
      submittingRef.current = false;
      setIsSubmitting(false);
    }
  };

  const handleKeyDown = (event) => {
    if (
      event.key === 'Enter' &&
      !event.shiftKey &&
      !event.nativeEvent.isComposing
    ) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  };

  return (
    <form
      className="chat-input-form"
      onSubmit={handleSubmit}
    >
      <div className="chat-input-shell">
        <textarea
          ref={textareaRef}
          className="chat-input-textarea"
          value={message}
          onChange={handleMessageChange}
          onKeyDown={handleKeyDown}
          placeholder="Ask about your budget, savings, debts, or financial health..."
          rows={1}
          maxLength={MAX_MESSAGE_LENGTH}
          disabled={disabled || isLoading}
          aria-label="Message your AI financial advisor"
          aria-describedby="chat-input-counter chat-input-hint"
        />

        <div className="chat-input-toolbar">
          <label className="chat-language-control">
            <Globe2 size={15} aria-hidden="true" />

            <span className="sr-only">
              Response language
            </span>

            <select
              value={language}
              onChange={(event) =>
                setLanguage(event.target.value)
              }
              disabled={disabled || isLoading || isSubmitting}
              aria-label="Response language"
            >
              <option value="auto">Auto detect</option>
              <option value="en">English</option>
              <option value="am">አማርኛ</option>
            </select>
          </label>

          <span
            className="chat-input-hint"
            id="chat-input-hint"
          >
            {isLoading || isSubmitting
              ? 'Thinking...'
              : 'Enter to send · Shift + Enter for a new line'}
          </span>

          <span
            className="chat-input-counter"
            id="chat-input-counter"
            aria-live="polite"
          >
            {message.length}/{MAX_MESSAGE_LENGTH}
          </span>

          <button
            type="submit"
            className="chat-send-button"
            disabled={!canSend}
            aria-label="Send message"
            title="Send message"
          >
            <Send size={17} />
          </button>
        </div>
      </div>

      <p className="chat-input-disclaimer">
        AI-generated guidance is informational. Review important financial
        decisions carefully.
      </p>
    </form>
  );
}
