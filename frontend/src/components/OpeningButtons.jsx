import React from 'react';
import { Briefcase, Award, GraduationCap, Compass } from 'lucide-react';

export default function OpeningButtons({ buttons, onSelectAction }) {
  if (!buttons || buttons.length === 0) return null;

  const iconMap = {
    job: <Briefcase size={14} className="text-blue-600" />,
    recognition: <Award size={14} className="text-amber-600" />,
    teacher: <GraduationCap size={14} className="text-emerald-600" />,
    exploring: <Compass size={14} className="text-slate-600" />
  };

  return (
    <div className="mt-4 pt-3 border-t border-slate-100">
      <p className="text-xs font-semibold text-slate-500 mb-2">How can I help you today?</p>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
        {buttons.map((btn) => (
          <button
            key={btn.id}
            onClick={() => onSelectAction(btn)}
            className="flex items-center gap-2 px-3 py-2 text-left bg-slate-50 hover:bg-slate-100 border border-slate-200 hover:border-slate-300 rounded-xl text-xs font-medium text-slate-800 transition-colors shadow-2xs group"
          >
            <span className="p-1.5 bg-white rounded-lg border border-slate-200 group-hover:border-slate-300 transition-colors">
              {iconMap[btn.path] || <Briefcase size={14} />}
            </span>
            <span className="truncate">{btn.label}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
