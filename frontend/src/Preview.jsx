import React,{useEffect} from 'react'
import {ArrowUpRight,Radio,GraduationCap,Building2,Play,UserRound} from 'lucide-react'

const base='https://cjnnow.com/'
const audiences=[
  [UserRound,'Candidates','Build a video résumé, discover roles and practice interviews.','Join as a candidate','candidate-register'],
  [Building2,'Employers','Turn open positions into video shows and meet candidates.','Hire on CJN','for-employers'],
  [GraduationCap,'Colleges','Showcase your campus and follow each placement journey.','Explore partnerships','for-colleges']
]
export default function Preview(){
  useEffect(()=>{
    const script=document.createElement('script')
    script.src='/cjn-widget.js'
    script.dataset.open='desktop'
    document.body.append(script)
    return ()=>script.remove()
  },[])
  return <div className="preview">
    <nav><a href={base}><img width="105" src="/cjn-logo.png" alt="CJN home"/></a>
      <div>{[['Watch Live','live'],['For Employers','for-employers'],['For Colleges','for-colleges'],['About','about'],['Contact','contact']].map(([label,path])=><a key={path} href={base+path}>{label}</a>)}</div>
      <a className="login" href={base+'candidate-login'}>Log in <ArrowUpRight size={16}/></a>
    </nav>
    <main>
      <div className="live"><Radio size={17}/> India's Video Job Network · Live 24×7</div>
      <h1>Hiring, reinvented in <span>video.</span></h1>
      <p>Watch live job shows, scan to apply and show employers what you can do with a video résumé.</p>
      <div className="actions"><a href={base+'live'}><Play size={16} fill="currentColor"/>Watch the live channel</a><a href={base+'candidate-register'}>Join as a candidate <ArrowUpRight size={17}/></a></div>
      <section>{audiences.map(([Icon,title,desc,label,path])=><a key={path} href={base+path}><Icon size={26}/><h2>{title}</h2><p>{desc}</p><strong>{label} <ArrowUpRight size={15}/></strong></a>)}</section>
      <footer>CJN assistant preview · Links open the official CJN website</footer>
    </main>
  </div>
}
