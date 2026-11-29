/**
 * Format seconds into a MM:SS or HH:MM:SS timestamp string.
 * @param {number} totalSeconds
 * @returns {string}
 */
export function formatTimestamp(totalSeconds) {
  if (totalSeconds == null || isNaN(totalSeconds)) return '';

  const seconds = Math.floor(totalSeconds);
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;

  const pad = (n) => String(n).padStart(2, '0');

  if (h > 0) {
    return `${h}:${pad(m)}:${pad(s)}`;
  }
  return `${m}:${pad(s)}`;
}

/**
 * Build a YouTube URL that starts at a given number of seconds.
 * @param {string} url - base YouTube URL
 * @param {number} seconds
 * @returns {string}
 */
export function youtubeTimestampUrl(url, seconds) {
  if (!url || seconds == null) return url || '#';
  try {
    const u = new URL(url);
    u.searchParams.set('t', `${Math.floor(seconds)}s`);
    return u.toString();
  } catch {
    return url;
  }
}

/**
 * Truncate text to a maximum length with ellipsis.
 * @param {string} text
 * @param {number} maxLen
 * @returns {string}
 */
export function truncate(text, maxLen = 40) {
  if (!text) return '';
  return text.length > maxLen ? text.slice(0, maxLen) + '…' : text;
}

/**
 * Capitalise the first letter of a string.
 * @param {string} str
 * @returns {string}
 */
export function capitalize(str) {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1);
}
