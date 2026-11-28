import React, { useState } from 'react';
import { ThumbsUp, ThumbsDown, ExternalLink, ShieldAlert, Award, Briefcase } from 'lucide-react';

export default function MessageBubble({ message, onFeedback }) {
  const isUser = message.sender === 'user';
  const [feedbackGiven, setFeedbackGiven] = useState(message.feedback || null);

  const handleVote = (rating) => {
    if (feedbackGiven === rating) return;
    setFeedbackGiven(rating);
    if (onFeedback && message.id) {
      onFeedback(message.id, rating);
    }
  };

  if (isUser) {
    return (
      <div className="flex justify-end mb-4">
        <div className="max-w-[80%] sm:max-w-[70%] bg-slate-900 text-white px-4 py-3 rounded-2xl rounded-tr-sm text-sm leading-relaxed shadow-sm">
          {message.content}
        </div>
      </div>
    );
  }

  const confidencePct = message.confidence ? Math.round(message.confidence * 100) : null;
  const isLowConfidence = message.confidence && message.confidence < 0.42;

  return (
    <div className="flex justify-start mb-6">
      <div className="max-w-[85%] sm:max-w-[75%] bg-white border border-slate-200 text-slate-900 p-4 rounded-2xl rounded-tl-sm text-sm shadow-sm space-y-3">
        {/* Header metadata pill row */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          {message.product && message.product !== 'unknown' && message.product !== 'both' && (
            <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-medium ${
              message.product === 'Smart Cookie'
                ? 'bg-amber-50 text-amber-800 border border-amber-200'
                : 'bg-indigo-50 text-indigo-800 border border-indigo-200'
            }`}>
              {message.product === 'Smart Cookie' ? <Award size={12} /> : <Briefcase size={12} />}
              {message.product}
            </span>
          )}

          {confidencePct !== null && (
            <span className={`px-2 py-0.5 rounded-md font-mono text-[11px] font-medium ${
              isLowConfidence
                ? 'bg-rose-50 text-rose-700 border border-rose-200'
                : 'bg-slate-100 text-slate-700 border border-slate-200'
            }`}>
              {confidencePct}% confidence
            </span>
          )}

          {message.guardrail_triggered && (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-medium bg-red-50 text-red-700 border border-red-200">
              <ShieldAlert size={12} />
              Policy Guardrail
            </span>
          )}
        </div>

        {/* Message body */}
        <div className="text-slate-800 leading-relaxed whitespace-pre-wrap">
          {message.content}
        </div>

        {/* Sources citation section */}
        {message.sources && message.sources.length > 0 && (
          <div className="pt-2 border-t border-slate-100">
            <p className="text-xs font-semibold text-slate-500 mb-1.5">Referenced Knowledge:</p>
            <div className="flex flex-wrap gap-1.5">
              {message.sources.map((src, i) => (
                <span
                  key={i}
                  className="inline-flex items-center gap-1 text-[11px] bg-slate-50 text-slate-600 px-2 py-1 rounded border border-slate-200"
                >
                  <ExternalLink size={10} className="text-slate-400" />
                  {src}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Action & Feedback row */}
        <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-xs text-slate-400">
          <span>Was this helpful?</span>
          <div className="flex items-center gap-1">
            <button
              onClick={() => handleVote(1)}
              className={`p-1.5 rounded-md hover:bg-slate-100 transition-colors ${
                feedbackGiven === 1 ? 'text-emerald-600 bg-emerald-50 border border-emerald-200' : 'text-slate-400 hover:text-slate-600'
              }`}
              title="Helpful response"
            >
              <ThumbsUp size={14} />
            </button>
            <button
              onClick={() => handleVote(-1)}
              className={`p-1.5 rounded-md hover:bg-slate-100 transition-colors ${
                feedbackGiven === -1 ? 'text-rose-600 bg-rose-50 border border-rose-200' : 'text-slate-400 hover:text-slate-600'
              }`}
              title="Not helpful"
            >
              <ThumbsDown size={14} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}