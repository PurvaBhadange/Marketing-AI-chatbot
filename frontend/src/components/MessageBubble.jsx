import React, { useState } from 'react';
import { ThumbsUp, ThumbsDown, ExternalLink, ShieldAlert, Briefcase, ArrowRight, CornerDownRight } from 'lucide-react';
import OpeningButtons from './OpeningButtons';
import DynamicAvatar from './DynamicAvatar';

function StructuredAnswer({ content }) {
  const lines = (content || '').split('\n');
  let hookRendered = false;

  return (
    <div className="max-w-[65ch] space-y-1.5 text-slate-800 selection:bg-blue-100">
      {lines.map((rawLine, idx) => {
        const line = rawLine.trim();
        if (!line) return null;

        if (line.startsWith('- ')) {
          return (
            <div key={idx} className="flex items-start gap-2 pl-0.5 text-xs leading-relaxed text-slate-700">
              <span className="w-1.5 h-1.5 rounded-full bg-blue-600/80 mt-1.5 shrink-0" />
              <span>{line.slice(2).trim()}</span>
            </div>
          );
        }

        const section = line.match(/^([^·]{1,35}) · (.+)$/);
        if (section) {
          return (
            <p key={idx} className="text-[13px] leading-relaxed text-slate-700 pt-1">
              <strong className="block font-semibold text-slate-900">{section[1]}</strong>
              {section[2]}
            </p>
          );
        }

        if (line.endsWith(':') && line.split(/\s+/).length <= 8) {
          return (
            <p key={idx} className="text-[11px] font-semibold text-slate-900 pt-1.5">
              {line}
            </p>
          );
        }

        if (!hookRendered && idx === 0) {
          hookRendered = true;
          return (
            <p key={idx} className="text-[13px] font-medium text-slate-900 leading-relaxed">
              {line}
            </p>
          );
        }

        return (
          <p key={idx} className="text-xs text-slate-700 leading-relaxed">
            {line}
          </p>
        );
      })}
    </div>
  );
}

