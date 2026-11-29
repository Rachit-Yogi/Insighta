import React from 'react';
import { formatTimestamp, youtubeTimestampUrl } from '../utils/formatters';
import { FileText, Youtube, ExternalLink } from 'lucide-react';

/**
 * A small pill-shaped citation badge.
 * - YouTube citations show a clickable timestamp.
 * - PDF citations show a page number.
 */
export default function CitationBadge({ citation }) {
  if (!citation) return null;

  const isYouTube = citation.type === 'youtube';

  if (isYouTube) {
    const seconds = citation.seconds ?? 0;
    const display = citation.timestamp || formatTimestamp(seconds);
    const href = youtubeTimestampUrl(citation.url, seconds);

    return (
      <a
        href={href}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full
                   bg-red-500/15 text-red-400 text-xs font-medium
                   hover:bg-red-500/25 transition-colors cursor-pointer"
      >
        <Youtube size={12} />
        <span>{display}</span>
        <ExternalLink size={10} className="opacity-60" />
      </a>
    );
  }

  // PDF citation
  const page = citation.page ?? '?';
  return (
    <span
      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full
                 bg-indigo-500/15 text-indigo-400 text-xs font-medium"
    >
      <FileText size={12} />
      <span>Page {page}</span>
    </span>
  );
}
