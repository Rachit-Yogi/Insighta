import React, { useState, useRef } from 'react';
import { X, FileUp, Youtube, Upload, Loader2, CheckCircle2, AlertCircle } from 'lucide-react';
import { uploadPDF, uploadYouTube } from '../api/client';

const TABS = ['PDF', 'YouTube'];

/**
 * Modal dialog for uploading PDF files or YouTube URLs.
 */
export default function UploadModal({ isOpen, onClose, onSourceAdded }) {
  const [activeTab, setActiveTab] = useState('PDF');
  const [file, setFile] = useState(null);
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState(null); // { type: 'success'|'error', message }
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  if (!isOpen) return null;

  const reset = () => {
    setFile(null);
    setYoutubeUrl('');
    setProgress(0);
    setStatus(null);
    setIsUploading(false);
    setIsDragging(false);
  };

  const handleClose = () => {
    reset();
    onClose();
  };

  const handleTabSwitch = (tab) => {
    setActiveTab(tab);
    setStatus(null);
    setFile(null);
    setYoutubeUrl('');
    setProgress(0);
  };

  // ── PDF handlers ──────────────────────────────────────────
  const handleFileChange = (e) => {
    const selected = e.target.files?.[0];
    if (selected && selected.type === 'application/pdf') {
      setFile(selected);
      setStatus(null);
    } else if (selected) {
      setStatus({ type: 'error', message: 'Please select a valid PDF file.' });
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped && dropped.type === 'application/pdf') {
      setFile(dropped);
      setStatus(null);
    } else {
      setStatus({ type: 'error', message: 'Please drop a valid PDF file.' });
    }
  };

  const handleUploadPDF = async () => {
    if (!file) return;
    setIsUploading(true);
    setProgress(0);
    setStatus(null);
    try {
      const data = await uploadPDF(file, setProgress);
      setStatus({ type: 'success', message: `"${data.source_name}" uploaded successfully!` });
      onSourceAdded(data);
      setTimeout(handleClose, 1200);
    } catch (err) {
      setStatus({
        type: 'error',
        message: err.response?.data?.detail || 'Upload failed. Please try again.',
      });
    } finally {
      setIsUploading(false);
    }
  };

  // ── YouTube handler ───────────────────────────────────────
  const handleUploadYouTube = async () => {
    if (!youtubeUrl.trim()) return;
    setIsUploading(true);
    setStatus(null);
    try {
      const data = await uploadYouTube(youtubeUrl.trim());
      setStatus({ type: 'success', message: `"${data.source_name}" added successfully!` });
      onSourceAdded(data);
      setTimeout(handleClose, 1200);
    } catch (err) {
      setStatus({
        type: 'error',
        message: err.response?.data?.detail || 'Failed to add YouTube video. Please check the URL.',
      });
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={handleClose}
      />

      {/* Modal */}
      <div className="relative w-full max-w-lg mx-4 bg-slate-900 border border-slate-700/50
                      rounded-2xl shadow-2xl overflow-hidden animate-in fade-in zoom-in-95">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800">
          <h2 className="text-lg font-semibold text-slate-100">Add Source</h2>
          <button
            onClick={handleClose}
            className="p-1 rounded-lg hover:bg-slate-800 text-slate-400
                       hover:text-slate-200 transition-colors"
          >
            <X size={20} />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-slate-800">
          {TABS.map((tab) => (
            <button
              key={tab}
              onClick={() => handleTabSwitch(tab)}
              className={`flex-1 py-3 text-sm font-medium transition-colors relative
                ${
                  activeTab === tab
                    ? 'text-indigo-400'
                    : 'text-slate-500 hover:text-slate-300'
                }`}
            >
              <span className="flex items-center justify-center gap-2">
                {tab === 'PDF' ? <FileUp size={16} /> : <Youtube size={16} />}
                {tab}
              </span>
              {activeTab === tab && (
                <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-indigo-500" />
              )}
            </button>
          ))}
        </div>

        {/* Body */}
        <div className="p-6 min-h-[220px]">
          {activeTab === 'PDF' ? (
            <div className="space-y-4">
              {/* Drop zone */}
              <div
                onDrop={handleDrop}
                onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
                onDragLeave={() => setIsDragging(false)}
                onClick={() => fileInputRef.current?.click()}
                className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer
                           transition-all duration-200
                           ${
                             isDragging
                               ? 'drop-zone-active'
                               : 'border-slate-700 hover:border-slate-600'
                           }`}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,application/pdf"
                  onChange={handleFileChange}
                  className="hidden"
                />
                <Upload size={32} className="mx-auto mb-3 text-slate-500" />
                {file ? (
                  <p className="text-sm text-slate-200 font-medium">{file.name}</p>
                ) : (
                  <>
                    <p className="text-sm text-slate-300">
                      Drop a PDF here, or{' '}
                      <span className="text-indigo-400">click to browse</span>
                    </p>
                    <p className="text-xs text-slate-500 mt-1">PDF files only</p>
                  </>
                )}
              </div>

              {/* Progress bar */}
              {isUploading && (
                <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                  <div
                    className="bg-indigo-500 h-full rounded-full transition-all duration-300"
                    style={{ width: `${progress}%` }}
                  />
                </div>
              )}

              <button
                onClick={handleUploadPDF}
                disabled={!file || isUploading}
                className="w-full py-2.5 rounded-xl font-medium text-sm transition-all
                           bg-indigo-600 hover:bg-indigo-500 text-white
                           disabled:bg-slate-800 disabled:text-slate-600 disabled:cursor-not-allowed
                           flex items-center justify-center gap-2"
              >
                {isUploading ? (
                  <>
                    <Loader2 size={16} className="animate-spin" />
                    Uploading… {progress}%
                  </>
                ) : (
                  <>
                    <Upload size={16} />
                    Upload PDF
                  </>
                )}
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  YouTube URL
                </label>
                <input
                  type="url"
                  value={youtubeUrl}
                  onChange={(e) => {
                    setYoutubeUrl(e.target.value);
                    setStatus(null);
                  }}
                  placeholder="https://www.youtube.com/watch?v=..."
                  className="w-full px-4 py-2.5 rounded-xl bg-slate-800 border border-slate-700
                             text-slate-200 placeholder-slate-500 text-sm
                             focus:outline-none focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500
                             transition-all"
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !isUploading) handleUploadYouTube();
                  }}
                />
              </div>

              <button
                onClick={handleUploadYouTube}
                disabled={!youtubeUrl.trim() || isUploading}
                className="w-full py-2.5 rounded-xl font-medium text-sm transition-all
                           bg-indigo-600 hover:bg-indigo-500 text-white
                           disabled:bg-slate-800 disabled:text-slate-600 disabled:cursor-not-allowed
                           flex items-center justify-center gap-2"
              >
                {isUploading ? (
                  <>
                    <Loader2 size={16} className="animate-spin" />
                    Processing…
                  </>
                ) : (
                  <>
                    <Youtube size={16} />
                    Add YouTube Video
                  </>
                )}
              </button>
            </div>
          )}

          {/* Status feedback */}
          {status && (
            <div
              className={`mt-4 flex items-center gap-2 text-sm px-3 py-2.5 rounded-lg
                ${
                  status.type === 'success'
                    ? 'bg-emerald-500/10 text-emerald-400'
                    : 'bg-red-500/10 text-red-400'
                }`}
            >
              {status.type === 'success' ? (
                <CheckCircle2 size={16} />
              ) : (
                <AlertCircle size={16} />
              )}
              <span>{status.message}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
