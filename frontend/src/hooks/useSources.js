import { useState, useCallback, useEffect } from 'react';
import { getSources as fetchSourcesAPI, selectSources as selectSourcesAPI } from '../api/client';

/**
 * Custom hook for source state management.
 *
 * @returns {{
 *   sources: Object,
 *   selectedIds: Set<string>,
 *   isLoading: boolean,
 *   fetchSources: () => Promise<void>,
 *   toggleSource: (id: string) => void,
 *   selectAll: () => void,
 *   deselectAll: () => void,
 *   addSource: (source: Object) => void,
 *   sourceCount: number,
 * }}
 */
export function useSources() {
  const [sources, setSources] = useState({});
  const [selectedIds, setSelectedIds] = useState(new Set());
  const [isLoading, setIsLoading] = useState(false);

  const fetchSources = useCallback(async () => {
    setIsLoading(true);
    try {
      const data = await fetchSourcesAPI();
      setSources(data.sources || {});

      // Auto-select all sources on first load
      const ids = Object.keys(data.sources || {});
      setSelectedIds((prev) => {
        if (prev.size === 0 && ids.length > 0) {
          return new Set(ids);
        }
        // Keep only IDs that still exist
        const next = new Set();
        for (const id of prev) {
          if (ids.includes(id)) next.add(id);
        }
        return next;
      });
    } catch (err) {
      console.error('Failed to fetch sources:', err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Sync selected sources to backend whenever selectedIds changes
  useEffect(() => {
    if (selectedIds.size > 0) {
      selectSourcesAPI([...selectedIds]).catch(() => {});
    }
  }, [selectedIds]);

  // Fetch on mount
  useEffect(() => {
    fetchSources();
  }, [fetchSources]);

  const toggleSource = useCallback((id) => {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  }, []);

  const selectAll = useCallback(() => {
    setSelectedIds(new Set(Object.keys(sources)));
  }, [sources]);

  const deselectAll = useCallback(() => {
    setSelectedIds(new Set());
  }, []);

  const addSource = useCallback((source) => {
    setSources((prev) => ({
      ...prev,
      [source.source_id]: {
        source_id: source.source_id,
        name: source.source_name,
        type: source.source_type,
        url: source.video_url || undefined,
      },
    }));
    setSelectedIds((prev) => new Set([...prev, source.source_id]));
  }, []);

  return {
    sources,
    selectedIds,
    isLoading,
    fetchSources,
    toggleSource,
    selectAll,
    deselectAll,
    addSource,
    sourceCount: Object.keys(sources).length,
  };
}
