import { suggestions } from '../discovery'
import React, { useState } from 'react';
import { Send } from 'lucide-react';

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
    <div className="composer">
      <div className="flex gap-1.5 overflow-x-auto pb-2 no-scrollbar">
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
          lang={language.lang} placeholder={language.local?.placeholder||"Ask CJN a question…"}
          disabled={disabled}
        />
        <button type="submit" aria-label={({hi:'भेजें',mr:'पाठवा'})[language.lang]||'Send question'} disabled={disabled || !input.trim()}>
          <Send size={16}/>
        </button>
      </form>
      <div className="text-[10px] text-slate-500 text-center pt-1">
        {({hi:'CJN की जानकारी पर आधारित एआई सहायक।',mr:'CJN च्या माहितीवर आधारित एआय सहाय्यक.'})[language.lang] || 'AI assistant for CJN. Answers are based on CJN information.'}
      </div>
    </div>
  );
}
