import React, { useState } from 'react';
import { X, Download, Copy, Check, Award, Sparkles } from 'lucide-react';

export default function ShareCardModal({ sessionId, defaultScore, isOpen, onClose }) {
  const [nickname, setNickname] = useState('Candidate');
  const [loading, setLoading] = useState(false);
  const [cardData, setCardData] = useState(null);
  const [copied, setCopied] = useState(false);

  const [error, setError] = useState('');
  if (!isOpen) return null;

  const handleGenerate = async (e) => {
    e.preventDefault();
    if (!nickname.trim()) return;

    setLoading(true);
    setError('');
    try {
      const res = await fetch('/api/card/generate', {
        method: 'POST', signal: AbortSignal.timeout(20000),
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          nickname: nickname,
          score: defaultScore ?? 0,
          badge: defaultScore >= 70 ? 'Placement Ready Scholar' : 'Active Career Explorer'
        })
      });
      if (!res.ok) throw Error();
      const data = await res.json();
      setCardData(data);
    } catch (err) {
      setError('Card unavailable. Please retry.');
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = async () => {
    if (!cardData) return;
    try {
      await navigator.clipboard.writeText(cardData.invite_url);
    } catch {
      setError('Clipboard unavailable. Copy the link manually.');
      return;
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-xs">
      <div className="bg-white rounded-2xl shadow-2xl max-w-xl w-full max-h-[90dvh] overflow-y-auto border border-slate-200">
        {error && <p role="alert" className="bg-rose-50 text-rose-800 p-3 text-sm">{error}</p>}
        {/* Header */}
        <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Award size={18} className="text-amber-400" />
            <div>
              <h3 className="font-semibold text-sm">Branded Achievement Share Card</h3>
              <p className="text-xs text-slate-400">1200x630 High Resolution * Zero Toxic Rankings</p>
            </div>
          </div>
          <button aria-label="Close" onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-md">
            <X size={18} />
          </button>
        </div>

        {/* Body */}
        <div className="p-6">
          {!cardData ? (
            <form onSubmit={handleGenerate} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Your Name or Nickname for the Card
                </label>
                <input
                  type="text"
                  value={nickname}
                  onChange={(e) => setNickname(e.target.value)}
                  placeholder="e.g. Alex Johnson"
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:outline-none focus:ring-2 focus:ring-blue-600 focus:border-blue-600"
                  required
                />
                <p className="text-[11px] text-slate-500 mt-1">
                  Card will display readiness score: <strong>{defaultScore ?? 0}/100</strong> and product badges.
                </p>
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 border border-slate-200 hover:bg-slate-50 rounded-xl text-xs text-slate-600 font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="px-5 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-medium shadow-xs disabled:opacity-50 transition"
                >
                  {loading ? 'Rendering Card...' : 'Generate 1200x630 Card'}
                </button>
              </div>
            </form>
          ) : (
            <div className="space-y-4">
              {/* Image Preview */}
              <div className="relative rounded-xl overflow-hidden border border-slate-200 bg-slate-900 shadow-inner">
                <img
                  src={cardData.card_url}
                  alt="Placement Share Card"
                  className="w-full h-auto object-cover"
                />
              </div>

              {/* Invite Code row */}
              <div className="flex items-center justify-between p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs">
                <div>
                  <span className="text-slate-500">Your Invite Code: </span>
                  <strong className="font-mono text-slate-900">{cardData.invite_code}</strong>
                </div>
                <button
                  onClick={handleCopy}
                  className="flex items-center gap-1 text-blue-600 hover:text-blue-700 font-medium"
                >
                  {copied ? <Check size={14} className="text-emerald-600" /> : <Copy size={14} />}
                  <span>{copied ? 'Copied!' : 'Copy Link'}</span>
                </button>
              </div>

              <p className="break-all text-xs text-slate-500">{cardData.invite_url}</p>
              {/* Download CTA */}
              <div className="flex gap-2 pt-2">
                <a
                  href={cardData.card_url}
                  download={`cjn_readiness_${cardData.invite_code}.png`}
                  className="flex-1 flex items-center justify-center gap-2 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs transition shadow-xs text-center"
                >
                  <Download size={14} />
                  <span>Download High-Res PNG</span>
                </a>
                <button
                  onClick={() => setCardData(null)}
                  className="px-4 py-2.5 border border-slate-200 hover:bg-slate-50 rounded-xl text-xs text-slate-600 font-medium"
                >
                  Edit Name
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
