import React, { useState } from 'react';
import { ThumbsUp, ThumbsDown, ExternalLink, ShieldAlert, Award, Briefcase, ArrowRight, CornerDownRight } from 'lucide-react';
import OpeningButtons from './OpeningButtons';

export default function MessageBubble({ message, onFeedback, onSelectAction, onSendMessage }) {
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
        <div className="max-w-[80%] sm:max-w-[70%] bg-slate-900 text-white px-4 py-3 rounded-2xl rounded-tr-sm text-xs leading-relaxed shadow-xs">
          {message.content}
        </div>
      </div>
    );
  }

  const showDebug = import.meta.env.VITE_SHOW_DEBUG === 'true';
  const confidencePct = message.confidence ? Math.round(message.confidence * 100) : null;
  const isLowConfidence = message.confidence && message.confidence < 0.42;

  // Filter sources to ensure only official websites, never internal PDF names or file paths
  const cleanSources = (message.sources || []).map(src => {
    if (!src || !src.startsWith('http')) {
      return src && src.toLowerCase().includes('cjn') ? 'https://cjnnow.com/' : 'https://smartcookie.in/';
    }
    return src;
  }).filter((v, i, a) => a.indexOf(v) === i);

  return (
    <div className="flex justify-start mb-6">
      <div className="max-w-[85%] sm:max-w-[75%] bg-white border border-slate-200 text-slate-900 p-4 rounded-2xl rounded-tl-sm text-xs shadow-xs space-y-3">
        {/* Header metadata pill row (only shown when debug is enabled or for clean product tag) */}
        {(showDebug || (message.product && message.product !== 'unknown' && message.product !== 'both')) && (
          <div className="flex flex-wrap items-center gap-2 text-[11px]">
            {message.product && message.product !== 'unknown' && message.product !== 'both' && (
              <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-medium ${
                message.product === 'Smart Cookie'
                  ? 'bg-amber-50 text-amber-800 border border-amber-200'
                  : 'bg-blue-50 text-blue-800 border border-blue-200'
              }`}>
                {message.product === 'Smart Cookie' ? <Award size={12} /> : <Briefcase size={12} />}
                {message.product}
              </span>
            )}

            {showDebug && confidencePct !== null && (
              <span className={`px-2 py-0.5 rounded-md font-mono text-[11px] font-medium ${
                isLowConfidence
                  ? 'bg-rose-50 text-rose-700 border border-rose-200'
                  : 'bg-slate-100 text-slate-700 border border-slate-200'
              }`}>
                {confidencePct}% confidence
              </span>
            )}

            {showDebug && message.guardrail_triggered && (
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md font-medium bg-red-50 text-red-700 border border-red-200">
                <ShieldAlert size={12} />
                {message.guardrail_triggered}
              </span>
            )}
          </div>
        )}

        {/* Message body or Thinking State */}
        {!message.content ? (
          <div className="flex items-center gap-2 text-slate-400 py-1">
            <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce"></span>
            <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:0.2s]"></span>
            <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:0.4s]"></span>
            <span className="text-[11px] text-slate-400 ml-1">Synthesizing answer & matching next step...</span>
          </div>
        ) : (
          <div className="text-slate-800 leading-relaxed whitespace-pre-wrap text-xs">
            {message.content}
          </div>
        )}

        {/* Initial 4 quick-reply buttons (if on welcome message) */}
        {message.buttons && message.buttons.length > 0 && (
          <OpeningButtons buttons={message.buttons} onSelectAction={onSelectAction} />
        )}

        {/* Reply Contract: Bridge sentence */}
        {message.bridge && (
          <div className="pt-2 border-t border-slate-100 flex items-start gap-1.5 text-slate-600 italic">
            <CornerDownRight size={13} className="text-blue-500 mt-0.5 shrink-0" />
            <span>{message.bridge}</span>
          </div>
        )}

        {/* Reply Contract: Primary Outbound CTA Button */}
        {message.cta && message.cta.label && (
          <div className="pt-1 flex flex-col items-start gap-1">
            <a
              href={message.cta.url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs transition shadow-2xs group"
            >
              <span>{message.cta.label}</span>
              <ArrowRight size={13} className="group-hover:translate-x-0.5 transition-transform" />
            </a>
            {message.cta.note && (
              <span className="text-[10px] text-slate-400 italic">
                {message.cta.note}
              </span>
            )}
          </div>
        )}

        {/* Follow-up Chips */}
        {message.follow_up_chips && message.follow_up_chips.length > 0 && (
          <div className="pt-2 flex flex-wrap gap-1.5">
            {message.follow_up_chips.map((chip, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => onSendMessage && onSendMessage(chip)}
                className="text-[11px] bg-slate-50 hover:bg-blue-50 text-slate-700 hover:text-blue-700 border border-slate-200 hover:border-blue-200 px-2.5 py-1 rounded-full transition-colors cursor-pointer"
              >
                {chip}
              </button>
            ))}
          </div>
        )}

        {/* Optional Cross-Sell Banner (Only rendered if text and url are present and non-empty) */}
        {message.cross_sell && message.cross_sell.text && message.cross_sell.text.trim().length > 0 && message.cross_sell.url && (
          <div className="p-2.5 bg-emerald-50/70 border border-emerald-200 rounded-xl flex items-center justify-between gap-2 text-[11px] text-emerald-900">
            <span className="leading-tight">{message.cross_sell.text}</span>
            <a
              href={message.cross_sell.url}
              target="_blank"
              rel="noopener noreferrer"
              className="shrink-0 font-semibold text-emerald-700 hover:text-emerald-800 underline hover:no-underline"
            >
              {message.cross_sell.label || "Learn More"}
            </a>
          </div>
        )}

        {/* Sources citation section */}
        {cleanSources.length > 0 && (
          <div className="pt-2 border-t border-slate-100">
            <p className="text-[11px] font-semibold text-slate-500 mb-1">Learn more:</p>
            <div className="flex flex-wrap gap-1.5">
              {cleanSources.map((src, i) => (
                <a
                  key={i}
                  href={src}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-[10px] bg-slate-50 hover:bg-slate-100 text-blue-600 hover:text-blue-700 px-2 py-0.5 rounded border border-slate-200 transition-colors"
                >
                  <ExternalLink size={10} className="text-slate-400" />
                  {src}
                </a>
              ))}
            </div>
          </div>
        )}

        {/* Action & Feedback row (only shown once response has arrived) */}
        {message.content && message.content.trim().length > 0 && (
          <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400">
            <span>Was this helpful?</span>
            <div className="flex items-center gap-1">
              <button
                onClick={() => handleVote(1)}
                className={`p-1 rounded hover:bg-slate-100 transition-colors ${
                  feedbackGiven === 1 ? 'text-emerald-600 bg-emerald-50 border border-emerald-200' : 'text-slate-400 hover:text-slate-600'
                }`}
                title="Helpful response"
              >
                <ThumbsUp size={13} />
              </button>
              <button
                onClick={() => handleVote(-1)}
                className={`p-1 rounded hover:bg-slate-100 transition-colors ${
                  feedbackGiven === -1 ? 'text-rose-600 bg-rose-50 border border-rose-200' : 'text-slate-400 hover:text-slate-600'
                }`}
                title="Not helpful"
              >
                <ThumbsDown size={13} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
