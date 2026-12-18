import React from 'react';
import { Briefcase, Building2, Users, Compass, PlayCircle, ArrowRight } from 'lucide-react';

export default function OpeningButtons({ buttons, onSelectAction }) {
  if (!buttons || buttons.length === 0) return null;

  const icons={candidate:Briefcase,college:Building2,employer:Users,exploring:Compass,tour:PlayCircle}
  return <div className="roles">{buttons.map(btn=>{
    const Icon=icons[btn.path]||Compass
    return <button key={btn.id||btn.path} onClick={()=>onSelectAction(btn)}>
      <Icon size={16} className="text-sky-600"/>{btn.label}<ArrowRight size={14}/>
    </button>
  })}</div>
}
