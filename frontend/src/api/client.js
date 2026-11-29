import axios from 'axios';

const client = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Upload a PDF file.
 * @param {File} file
 * @param {function} onProgress - optional progress callback (0-100)
 * @returns {Promise<{message, source_id, source_name, source_type}>}
 */
export async function uploadPDF(file, onProgress) {
  const formData = new FormData();
  formData.append('file', file);

  const { data } = await client.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (e) => {
      if (onProgress && e.total) {
        onProgress(Math.round((e.loaded * 100) / e.total));
      }
    },
  });
  return data;
}

/**
 * Upload a YouTube URL.
 * @param {string} url
 * @returns {Promise<{message, source_id, source_name, source_type, video_url, video_id}>}
 */
export async function uploadYouTube(url) {
  const { data } = await client.post('/youtube', { url });
  return data;
}

/**
 * Fetch all uploaded sources.
 * @returns {Promise<{sources: Object, count: number}>}
 */
export async function getSources() {
  const { data } = await client.get('/sources');
  return data;
}

/**
 * Set selected sources on the backend.
 * @param {string[]} ids
 */
export async function selectSources(ids) {
  const { data } = await client.post('/sources/select', { selected_source_ids: ids });
  return data;
}

/**
 * Send a query to the AI.
 * @param {string} question
 * @param {string} sessionId
 * @param {string[]} selectedSources
 * @returns {Promise<{query_type, answer, citations, context_sufficient, selected_sources}>}
 */
export async function sendQuery(question, sessionId, selectedSources) {
  const { data } = await client.post('/query', {
    question,
    session_id: sessionId,
    selected_sources: selectedSources,
  });
  return data;
}

/**
 * Health check.
 * @returns {Promise<Object>}
 */
export async function healthCheck() {
  const { data } = await client.get('/health');
  return data;
}

export default client;
