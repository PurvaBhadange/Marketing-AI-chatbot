import React,{useEffect,useState,useRef} from 'react'
import {Minus,MoreHorizontal} from 'lucide-react'
import {LanguagePicker} from '../Language'

export default function WidgetHeader({language,busy,children,preview=false}){
  const [open,setOpen]=useState(false)
  const header=useRef(null)
  const parentOrigin=new URLSearchParams(location.search).get('parent')
  const embedded=window.parent!==window && /^https?:\/\/[^/]+$/.test(parentOrigin)
  function minimize(){
    if(embedded) window.parent.postMessage('cjn:minimize',parentOrigin)
    else location.assign('/')
  }
  useEffect(()=>{
    function outside(event){
      if(!header.current?.contains(event.target)) setOpen(false)
    }
    function keyboard(event){
      if(event.key!=='Escape'||document.querySelector('dialog[open],.fixed.inset-0')) return
      if(open) setOpen(false)
      else minimize()
    }
    document.addEventListener('pointerdown',outside)
    document.addEventListener('keydown',keyboard)
    return ()=>{
      document.removeEventListener('pointerdown',outside)
      document.removeEventListener('keydown',keyboard)
    }
  },[open])
  return <header className="widget-head" ref={header}>
    <img src="/cjn-logo.png" width="56" alt=""/>
    <div className="identity"><h1>CJN assistant</h1>
      <span>{busy?'Thinking…':preview?'Demo · Private to tab':'Career guide'}</span>
    </div>
    <LanguagePicker language={language} disabled={busy}/>
    <button className="icon" type="button" aria-label="Chat tools" aria-expanded={open} aria-controls="tools" onClick={()=>setOpen(!open)}><MoreHorizontal size={19}/></button>
    <button className="icon" type="button" aria-label="Minimize chat" onClick={minimize}><Minus size={19}/></button>
    <div id="tools" className={open?'tools visible':'tools'} onClick={event=>{
      if(event.target.closest('button')) setOpen(false)
    }}>{children}</div>
  </header>
}
