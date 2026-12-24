import {guideReply,retrieve} from '../advisor.js'
import { expandShorthand, understandQuery } from '../nlu.js'
import { discover } from '../discovery'
import { useLanguage, paths, topic } from '../Language'
import React,{useState,useRef,useEffect} from 'react'
import MessageBubble from '../components/MessageBubble'
import ChatInput from '../components/ChatInput'
import AssessmentModal from './components/AssessmentModal'
import CopyReview from './components/CopyReview'
import WidgetHeader from '../components/WidgetHeader'
import kb from './kb.json'
import {index} from './search'
const cards=kb.cards
const lookup=index(Object.entries(cards).flatMap(([id,c])=>c.questions.map(text=>({text,id}))))

const DEFAULT_WELCOME = {
  id: 'welcome-init',
  sender: 'assistant',
  content: "Hello! 👋 Welcome to CJN (Continuous Job Network).\n\nI'm your CJN Assistant. How may I help you today?\n\nFeel free to ask me about jobs, internships, career opportunities, skill development, or anything related to CJN. 😊",
  product: 'CJN',
  confidence: 1.0,
  sources: ['https://cjnnow.com/'],
  buttons: [
    { id: 'btn_cand', label: "I'm a student or job seeker", path: 'candidate' },
    { id: 'btn_col', label: "I'm a college or TPO", path: 'college' },
    { id: 'btn_emp', label: "I'm an employer", path: 'employer' },
    { id: 'btn_exp', label: 'Just exploring CJN', path: 'exploring' },
    { id: 'btn_tour', label: 'Give me a 30-second tour', path: 'tour' }
  ]
};

export default function App(){
 const language=useLanguage()
 const [thread,setThread]=useState([DEFAULT_WELCOME])
 const [quiz,setQuiz]=useState(false)
 const pane=useRef(null)
 useEffect(()=>{const el=pane.current; el.scrollTop=thread.length===1?0:el.lastElementChild.offsetTop-16},[thread])
 function send(query,forced,role){
  query=query.trim()
  if(!query)return
  if(!forced && !role && !language.local){
    const nlu=understandQuery(query,language.lang,thread)
    if(nlu){
      setThread(t=>[...t,{sender:'user',content:query},nlu])
      return
    }
  }
  const tip=discover(query,language.lang,thread,role)
  if(tip){
    setThread(t=>[...t,{sender:'user',content:query},tip])
    return
  }
  if(language.local){
    setThread(t=>[...t,{sender:'user',content:query},language.answer(query,forced,t.at(-1))])
    return
  }
  const hit=lookup(expandShorthand(query).replace(/\b(?:get|find|land) (?:a )?job\b/ig,'prepare for jobs'))
  let id=forced || (/[ऀ-ॿ]/.test(query) && topic(query)) || (/\b(guarantee[sd]?|assured)\b/i.test(query)?'pol_no_guarantee':
   /^cjn[!?. ]*$/i.test(query)?'cjn_what_is':hit.score>=0.29?hit.id:null)
  if(/^(tell me more|more|what else)[?.! ]*$/i.test(query))id=thread.at(-1).next?.[0]||'cjn_tour_30s'
  const c=cards[id]
  const parts=!forced && hit.score<0.99 ? retrieve(query) : []
  if(!c || (parts.length>0 && (hit.score<0.46 || parts.length>1))){
    setThread(t=>[...t,{sender:'user',content:query},guideReply(query,t)])
    return
  }
  const next=(c?.followups||['cjn_what_is','col_placements','emp_reach_students']).filter(k=>cards[k]).slice(0,3)
  setThread(t=>[...t,{sender:'user',content:query},{sender:'assistant',next,
   content:c.answer.trim(),
   sources:['https://cjnnow.com/'],follow_up_chips:next.map(k=>cards[k].questions[0])}])
 }
 return <div className="chat-shell">
 <WidgetHeader language={language} preview>
 <CopyReview key={thread.length===1?'new':'chat'}/><button onClick={()=>setQuiz(true)}>Readiness quiz</button><button className="text-indigo-700" onClick={()=>setThread([DEFAULT_WELCOME])}>{({hi:'नई चैट',mr:'नवीन चॅट'})[language.lang]||'New chat'}</button>
 </WidgetHeader>
 <main ref={pane} className="relative flex-1 overflow-auto p-4 sm:p-6">{thread.map((m,i)=><MessageBubble key={i} message={i===0?language.welcome(m):m} onSelectAction={b=>send(b.label,paths[b.path],b.path)} onSendMessage={q=>send(q,m.next?.[m.follow_up_chips?.indexOf(q)])}/>)}</main>
 <ChatInput language={language} onSendMessage={q=>send(q)}/>
 {quiz&&<AssessmentModal isOpen onClose={()=>setQuiz(false)}/>}
 </div>
}
