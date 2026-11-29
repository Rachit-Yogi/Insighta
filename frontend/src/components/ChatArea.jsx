import React, { useState } from 'react';
import MessageBubble from './MessageBubble';
import { Send, Brain, Loader2 } from 'lucide-react';

/**
 * Main chat area: message list + input bar.
 */
export default function ChatArea({
  messages,
  isLoading,
  onSendMessage,
  selectedSourceIds,
  sourceCount,
  messagesEndRef,
}) {
  const [input, setInput] = useState('');

  const handleSend = () => {
    if (!input.trim() || isLoading) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const noSources = sourceCount === 0;
  const noneSelected = selectedSourceIds.size === 0;

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto py-6">
        {messages.length === 0 ? (
          /* Empty state */
          <div className="flex flex-col items-center justify-center h-full text-center px-6">
            <div className="w-16 h-16 rounded-2xl bg-indigo-600/15 flex items-center justify-center mb-5">
              <Brain size={32} className="text-indigo-400" />
            </div>
            <h2 className="text-xl font-semibold text-slate-200 mb-2">
              Welcome to Insighta
            </h2>
            <p className="text-sm text-slate-500 max-w-md leading-relaxed">
              {noSources
                ? 'Upload a PDF or add a YouTube video to get started. Then ask questions about your sources.'
                : 'Your sources are ready. Select the ones you want to query and start asking questions.'}
            </p>
          </div>
        ) : (
          <div className="space-y-1 max-w-4xl mx-auto">
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}

            {/* Loading indicator */}
            {isLoading && (
              <div className="flex gap-3 px-4 py-2">
                <div className="w-8 h-8 rounded-lg bg-indigo-600/20 flex items-center justify-center flex-shrink-0">
                  <Loader2 size={16} className="text-indigo-400 animate-spin" />
                </div>
                <div className="bg-slate-800/80 border border-slate-700/40 rounded-2xl rounded-bl-md px-4 py-3">
                  <div className="flex gap-1.5">
                    <div className="w-2 h-2 rounded-full bg-indigo-400 typing-dot" />
                    <div className="w-2 h-2 rounded-full bg-indigo-400 typing-dot" />
                    <div className="w-2 h-2 rounded-full bg-indigo-400 typing-dot" />
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input bar */}
      <div className="border-t border-slate-800 bg-slate-950/80 backdrop-blur-sm px-4 py-3">
        <div className="max-w-4xl mx-auto">
          {noneSelected && !noSources && (
            <p className="text-xs text-amber-400/80 mb-2 px-1">
              ⚠ No sources selected. Select at least one source from the sidebar.
            </p>
          )}
          <div className="flex items-end gap-2">
            <div className="flex-1 relative">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask a question about your sources…"
                rows={1}
                className="w-full px-4 py-3 rounded-xl bg-slate-800/80 border border-slate-700/50
                           text-sm text-slate-200 placeholder-slate-500
                           focus:outline-none focus:ring-2 focus:ring-indigo-500/40 focus:border-indigo-500/50
                           resize-none transition-all"
                style={{ maxHeight: '120px' }}
                onInput={(e) => {
                  e.target.style.height = 'auto';
                  e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px';
                }}
              />
            </div>
            <button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="p-3 rounded-xl bg-indigo-600 hover:bg-indigo-500
                         text-white transition-all
                         disabled:bg-slate-800 disabled:text-slate-600 disabled:cursor-not-allowed
                         flex-shrink-0"
            >
              {isLoading ? (
                <Loader2 size={18} className="animate-spin" />
              ) : (
                <Send size={18} />
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
