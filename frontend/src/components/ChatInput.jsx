import React, { useState } from 'react';
import { Send, Sparkles } from 'lucide-react';

const SUGGESTIONS = [
  "How do teachers assign points in Smart Cookie?",
  "What is the CJN Resume Lab?",
  "Can college students register for video job shows?",
  "What kinds of reward points are there in Smart Cookie?"
];

export default function ChatInput({ onSendMessage, disabled }) {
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
          Suggestions
        </span>
        {SUGGESTIONS.map((s, idx) => (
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
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask anything about Smart Cookie rewards or CJN career opportunities..."
          disabled={disabled}
          className="flex-1 bg-slate-50/90 hover:bg-slate-50 focus:bg-white border border-slate-300/80 rounded-2xl px-4 py-2.5 sm:py-3 text-xs sm:text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-600 disabled:opacity-50 transition-all shadow-inner"
        />
        <button
          type="submit"
          disabled={disabled || !input.trim()}
          className="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white p-2.5 sm:px-4 sm:py-3 rounded-2xl text-xs sm:text-sm font-medium flex items-center justify-center transition-all shadow-xs hover:shadow-md disabled:opacity-30 disabled:cursor-not-allowed disabled:shadow-none active:scale-95 cursor-pointer shrink-0"
        >
          <Send size={15} className={input.trim() ? "translate-x-0.5" : ""} />
        </button>
      </form>
      <div className="flex justify-between items-center px-1 pt-1.5 text-[10px] text-slate-400">
        <span>Confidential & safe • Verified partner facts</span>
        <span className="hidden sm:inline">Press Enter ↵ to send</span>
      </div>
    </div>
  );
}
