import React from 'react';
import { Bot, RefreshCw, ShieldCheck } from 'lucide-react';

export default function ChatHeader({ sessionId, onResetSession }) {
  return (
    <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between sticky top-0 z-10">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-slate-900 flex items-center justify-center text-white font-semibold">
          <Bot size={22} />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-base font-semibold text-slate-900">Marketing AI Assistant</h1>
            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
              Local RAG Active
            </span>
          </div>
          <p className="text-xs text-slate-500">
            Smart Cookie (Rewards & Recognition) &bull; CJN (Continuous Job Network)
          </p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="hidden sm:flex items-center gap-1.5 text-xs text-slate-500 bg-slate-100 px-2.5 py-1 rounded-md border border-slate-200">
          <ShieldCheck size={14} className="text-slate-600" />
          <span>Local Ollama (No Cloud)</span>
        </div>
        <button
          onClick={onResetSession}
          title="Start fresh conversation"
          className="flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900 bg-white hover:bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg transition-colors"
        >
          <RefreshCw size={14} />
          <span>New Chat</span>
        </button>
      </div>
    </header>
  );
}