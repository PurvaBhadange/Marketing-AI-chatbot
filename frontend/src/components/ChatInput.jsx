import { suggestions } from '../discovery'
import React, { useState } from 'react';
import { Send, Sparkles } from 'lucide-react';

const SUGGESTIONS = [
  "What is CJN?",
  "How can CJN help me prepare for jobs?",
  "How will CJN help our college placements?",
  "How can an employer reach students on CJN?"
];

export default function ChatInput({ onSendMessage, language, disabled }) {
  const [input, setInput] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || disabled) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const handleSuggestionClick = (prompt) => {
    if (disabled) return;
    onSendMessage(prompt);
  };

  return (
    <div className="bg-white/90 backdrop-blur-md border-t border-slate-200/80 p-3.5 sm:p-4 transition-all">
      {/* Quick Prompts Carousel */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-2 mb-2 no-scrollbar">
        <span className="inline-flex items-center gap-1 text-[10px] font-semibold uppercase tracking-wider text-slate-400 pl-1 shrink-0">
          <Sparkles size={11} className="text-amber-500" />
          {language.local?.suggestions||'Suggestions'}
        </span>
        {[...suggestions(language.lang), ...(language.prompts||SUGGESTIONS)].map((s, idx) => (
          <button
            key={idx}
            onClick={() => handleSuggestionClick(s)}
            disabled={disabled}
            className="text-[11px] text-slate-600 hover:text-slate-900 bg-slate-100/80 hover:bg-slate-200/90 px-3 py-1 rounded-full transition-all border border-slate-200/70 disabled:opacity-50 text-left shrink-0 cursor-pointer shadow-2xs hover:shadow-xs active:scale-95"
          >
            {s}
          </button>
        ))}
      </div>

      {/* Input box */}
      <form onSubmit={handleSubmit} className="relative flex items-center gap-2">
        <input
          type="text" maxLength={1000} aria-label={language.local?.placeholder||'Ask CJN'}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          lang={language.lang} placeholder={language.local?.placeholder||"Ask anything about Continuous Job Network (CJN)..."}
          disabled={disabled}
          className="min-w-0 flex-1 bg-slate-50/90 hover:bg-slate-50 focus:bg-white border border-slate-300/80 rounded-2xl px-4 py-2.5 sm:py-3 text-xs sm:text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-600 disabled:opacity-50 transition-all shadow-inner"
        />
        <button
          type="submit" aria-label={({hi:'भेजें',mr:'पाठवा'})[language.lang]||'Send question'}
          disabled={disabled || !input.trim()}
          className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white p-2.5 sm:px-4 sm:py-3 rounded-2xl text-xs sm:text-sm font-medium flex items-center justify-center transition-all shadow-xs hover:shadow-md disabled:opacity-30 disabled:cursor-not-allowed disabled:shadow-none active:scale-95 cursor-pointer shrink-0"
        >
          <Send size={15} className={input.trim() ? "translate-x-0.5" : ""} />
        </button>
      </form>
      <div className="flex justify-between items-center px-1 pt-1.5 text-[10px] text-slate-400">
        <span>{language.local?.note||'AI assistant for CJN. Answers are based on CJN information.'}</span>
        <span className="hidden sm:inline">{!language.local && 'Press Enter ↵ to send'}</span>
      </div>
    </div>
  );
}
