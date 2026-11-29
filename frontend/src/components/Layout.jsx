import React from 'react';
import Sidebar from './Sidebar';
import ChatArea from './ChatArea';

/**
 * Main layout: sidebar + chat area side by side.
 */
export default function Layout({
  // Source props
  sources,
  selectedIds,
  onToggleSource,
  onSelectAll,
  onDeselectAll,
  onSourceAdded,
  // Chat props
  messages,
  isLoading,
  onSendMessage,
  onNewChat,
  messagesEndRef,
}) {
  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-950">
      {/* Sidebar */}
      <Sidebar
        sources={sources}
        selectedIds={selectedIds}
        onToggleSource={onToggleSource}
        onSelectAll={onSelectAll}
        onDeselectAll={onDeselectAll}
        onSourceAdded={onSourceAdded}
        onNewChat={onNewChat}
      />

      {/* Main content */}
      <main className="flex-1 min-w-0">
        <ChatArea
          messages={messages}
          isLoading={isLoading}
          onSendMessage={onSendMessage}
          selectedSourceIds={selectedIds}
          sourceCount={Object.keys(sources).length}
          messagesEndRef={messagesEndRef}
        />
      </main>
    </div>
  );
}
