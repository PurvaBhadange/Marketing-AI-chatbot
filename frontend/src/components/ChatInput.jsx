import React, { useState } from 'react';
import { Send } from 'lucide-react';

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
    <div className="bg-white border-t border-slate-200 p-4">
      {/* Quick Prompts */}
      <div className="flex flex-wrap gap-1.5 mb-3">
        {SUGGESTIONS.map((s, idx) => (
          <button
            key={idx}
            onClick={() => handleSuggestionClick(s)}
            disabled={disabled}
            className="text-xs text-slate-600 hover:text-slate-900 bg-slate-100 hover:bg-slate-200/80 px-2.5 py-1 rounded-full transition-colors border border-slate-200/60 disabled:opacity-50 text-left"
          >
            {s}
          </button>
        ))}
      </div>

      {/* Input box */}
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask anything about Smart Cookie rewards or CJN career opportunities..."
          disabled={disabled}
          className="flex-1 bg-slate-50 border border-slate-300 rounded-xl px-4 py-2.5 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-900 disabled:opacity-50 transition-all"
        />
        <button
          type="submit"
          disabled={disabled || !input.trim()}
          className="bg-slate-900 hover:bg-slate-800 text-white px-4 py-2.5 rounded-xl text-sm font-medium flex items-center justify-center transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  );
}