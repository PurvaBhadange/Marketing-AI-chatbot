import React from 'react';
import { Briefcase, Building2, Users, Compass, PlayCircle, ArrowRight } from 'lucide-react';

export default function OpeningButtons({ buttons, onSelectAction }) {
  if (!buttons || buttons.length === 0) return null;

  const styleMap = {
    candidate: {
      icon: <Briefcase size={16} className="text-blue-600" />,
      desc: "Training shows, Talent Parade, Project Showcase & Offer Room",
      accent: "hover:border-blue-300 hover:bg-blue-50/40",
    },
    college: {
      icon: <Building2 size={16} className="text-blue-600" />,
      desc: "College Infomercial, TPO Showcase, custom shows & drives",
      accent: "hover:border-blue-300 hover:bg-blue-50/40",
    },
    employer: {
      icon: <Users size={16} className="text-blue-600" />,
      desc: "Company Infomercial, CJN video job shows, video resumes & remote GDs",
      accent: "hover:border-blue-300 hover:bg-blue-50/40",
    },
    exploring: {
      icon: <Compass size={16} className="text-blue-600" />,
      desc: "See how CJN works as a 24x7 video job network",
      accent: "hover:border-blue-300 hover:bg-blue-50/40",
    },
    tour: {
      icon: <PlayCircle size={16} className="text-blue-600" />,
      desc: "Walk through candidates, colleges and employers in 30 seconds",
      accent: "hover:border-blue-300 hover:bg-blue-50/40",
    },
  };

  return (
    <div className="mt-4 pt-3.5 border-t border-slate-100">
      <p className="text-xs font-semibold text-slate-700 mb-2.5">
        Choose your role or start a quick tour:
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
        {buttons.map((btn, idx) => {
          const conf = styleMap[btn.path] || styleMap.candidate;
          const spanFull = buttons.length === 5 && idx === 4 ? 'sm:col-span-2' : '';
          return (
            <button
              key={btn.id || btn.label}
              onClick={() => onSelectAction(btn)}
              className={`flex items-start gap-3 p-3 text-left bg-white border border-slate-200/90 rounded-xl transition-all duration-150 shadow-2xs hover:shadow-xs group cursor-pointer ${conf.accent} ${spanFull}`}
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
                  {!btn.localized && conf.desc}
                </p>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
