import React from 'react';
import { Bot, RefreshCw, ShieldCheck, ClipboardCheck, MessageSquarePlus } from 'lucide-react';

export default function ChatHeader({ sessionId, onResetSession, onOpenAssessment, onOpenLeadModal }) {
  return (
    <header className="bg-white border-b border-slate-200 px-6 py-3.5 flex items-center justify-between sticky top-0 z-10">
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-xl bg-slate-900 flex items-center justify-center text-white font-semibold">
          <Bot size={20} />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-sm font-semibold text-slate-900">Career & Recognition Assistant</h1>
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
              Grounded RAG
            </span>
          </div>
          <p className="text-[11px] text-slate-500">
            Continuous Job Network (CJN) &bull; Smart Cookie Rewards
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <button
          onClick={onOpenAssessment}
          className="hidden md:flex items-center gap-1.5 text-xs font-medium text-blue-700 bg-blue-50 hover:bg-blue-100 border border-blue-200 px-3 py-1.5 rounded-lg transition-colors"
        >
          <ClipboardCheck size={14} />
          <span>Readiness Quiz</span>
        </button>

        <button
          onClick={onOpenLeadModal}
          className="hidden sm:flex items-center gap-1.5 text-xs font-medium text-slate-700 bg-slate-50 hover:bg-slate-100 border border-slate-200 px-3 py-1.5 rounded-lg transition-colors"
        >
          <MessageSquarePlus size={14} />
          <span>Connect</span>
        </button>

        <button
          onClick={onResetSession}
          title="Start fresh conversation"
          className="flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900 bg-white hover:bg-slate-50 border border-slate-200 px-2.5 py-1.5 rounded-lg transition-colors"
        >
          <RefreshCw size={13} />
          <span className="hidden sm:inline">New Chat</span>
        </button>
      </div>
    </header>
  );
}
