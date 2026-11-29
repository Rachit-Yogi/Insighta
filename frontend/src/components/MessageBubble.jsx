import React from 'react';
import ReactMarkdown from 'react-markdown';
import CitationBadge from './CitationBadge';
import { User, Bot, AlertTriangle, Sparkles, BookOpen, MessageSquare } from 'lucide-react';
import { capitalize } from '../utils/formatters';

/**
 * Renders a single chat message bubble.
 */
export default function MessageBubble({ message }) {
  const isUser = message.role === 'user';

  // Query type badge config
  const queryTypeBadge = () => {
    if (isUser || !message.queryType) return null;

    const config = {
      specific: { icon: Sparkles, color: 'text-indigo-400 bg-indigo-500/10' },
      summary: { icon: BookOpen, color: 'text-amber-400 bg-amber-500/10' },
      conversational: { icon: MessageSquare, color: 'text-emerald-400 bg-emerald-500/10' },
      error: { icon: AlertTriangle, color: 'text-red-400 bg-red-500/10' },
    };

    const cfg = config[message.queryType] || config.conversational;
    const Icon = cfg.icon;

    return (
      <span
        className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px]
                     font-medium ${cfg.color}`}
      >
        <Icon size={11} />
        {capitalize(message.queryType)}
      </span>
    );
  };

  return (
    <div
      className={`flex gap-3 px-4 py-2 ${
        isUser ? 'justify-end' : 'justify-start'
      }`}
    >
      {/* AI avatar */}
      {!isUser && (
        <div className="flex-shrink-0 mt-1">
          <div className="w-8 h-8 rounded-lg bg-indigo-600/20 flex items-center justify-center">
            <Bot size={16} className="text-indigo-400" />
          </div>
        </div>
      )}

      {/* Bubble */}
      <div
        className={`max-w-[75%] min-w-[60px] ${
          isUser ? 'order-first' : ''
        }`}
      >
        <div
          className={`rounded-2xl px-4 py-3 ${
            isUser
              ? 'bg-indigo-600 text-white rounded-br-md'
              : message.isError
                ? 'bg-red-500/10 border border-red-500/20 text-red-300 rounded-bl-md'
                : 'bg-slate-800/80 border border-slate-700/40 text-slate-200 rounded-bl-md'
          }`}
        >
          {/* Query type */}
          {!isUser && message.queryType && (
            <div className="mb-2">{queryTypeBadge()}</div>
          )}

          {/* Content */}
          {isUser ? (
            <p className="text-sm leading-relaxed whitespace-pre-wrap">
              {message.content}
            </p>
          ) : (
            <div className="markdown-content text-sm leading-relaxed">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>
          )}
        </div>

        {/* Citations */}
        {!isUser && message.citations && message.citations.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-2 ml-1">
            {message.citations.map((cit, i) => (
              <CitationBadge key={i} citation={cit} />
            ))}
          </div>
        )}
      </div>

      {/* User avatar */}
      {isUser && (
        <div className="flex-shrink-0 mt-1">
          <div className="w-8 h-8 rounded-lg bg-indigo-600/30 flex items-center justify-center">
            <User size={16} className="text-indigo-300" />
          </div>
        </div>
      )}
    </div>
  );
}