export default function MessageBubble({ message, onFeedback, onSelectAction, onSendMessage, onOpenLeadModal }) {
  const isUser = message.sender === 'user';
  const [feedbackGiven, setFeedbackGiven] = useState(message.feedback || null);

  const handleVote = async (rating) => {
    if (feedbackGiven === rating) return;

    if (onFeedback && message.id) {
      if (await onFeedback(message.id, rating, message.answer_id || null)) setFeedbackGiven(rating);
    }
  };

  if (isUser) {
    return (
      <div className="flex justify-end mb-4 animate-in fade-in duration-200">
        <div className="user-text max-w-[85%] sm:max-w-[72%] bg-slate-900 text-white px-4 py-3 rounded-2xl rounded-tr-xs text-xs leading-relaxed shadow-xs">
          {message.content}
        </div>
      </div>
    );
  }

  if(message.buttons?.length){
    const [headline,...body]=message.content.split(/\n+/)
    return <section lang={message.lang}>
      <div className="hello"><h2>{headline}</h2>{body.map((line,i)=><div key={i}>{line}</div>)}</div>
      <OpeningButtons buttons={message.buttons} onSelectAction={onSelectAction}/>
    </section>
  }
  const showDebug = import.meta.env.VITE_SHOW_DEBUG === 'true';
  const confidencePct = message.confidence ? Math.round(message.confidence * 100) : null;
  const isLowConfidence = message.confidence && message.confidence < 0.42;

  // Filter sources to ensure only official CJN websites, never internal paths
  const cleanSources = (message.sources || []).map(src => {
    if (!src || !src.startsWith('http')) {
      return 'https://cjnnow.com/';
    }
    return src;
  }).filter((v, i, a) => a.indexOf(v) === i);

  const isPending = !message.content || message.content.length === 0;

  return (
    <div lang={message.lang} className="flex items-start gap-2.5 sm:gap-3 mb-5 animate-in fade-in duration-200">
      {/* Bot Avatar alongside message */}
      <DynamicAvatar size="sm" isGenerating={isPending} className="mt-0.5" />

      {/* Main Message Card */}
      <div className="flex-1 max-w-[88%] sm:max-w-[80%] bg-white border border-slate-200/90 text-slate-900 p-4 rounded-2xl rounded-tl-xs text-xs shadow-xs space-y-3 transition-shadow hover:shadow-sm">
        {/* Header metadata pill row (shown for product tag or debug info) */}
        {(showDebug || (message.product && message.product !== 'unknown' && message.product !== 'both')) && (
          <div className="flex flex-wrap items-center gap-2 text-[11px] pb-1">
            {message.product && message.product !== 'unknown' && message.product !== 'both' && (
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full font-medium shadow-2xs bg-blue-50 text-blue-800 border border-blue-200/80">
                <Briefcase size={12} className="text-blue-600" />
                <span>{message.product}</span>
              </span>
            )}

            {showDebug && confidencePct !== null && (
              <span className={`px-2 py-0.5 rounded-full font-mono text-[11px] font-medium ${
                isLowConfidence
                  ? 'bg-rose-50 text-rose-700 border border-rose-200'
                  : 'bg-slate-100 text-slate-700 border border-slate-200'
              }`}>
                {confidencePct}% confidence
              </span>
            )}

            {showDebug && message.guardrail_triggered && (
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full font-medium bg-red-50 text-red-700 border border-red-200">
                <ShieldAlert size={12} />
                {message.guardrail_triggered}
              </span>
            )}
          </div>
        )}

        {/* Message body or Thinking State */}
        {isPending ? (
          <div className="flex items-center gap-2.5 text-slate-500 py-1.5">
            <span className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-indigo-500 animate-bounce"></span>
              <span className="w-1.5 h-1.5 rounded-full bg-indigo-500 animate-bounce [animation-delay:0.2s]"></span>
              <span className="w-1.5 h-1.5 rounded-full bg-indigo-500 animate-bounce [animation-delay:0.4s]"></span>
            </span>
            <span className="text-[11px] font-medium text-slate-500">
              Synthesizing answer & matching next step...
            </span>
          </div>
        ) : (
          <><StructuredAnswer content={message.content} />
          {message.evidence?.length > 0 && (
            <details className="mt-3 text-xs text-slate-600">
              <summary className="cursor-pointer text-blue-700">CJN guide sources</summary>
              <div className="pt-1">October 2026 manuals · P = Platform, A = Alumni</div>
              <div>{message.evidence.join(' · ')}</div>
              <div>Career suggestions are guidance. The manuals document portal features.</div>
            </details>
          )}</>
        )}

        {/* Reply Contract: Bridge sentence */}
        {message.bridge && !isPending && (
          <div className="pt-2 border-t border-slate-100 flex items-start gap-2 text-slate-600 text-xs bg-slate-50/60 p-2.5 rounded-xl border border-slate-100">
            <CornerDownRight size={14} className="text-blue-500 mt-0.5 shrink-0" />
            <span className="italic leading-relaxed">{message.bridge}</span>
          </div>
        )}

        {/* Reply Contract: Primary Outbound CTA Button */}
        {message.cta && message.cta.label && !isPending && (
          <div className="pt-1 flex flex-col items-start gap-1">
            {message.cta.action_type === 'lead_modal' && onOpenLeadModal ? (
              <button
                type="button"
                onClick={() => onOpenLeadModal(message.cta.lead_type || 'college')}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs transition-colors shadow-xs group cursor-pointer"
              >
                <span>{message.cta.label}</span>
                <ArrowRight size={13} className="group-hover:translate-x-0.5 transition-transform" />
              </button>
            ) : (
              <a
                href={message.cta.url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs transition-colors shadow-xs group cursor-pointer"
              >
                <span>{message.cta.label}</span>
                <ArrowRight size={13} className="group-hover:translate-x-0.5 transition-transform" />
              </a>
            )}
            {message.cta.note && (
              <span className="text-[10px] text-slate-400 italic">
                {message.cta.note}
              </span>
            )}
          </div>
        )}

        {/* Follow-up Chips */}
        {message.follow_up_chips && message.follow_up_chips.length > 0 && !isPending && (
          <div className="pt-2 flex flex-wrap gap-1.5">
            {message.follow_up_chips.map((chip, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => onSendMessage && onSendMessage(chip)}
                className="text-[11px] bg-slate-50 hover:bg-blue-50/80 text-slate-700 hover:text-blue-700 border border-slate-200/90 hover:border-blue-300 px-3 py-1 rounded-full transition-all duration-150 cursor-pointer shadow-2xs hover:shadow-xs active:scale-95"
              >
                {chip}
              </button>
            ))}
          </div>
        )}

        {/* Optional Cross-Sell Banner */}
        {message.cross_sell && message.cross_sell.text && message.cross_sell.text.trim().length > 0 && message.cross_sell.url && !isPending && (
          <div className="p-3 bg-gradient-to-r from-emerald-50/80 to-teal-50/60 border border-emerald-200/80 rounded-xl flex items-center justify-between gap-2 text-[11px] text-emerald-900 shadow-2xs">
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
        {cleanSources.length > 0 && !isPending && (
          <div className="pt-2 border-t border-slate-100">
            <p className="text-[11px] font-semibold text-slate-500 mb-1.5">{({hi:'और जानें',mr:'अधिक माहिती'})[message.lang]||'Learn more:'}</p>
            <div className="flex flex-wrap gap-1.5">
              {cleanSources.map((src, i) => (
                <a
                  key={i}
                  href={src}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 text-[10px] bg-slate-50 hover:bg-slate-100 text-blue-600 hover:text-blue-700 px-2.5 py-0.5 rounded-lg border border-slate-200 transition-colors shadow-2xs"
                >
                  <ExternalLink size={10} className="text-slate-400" />
                  <span>{src}</span>
                </a>
              ))}
            </div>
          </div>
        )}

        {/* Action & Feedback row */}
        {!message.lang && message.content && message.content.trim().length > 0 && (
          <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400">
            <span>Was this helpful?</span>
            <div className="flex items-center gap-1">
              <button
                onClick={() => handleVote(1)}
                className={`p-1.5 rounded-lg transition-colors ${
                  feedbackGiven === 1 ? 'text-emerald-600 bg-emerald-50 border border-emerald-200' : 'text-slate-400 hover:text-slate-600 hover:bg-slate-50'
                }`}
                title="Helpful response"
              >
                <ThumbsUp size={12} />
              </button>
              <button
                onClick={() => handleVote(-1)}
                className={`p-1.5 rounded-lg transition-colors ${
                  feedbackGiven === -1 ? 'text-rose-600 bg-rose-50 border border-rose-200' : 'text-slate-400 hover:text-slate-600 hover:bg-slate-50'
                }`}
                title="Not helpful"
              >
                <ThumbsDown size={12} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
