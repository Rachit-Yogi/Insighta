import React from 'react';
import { FileText, Youtube, CheckSquare, Square } from 'lucide-react';
import { truncate } from '../utils/formatters';

/**
 * Renders the list of uploaded sources with checkboxes to select/deselect.
 */
export default function SourceList({
  sources,
  selectedIds,
  onToggle,
  onSelectAll,
  onDeselectAll,
}) {
  const entries = Object.values(sources);

  if (entries.length === 0) {
    return (
      <div className="px-4 py-6 text-center">
        <p className="text-sm text-slate-500">No sources yet.</p>
        <p className="text-xs text-slate-600 mt-1">
          Upload a PDF or add a YouTube link to get started.
        </p>
      </div>
    );
  }

  const allSelected = entries.every((s) => selectedIds.has(s.source_id));
  const noneSelected = entries.every((s) => !selectedIds.has(s.source_id));

  return (
    <div className="flex flex-col gap-1">
      {/* Select / Deselect All */}
      <div className="flex items-center justify-between px-4 pb-1">
        <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
          Sources ({entries.length})
        </span>
        <div className="flex gap-2">
          <button
            onClick={onSelectAll}
            disabled={allSelected}
            className="text-[11px] text-indigo-400 hover:text-indigo-300
                       disabled:text-slate-600 disabled:cursor-default transition-colors"
          >
            All
          </button>
          <span className="text-slate-700 text-[11px]">|</span>
          <button
            onClick={onDeselectAll}
            disabled={noneSelected}
            className="text-[11px] text-indigo-400 hover:text-indigo-300
                       disabled:text-slate-600 disabled:cursor-default transition-colors"
          >
            None
          </button>
        </div>
      </div>

      {/* Source items */}
      <div className="flex flex-col gap-0.5 max-h-[calc(100vh-380px)] overflow-y-auto px-2">
        {entries.map((source) => {
          const selected = selectedIds.has(source.source_id);
          const isPDF = source.type === 'pdf';
          const Icon = isPDF ? FileText : Youtube;

          return (
            <button
              key={source.source_id}
              onClick={() => onToggle(source.source_id)}
              className={`flex items-center gap-2.5 w-full text-left px-2.5 py-2 rounded-lg
                         transition-all duration-150 group
                         ${
                           selected
                             ? 'bg-indigo-500/10 text-slate-200'
                             : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-300'
                         }`}
            >
              {/* Checkbox */}
              <div className="flex-shrink-0">
                {selected ? (
                  <CheckSquare size={16} className="text-indigo-400" />
                ) : (
                  <Square
                    size={16}
                    className="text-slate-600 group-hover:text-slate-500"
                  />
                )}
              </div>

              {/* Icon */}
              <Icon
                size={14}
                className={`flex-shrink-0 ${
                  isPDF ? 'text-amber-500/70' : 'text-red-500/70'
                }`}
              />

              {/* Name */}
              <span className="text-sm truncate flex-1" title={source.name}>
                {truncate(source.name, 28)}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
