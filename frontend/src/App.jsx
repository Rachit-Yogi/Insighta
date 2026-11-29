import React from 'react';
import Layout from './components/Layout';
import { useChat } from './hooks/useChat';
import { useSources } from './hooks/useSources';

export default function App() {
  const {
    messages,
    isLoading,
    sendMessage,
    resetChat,
    messagesEndRef,
  } = useChat();

  const {
    sources,
    selectedIds,
    toggleSource,
    selectAll,
    deselectAll,
    addSource,
  } = useSources();

  const handleSendMessage = (question) => {
    sendMessage(question, [...selectedIds]);
  };

  return (
    <Layout
      // Sources
      sources={sources}
      selectedIds={selectedIds}
      onToggleSource={toggleSource}
      onSelectAll={selectAll}
      onDeselectAll={deselectAll}
      onSourceAdded={addSource}
      // Chat
      messages={messages}
      isLoading={isLoading}
      onSendMessage={handleSendMessage}
      onNewChat={resetChat}
      messagesEndRef={messagesEndRef}
    />
  );
}
