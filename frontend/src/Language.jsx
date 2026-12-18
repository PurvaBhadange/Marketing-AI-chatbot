import {topic,localTopics} from './topics.js'
export {topic}
import { Globe, ChevronDown } from 'lucide-react'
import React, { useState } from 'react'
import guide from './guide.json'

export const paths = {candidate:'cand_prepare_jobs', college:'col_placements', employer:'emp_reach_students', exploring:'cjn_what_is', tour:'cjn_tour_30s'}
const labels = {en:'English', hi:'हिंदी', mr:'मराठी'}
const copy = {
  hi: {
    greeting: 'नमस्ते! 👋 CJN (Continuous Job Network) में आपका स्वागत है।\n\nमैं आपका CJN सहायक हूँ। आज मैं आपकी कैसे मदद कर सकता हूँ?\n\nनौकरी, इंटर्नशिप, करियर या कौशल विकास के बारे में पूछें। 😊',
    roles: ['छात्र या नौकरी की तलाश','मैं कॉलेज से हूँ','कंपनी के लिए भर्ती','CJN को जानें','30 सेकंड में समझें'],
    missing: 'मुझे CJN की जानकारी में इसका जवाब नहीं मिला। नीचे कोई विषय चुनें या cjnnow.com पर Contact खोलें।',
    placeholder: 'CJN से सवाल पूछें…', suggestions:'सुझाव', note:'CJN गाइड के जवाब इस टैब में मिलते हैं।',
  },
  mr: {
    greeting: 'नमस्कार! 👋 CJN (Continuous Job Network) मध्ये तुमचे स्वागत आहे.\n\nमी तुमचा CJN सहाय्यक आहे. आज मी तुमची कशी मदत करू शकतो?\n\nनोकरी, इंटर्नशिप, करिअर किंवा कौशल्य विकासाबद्दल विचारा. 😊',
    roles: ['मी विद्यार्थी आहे किंवा नोकरी शोधत आहे','महाविद्यालय प्रतिनिधी','मला भरती करायची आहे','CJN जाणून घ्या','३० सेकंदांत ओळख'],
    missing:'CJN च्या मार्गदर्शिकेत याचे उत्तर सापडले नाही. खालील विषय निवडा किंवा cjnnow.com वर Contact उघडा.',
    placeholder:'CJN ला प्रश्न विचारा…', suggestions:'सूचना', note:'CJN मार्गदर्शिकेतील उत्तरे या टॅबमध्ये मिळतात.',
  }
}
const defaults = ['cjn_what_is','cand_prepare_jobs','cand_internship_search','cand_signup_portal','col_placements','emp_reach_students']
export function useLanguage(){
  const [lang,setLang] = useState(()=>{
    try { const l=sessionStorage.getItem('cjn-lang'); if(Object.hasOwn(labels,l)) return l } catch {}
    return 'en'
  })
  function select(l){
    setLang(l)
    try { sessionStorage.setItem('cjn-lang',l) } catch {}
  }
  const local = copy[lang]
  const questions = ids=>ids.map(k=>guide[k][lang][0])
  function welcome(m){
    if(!local) return m
    return {...m,lang,content:local.greeting,buttons:m.buttons.map((b,i)=>({...b,label:local.roles[Object.keys(paths).indexOf(b.path)]||local.roles[i],localized:true}))}
  }
  function answer(text,forced,last){
    const id=forced || (/^(और बताओ|और बताइए|आणखी|अजून माहिती|more|tell me more)[.!? ]*$/i.test(text)?last?.next?.[0]||'cjn_tour_30s':topic(text))
    const matches=forced?[]:localTopics(text)
    const ids=matches.length>1?matches:[id]
    const cards=ids.map(k=>guide[k]).filter(Boolean)
    const next=[...new Set([...cards.flatMap(c=>c.next||[]),...defaults])].filter(k=>guide[k]&&!ids.includes(k)).slice(0,3)
    return {sender:'assistant',lang,content:cards.map(c=>c[lang][1]).join('\n')||local.missing,next,
      sources:['https://cjnnow.com/'],follow_up_chips:questions(next)}
  }
  return {lang,select,local,answer,welcome,englishQuestion:key=>guide[key]?.english[0],prompts:local?questions(defaults):null}
}

export function LanguagePicker({language, disabled}) {
  return (
    <label className="relative inline-flex shrink-0 items-center text-indigo-700">
      <Globe size={15} aria-hidden="true" className="absolute left-2.5 pointer-events-none" />
      <select
        aria-label="Language / भाषा"
        lang={language.lang}
        disabled={disabled}
        value={language.lang}
        onChange={event => language.select(event.target.value)}
        className="appearance-none cursor-pointer rounded-xl border border-indigo-200 bg-indigo-50 pl-8 pr-7 py-2 text-sm leading-5 font-medium hover:bg-indigo-100 focus-visible:outline-indigo-600 disabled:opacity-50"
      >
        {Object.entries(labels).map(([code,label]) => (
          <option key={code} value={code} lang={code}>{label}</option>
        ))}
      </select>
      <ChevronDown size={14} aria-hidden="true" className="absolute right-2 pointer-events-none" />
    </label>
  )
}
