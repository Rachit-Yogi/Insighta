import React, { useState } from 'react';
import SourceList from './SourceList';
import UploadModal from './UploadModal';
import { Brain, Plus, MessageSquarePlus } from 'lucide-react';

/**
 * Left sidebar: logo, new chat, upload, source list.
 */
export default function Sidebar({
  sources,
  selectedIds,
  onToggleSource,
  onSelectAll,
  onDeselectAll,
  onSourceAdded,
  onNewChat,
}) {
  const [showUpload, setShowUpload] = useState(false);

  return (
    <>
      <aside className="w-80 h-screen flex flex-col bg-slate-900/70 border-r border-slate-800/60 flex-shrink-0">
        {/* Logo */}
        <div className="px-5 py-5 flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-indigo-600/20 flex items-center justify-center">
            <Brain size={20} className="text-indigo-400" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white tracking-tight">Insighta</h1>
            <p className="text-[11px] text-slate-500 -mt-0.5">AI Research Assistant</p>
          </div>
        </div>

        {/* Divider */}
        <div className="mx-4 border-t border-slate-800/60" />

        {/* Actions */}
        <div className="px-4 py-3 flex flex-col gap-2">
          <button
            onClick={onNewChat}
            className="flex items-center justify-center gap-2 w-full py-2.5 rounded-xl
                       text-sm font-medium transition-all
                       bg-slate-800/60 hover:bg-slate-800 text-slate-300 hover:text-white
                       border border-slate-700/40 hover:border-slate-600"
          >
            <MessageSquarePlus size={16} />
            New Chat
          </button>

          <button
            onClick={() => setShowUpload(true)}
            className="flex items-center justify-center gap-2 w-full py-2.5 rounded-xl
                       text-sm font-medium transition-all
                       bg-indigo-600 hover:bg-indigo-500 text-white"
          >
            <Plus size={16} />
            Add Source
          </button>
        </div>

        {/* Divider */}
        <div className="mx-4 border-t border-slate-800/60" />

        {/* Source list */}
        <div className="flex-1 overflow-hidden py-3">
          <SourceList
            sources={sources}
            selectedIds={selectedIds}
            onToggle={onToggleSource}
            onSelectAll={onSelectAll}
            onDeselectAll={onDeselectAll}
          />
        </div>

        {/* Footer */}
        <div className="px-4 py-3 border-t border-slate-800/60">
          <p className="text-[11px] text-slate-600 text-center">
            Powered by AI · v2.0
          </p>
        </div>
      </aside>

      {/* Upload modal */}
      <UploadModal
        isOpen={showUpload}
        onClose={() => setShowUpload(false)}
        onSourceAdded={(source) => {
          onSourceAdded(source);
          setShowUpload(false);
        }}
      />
    </>
  );
}
