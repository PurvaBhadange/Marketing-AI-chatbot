// Include once with <script defer src="https://YOUR-CHAT-HOST/cjn-widget.js"></script>.
(() => {
  const script = document.currentScript
  const base = new URL('./',script.src)
  const startOpen = script.dataset.open === 'true' ||
    (script.dataset.open === 'desktop' && matchMedia('(min-width: 960px)').matches)
  function mount(){
    if(document.getElementById('cjn-assistant-widget')) return
    const root = document.createElement('div')
    root.id = 'cjn-assistant-widget'
    const shadow = root.attachShadow({mode:'open'})
    shadow.innerHTML = `
      <style>
      :host{all:initial;position:fixed;z-index:2147483000;bottom:max(16px,env(safe-area-inset-bottom));right:16px;font-family:system-ui,sans-serif}
      [hidden]{display:none!important}
      button{display:flex;align-items:center;gap:9px;color:white;background:#0879c8;border:1px solid #ffffff55;box-shadow:0 6px 24px #075aa842;border-radius:36px;font:bold 15px system-ui;cursor:pointer;padding:14px 19px}
      button:hover{background:#005da5}
      button:focus-visible{outline:3px solid #084c88;outline-offset:3px}
      iframe{display:block;background:white;width:min(378px,calc(100vw - 32px));height:min(606px,calc(100dvh - 42px));border:0;border-radius:20px;box-shadow:0 12px 52px #0f315524,0 3px 12px #18355319,0 0 0 1px #16355e14}
      @media(max-width:480px){:host{right:8px;bottom:max(8px,env(safe-area-inset-bottom))}iframe{width:calc(100vw - 16px);height:min(610px,calc(100dvh - 52px))}}
      </style>
      <button type="button" aria-label="Open CJN assistant" aria-expanded="false" aria-controls="cjn-panel">
      <svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 14a5 5 0 0 1-5 5H9l-6 3V8a5 5 0 0 1 5-5h8a5 5 0 0 1 5 5z"/><path d="M8 9h8m-8 4h5"/></svg>
      Ask CJN</button>
      <iframe hidden title="CJN assistant" id="cjn-panel" referrerpolicy="no-referrer"></iframe>`
    document.body.append(root)
    const button=shadow.querySelector('button')
    const frame=shadow.querySelector('iframe')
    function toggle(open,focus=true){
      button.hidden=open
      root.toggleAttribute("data-open",open)
      frame.hidden=!open
      button.setAttribute('aria-expanded',String(open))
      if(open && !frame.hasAttribute('src')){
        const url=new URL('?widget=1',base)
        url.searchParams.set('parent',location.origin)
        frame.src=url.href
      }
      if(focus) (open?frame:button).focus({preventScroll:true})
    }
    button.onclick=()=>toggle(true)
    window.addEventListener('message',event=>{
      if(event.origin===base.origin && event.source===frame.contentWindow && event.data==='cjn:minimize') toggle(false)
    })
    if(startOpen) toggle(true,false)
  }
  if(document.body) mount()
  else document.addEventListener('DOMContentLoaded',mount,{once:true})
})()
