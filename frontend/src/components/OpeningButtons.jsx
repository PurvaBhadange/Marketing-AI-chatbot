import React from 'react';
import { Briefcase, Award, GraduationCap, Compass, ArrowRight } from 'lucide-react';

export default function OpeningButtons({ buttons, onSelectAction }) {
  if (!buttons || buttons.length === 0) return null;

  const styleMap = {
    job: {
      icon: <Briefcase size={16} className="text-blue-600" />,
      tag: "CJN Placements",
      desc: "AI Resume Lab, video job shows & QR apply",
      accent: "hover:border-blue-300 hover:bg-blue-50/40 group-hover:text-blue-700",
      badge: "bg-blue-100/80 text-blue-800"
    },
    recognition: {
      icon: <Award size={16} className="text-amber-600" />,
      tag: "Smart Cookie",
      desc: "Earn teacher points, medals & soft rewards",
      accent: "hover:border-amber-300 hover:bg-amber-50/40 group-hover:text-amber-700",
      badge: "bg-amber-100/80 text-amber-800"
    },
    teacher: {
      icon: <GraduationCap size={16} className="text-emerald-600" />,
      tag: "Institutions",
      desc: "Faculty rewards & college placement roster",
      accent: "hover:border-emerald-300 hover:bg-emerald-50/40 group-hover:text-emerald-700",
      badge: "bg-emerald-100/80 text-emerald-800"
    },
    exploring: {
      icon: <Compass size={16} className="text-indigo-600" />,
      tag: "Overview",
      desc: "Take a fast 30-sec tour of both platforms",
      accent: "hover:border-indigo-300 hover:bg-indigo-50/40 group-hover:text-indigo-700",
      badge: "bg-indigo-100/80 text-indigo-800"
    }
  };

  return (
    <div className="mt-4 pt-3.5 border-t border-slate-100">
      <p className="text-xs font-semibold text-slate-600 mb-2.5 flex items-center gap-1.5">
        <span className="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
        <span>Choose how you would like to begin:</span>
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
        {buttons.map((btn) => {
          const conf = styleMap[btn.path] || styleMap.job;
          return (
            <button
              key={btn.id}
              onClick={() => onSelectAction(btn)}
              className={`flex items-start gap-3 p-3 text-left bg-white border border-slate-200/90 rounded-xl transition-all duration-200 shadow-2xs hover:shadow-xs hover:-translate-y-0.5 group cursor-pointer ${conf.accent}`}
            >
              <span className="p-2 bg-slate-50 border border-slate-200/70 rounded-xl shrink-0 group-hover:bg-white transition-colors shadow-2xs">
                {conf.icon}
              </span>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between gap-1 mb-0.5">
                  <span className="text-xs font-semibold text-slate-800 group-hover:text-slate-900 truncate">
                    {btn.label}
                  </span>
                  <ArrowRight size={13} className="text-slate-400 group-hover:text-slate-700 group-hover:translate-x-0.5 transition-all shrink-0" />
                </div>
                <p className="text-[11px] text-slate-500 line-clamp-1 leading-snug">
                  {conf.desc}
                </p>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
