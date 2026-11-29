import { useState, useCallback, useRef, useEffect } from 'react';
import { v4 as uuidv4 } from 'uuid';
import { sendQuery } from '../api/client';

/**
 * Custom hook for chat state management.
 *
 * @returns {{
 *   messages: Array,
 *   isLoading: boolean,
 *   sessionId: string,
 *   sendMessage: (question: string, selectedSources: string[]) => Promise<void>,
 *   resetChat: () => void,
 *   messagesEndRef: React.RefObject,
 * }}
 */
export function useChat() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(() => uuidv4());
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const sendMessage = useCallback(
    async (question, selectedSources) => {
      if (!question.trim() || isLoading) return;

      const userMessage = {
        id: uuidv4(),
        role: 'user',
        content: question.trim(),
        timestamp: Date.now(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);

      try {
        const response = await sendQuery(question.trim(), sessionId, selectedSources);

        const aiMessage = {
          id: uuidv4(),
          role: 'assistant',
          content: response.answer,
          queryType: response.query_type,
          citations: response.citations || [],
          contextSufficient: response.context_sufficient,
          timestamp: Date.now(),
        };

        setMessages((prev) => [...prev, aiMessage]);
      } catch (error) {
        const errorMessage = {
          id: uuidv4(),
          role: 'assistant',
          content:
            error.response?.data?.detail ||
            'Sorry, something went wrong. Please try again.',
          queryType: 'error',
          citations: [],
          contextSufficient: false,
          timestamp: Date.now(),
          isError: true,
        };

        setMessages((prev) => [...prev, errorMessage]);
      } finally {
        setIsLoading(false);
      }
    },
    [sessionId, isLoading]
  );

  const resetChat = useCallback(() => {
    setMessages([]);
    setSessionId(uuidv4());
    setIsLoading(false);
  }, []);

  return {
    messages,
    isLoading,
    sessionId,
    sendMessage,
    resetChat,
    messagesEndRef,
  };
}
