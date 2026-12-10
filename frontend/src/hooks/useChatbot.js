import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from 'react';

import {
  sendChatMessage,
  getConversations,
  getConversationHistory,
  getChatbotMemory,
  clearChatbotMemory,
} from '../services/chatbotService';

import { apiErrorMessage } from '../services/api';

/**
 * Create a unique temporary ID for optimistic messages.
 */
const createMessageId = () =>
  `local-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;

/**
 * Normalize messages returned by the FastAPI backend.
 */
const normalizeMessage = (message) => ({
  id: message.id ?? createMessageId(),
  role: message.role || 'assistant',
  message: message.message ?? '',
  created_at: message.created_at || new Date().toISOString(),
  intent: message.intent ?? null,
  detected_scenario: message.detected_scenario ?? null,
});

/**
 * AI Financial Advisor chatbot hook.
 *
 * Integrates with:
 * POST   /api/v1/chatbot/chat
 * GET    /api/v1/chatbot/conversations
 * GET    /api/v1/chatbot/conversations/{conversation_id}
 * GET    /api/v1/chatbot/memory
 * DELETE /api/v1/chatbot/memory
 */
export default function useChatbot() {
  // Conversation state
  const [messages, setMessages] = useState([]);
  const [conversations, setConversations] = useState([]);
  const [conversationId, setConversationId] = useState(null);

  // Chat processing state
  const [isLoading, setIsLoading] = useState(false);
  const [isUnderstanding, setIsUnderstanding] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  // Conversation loading state
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [isLoadingConversations, setIsLoadingConversations] = useState(false);

  // Error and memory state
  const [error, setError] = useState('');
  const [memory, setMemory] = useState(null);

  // Request and lifecycle references
  const mountedRef = useRef(false);
  const activeRequestRef = useRef(false);
  const viewVersionRef = useRef(0);
  const historyRequestRef = useRef(0);
  const conversationListRequestRef = useRef(0);
  const phaseTimerRef = useRef(null);

  /**
   * Prevent state updates after unmounting.
   */
  useEffect(() => {
    mountedRef.current = true;

    return () => {
      mountedRef.current = false;

      if (phaseTimerRef.current) {
        clearTimeout(phaseTimerRef.current);
        phaseTimerRef.current = null;
      }
    };
  }, []);

  /**
   * Clear the artificial processing-phase timer.
   */
  const clearPhaseTimer = useCallback(() => {
    if (phaseTimerRef.current) {
      clearTimeout(phaseTimerRef.current);
      phaseTimerRef.current = null;
    }
  }, []);

  /**
   * Reset all chat processing indicators.
   */
  const resetLoadingPhases = useCallback(() => {
    clearPhaseTimer();

    if (!mountedRef.current) return;

    setIsLoading(false);
    setIsUnderstanding(false);
    setIsGenerating(false);
  }, [clearPhaseTimer]);

  /**
   * Refresh the authenticated user's conversation list.
   */
  const refreshConversations = useCallback(async (params = {}) => {
    const requestId = ++conversationListRequestRef.current;

    if (mountedRef.current) {
      setIsLoadingConversations(true);
    }

    try {
      const data = await getConversations(params);

      if (
        mountedRef.current &&
        requestId === conversationListRequestRef.current
      ) {
        setConversations(data.conversations || []);
      }

      return data;
    } catch (err) {
      if (
        mountedRef.current &&
        requestId === conversationListRequestRef.current
      ) {
        setError(
          apiErrorMessage(err, 'Unable to load conversations.')
        );
      }

      throw err;
    } finally {
      if (
        mountedRef.current &&
        requestId === conversationListRequestRef.current
      ) {
        setIsLoadingConversations(false);
      }
    }
  }, []);

  /**
   * Load the messages belonging to an existing conversation.
   */
  const loadConversation = useCallback(async (id, params = {}) => {
    if (!id || activeRequestRef.current) return null;

    const viewVersion = ++viewVersionRef.current;
    const requestId = ++historyRequestRef.current;

    clearPhaseTimer();
    resetLoadingPhases();

    setIsLoadingHistory(true);
    setError('');

    try {
      const data = await getConversationHistory(id, params);

      if (
        mountedRef.current &&
        viewVersion === viewVersionRef.current &&
        requestId === historyRequestRef.current
      ) {
        setConversationId(data.conversation_id || id);
        setMessages((data.messages || []).map(normalizeMessage));
      }

      return data;
    } catch (err) {
      if (
        mountedRef.current &&
        viewVersion === viewVersionRef.current &&
        requestId === historyRequestRef.current
      ) {
        setError(
          apiErrorMessage(err, 'Unable to load this conversation.')
        );
      }

      throw err;
    } finally {
      if (
        mountedRef.current &&
        viewVersion === viewVersionRef.current &&
        requestId === historyRequestRef.current
      ) {
        setIsLoadingHistory(false);
      }
    }
  }, [clearPhaseTimer, resetLoadingPhases]);

  /**
   * Start a fresh conversation.
   */
  const startNewConversation = useCallback(() => {
    viewVersionRef.current += 1;
    historyRequestRef.current += 1;

    clearPhaseTimer();
    resetLoadingPhases();

    setConversationId(null);
    setMessages([]);
    setError('');
    setIsLoadingHistory(false);
  }, [clearPhaseTimer, resetLoadingPhases]);

  /**
   * Send a message to the real Gemini-powered backend.
   *
   * Failed optimistic messages are removed so retrying does not
   * create duplicate messages in the interface.
   */
  const sendMessage = useCallback(async (rawMessage, language = 'auto') => {
    const message = String(rawMessage || '').trim();

    if (!message || activeRequestRef.current || isLoadingHistory) {
      return null;
    }

    // Lock immediately to prevent overlapping requests.
    activeRequestRef.current = true;

    const viewVersion = viewVersionRef.current;
    const optimisticMessageId = createMessageId();

    setError('');

    const userMessage = {
      id: optimisticMessageId,
      role: 'user',
      message,
      created_at: new Date().toISOString(),
    };

    setMessages((current) => [...current, userMessage]);

    setIsLoading(true);
    setIsUnderstanding(true);
    setIsGenerating(false);

    clearPhaseTimer();

    // The backend does not stream internal processing phases.
    // This timer only controls the visual processing indicator.
    phaseTimerRef.current = setTimeout(() => {
      if (
        mountedRef.current &&
        viewVersion === viewVersionRef.current
      ) {
        setIsUnderstanding(false);
        setIsGenerating(true);
      }
    }, 700);

    try {
      const response = await sendChatMessage({
        message,
        conversation_id: conversationId || undefined,
        language,
      });

      // Ignore responses belonging to an older conversation view.
      if (
        !mountedRef.current ||
        viewVersion !== viewVersionRef.current
      ) {
        return response;
      }

      clearPhaseTimer();

      if (response.conversation_id) {
        setConversationId(response.conversation_id);
      }

      const assistantMessage = {
        id: createMessageId(),
        role: 'assistant',
        message: response.assistant_response ?? '',
        created_at: response.created_at || new Date().toISOString(),
        intent: response.detected_intent ?? null,
        detected_scenario: response.detected_scenario ?? null,
        language: response.language || language,
      };

      setMessages((current) => [
        ...current,
        assistantMessage,
      ]);

      // Update conversation history without blocking the answer.
      refreshConversations().catch(() => {});

      return response;
    } catch (err) {
      if (
        mountedRef.current &&
        viewVersion === viewVersionRef.current
      ) {
        // Remove the failed optimistic message.
        setMessages((current) =>
          current.filter(
            (item) => item.id !== optimisticMessageId
          )
        );

        setError(
          apiErrorMessage(
            err,
            'The assistant could not respond. Please try again.'
          )
        );
      }

      // ChatInput can catch this and retain the user's text.
      throw err;
    } finally {
      // Always release the request lock, including stale responses.
      activeRequestRef.current = false;

      if (
        mountedRef.current &&
        viewVersion === viewVersionRef.current
      ) {
        resetLoadingPhases();
      }
    }
  }, [
    conversationId,
    isLoadingHistory,
    clearPhaseTimer,
    refreshConversations,
    resetLoadingPhases,
  ]);

  /**
   * Retrieve the user's stored chatbot memory.
   */
  const loadMemory = useCallback(async () => {
    try {
      const data = await getChatbotMemory();

      if (mountedRef.current) {
        setMemory(data);
      }

      return data;
    } catch (err) {
      if (mountedRef.current) {
        setError(
          apiErrorMessage(err, 'Unable to load chatbot memory.')
        );
      }

      throw err;
    }
  }, []);

  /**
   * Clear stored chatbot memory through the backend.
   */
  const clearMemory = useCallback(async () => {
    if (activeRequestRef.current) {
      const message =
        'Wait for the current assistant response to finish before clearing memory.';

      setError(message);
      throw new Error(message);
    }

    // Lock chat operations while the backend clears stored memory.
    activeRequestRef.current = true;

    const operationVersion = ++viewVersionRef.current;

    historyRequestRef.current += 1;
    conversationListRequestRef.current += 1;

    clearPhaseTimer();
    resetLoadingPhases();

    setError('');
    setIsLoading(true);
    setIsLoadingHistory(false);
    setIsLoadingConversations(false);

    try {
      const data = await clearChatbotMemory();

      if (
        mountedRef.current &&
        operationVersion === viewVersionRef.current
      ) {
        setMemory({
          memory_context: '',
          total_messages: 0,
        });

        setMessages([]);
        setConversations([]);
        setConversationId(null);
      }

      return data;
    } catch (err) {
      if (
        mountedRef.current &&
        operationVersion === viewVersionRef.current
      ) {
        setError(
          apiErrorMessage(err, 'Unable to clear chatbot memory.')
        );
      }

      throw err;
    } finally {
      activeRequestRef.current = false;

      if (mountedRef.current) {
        setIsLoading(false);
      }
    }
  }, [clearPhaseTimer, resetLoadingPhases]);

  /**
   * Clear the displayed error.
   */
  const clearError = useCallback(() => {
    setError('');
  }, []);

  return {
    // Conversation data
    messages,
    setMessages,
    conversations,
    conversationId,

    // Processing states
    isLoading,
    isUnderstanding,
    isGenerating,
    isLoadingHistory,
    isLoadingConversations,

    // Error and memory
    error,
    memory,

    // Chat operations
    sendMessage,
    loadConversation,
    refreshConversations,
    startNewConversation,

    // Memory operations
    loadMemory,
    clearMemory,

    // Utility operations
    clearError,
    resetLoadingPhases,
  };
}
