import WidgetHeader from './WidgetHeader';
import CopyReview from './CopyReview';
import React from 'react';
import { RefreshCw, ClipboardCheck, MessageSquarePlus } from 'lucide-react';


export default function ChatHeader({
  sessionId, starting, onErase, language,
  isGenerating = false,
  onResetSession,
  onOpenAssessment,
  onOpenLeadModal
}) {
  return (
    <WidgetHeader language={language} busy={isGenerating}>
        <CopyReview />
        <button disabled={!sessionId || starting || isGenerating}
          onClick={onOpenAssessment}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-700 bg-blue-50/80 hover:bg-blue-100 hover:text-blue-800 border border-blue-200/80 px-2 py-1.5 rounded-xl transition-all shadow-2xs hover:shadow-xs active:scale-95"
        >
          <ClipboardCheck size={14} className="text-blue-600" />
          <span>Readiness Quiz</span>
        </button>

        <button
          disabled={!sessionId || starting || isGenerating} onClick={onOpenLeadModal}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-700 bg-slate-50 hover:bg-slate-100 hover:text-slate-900 border border-slate-200/80 px-2 py-1.5 rounded-xl transition-all shadow-2xs hover:shadow-xs active:scale-95"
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
    </WidgetHeader>
  );
}
