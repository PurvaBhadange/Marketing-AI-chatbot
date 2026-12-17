import CopyReview from './CopyReview';
import React from 'react';
import { RefreshCw, ClipboardCheck, MessageSquarePlus, Sparkles } from 'lucide-react';
import DynamicAvatar from './DynamicAvatar';

export default function ChatHeader({
  sessionId, starting, onErase,
  isGenerating = false,
  onResetSession,
  onOpenAssessment,
  onOpenLeadModal
}) {
  return (
    <header className="bg-white/85 backdrop-blur-md border-b border-slate-200/80 px-4 sm:px-6 py-3 flex flex-wrap gap-2 items-center justify-between sticky top-0 z-20 transition-all duration-200">
      {/* Left: Dynamic Brand Avatar & Identity */}
      <div className="flex items-center gap-3">
        <DynamicAvatar size="md" isGenerating={isGenerating} />
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-sm font-semibold text-slate-900 tracking-tight">
              CJN assistant
            </h1>
            <span className={`hidden sm:inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium border transition-colors ${
              isGenerating
                ? 'bg-indigo-50 text-indigo-700 border-indigo-200'
                : 'bg-emerald-50 text-emerald-700 border-emerald-200/80'
            }`}>
              <Sparkles size={11} className={isGenerating ? 'animate-spin text-indigo-600' : 'text-emerald-500'} />
              <span>{isGenerating ? 'Thinking...' : 'AI assistant'}</span>
            </span>
          </div>
          <p className="text-[11px] text-slate-500 font-normal">
            Continuous Job Network
          </p>
        </div>
      </div>

      {/* Right: Quick Action Buttons */}
      <div className="flex flex-wrap items-center gap-1.5 sm:gap-2">
        <CopyReview />
        <button disabled={!sessionId || starting || isGenerating}
          onClick={onOpenAssessment}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-700 bg-blue-50/80 hover:bg-blue-100 hover:text-blue-800 border border-blue-200/80 px-3 py-1.5 rounded-xl transition-all shadow-2xs hover:shadow-xs active:scale-95"
        >
          <ClipboardCheck size={14} className="text-blue-600" />
          <span>Readiness Quiz</span>
        </button>

        <button
          disabled={!sessionId || starting || isGenerating} onClick={onOpenLeadModal}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-700 bg-slate-50 hover:bg-slate-100 hover:text-slate-900 border border-slate-200/80 px-3 py-1.5 rounded-xl transition-all shadow-2xs hover:shadow-xs active:scale-95"
        >
          <MessageSquarePlus size={14} className="text-slate-600" />
          <span>Connect</span>
        </button>

        <button
          disabled={starting || isGenerating} onClick={onResetSession}
          title="Start fresh conversation"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900 bg-white hover:bg-slate-50 border border-slate-200 px-2.5 py-1.5 rounded-xl transition-all shadow-2xs active:scale-95 group"
        >
          <RefreshCw size={13} className="text-slate-500 group-hover:rotate-180 transition-transform duration-500" />
          <span>New Chat</span>
        </button>
        <button disabled={!sessionId || starting || isGenerating} onClick={onErase}
          className="text-xs px-2 py-2 text-slate-600 hover:text-rose-700 disabled:opacity-40">Erase chat</button>
      </div>
    </header>
  );
}
