import guide from './assistance.json' with {type:'json'}

const words=new RegExp('\\b(?:'+Object.keys(guide.aliases).join('|')+')\\b','gi')
export const rewrite=text=>text.replace(words,w=>guide.aliases[w.toLowerCase()])
const rules=guide.rules.map(r=>({...r,test:new RegExp(r.when,'i')}))
const exclude=new RegExp(guide.exclude,'i')
const labels={hi:['CJN खोलें','अब भी नहीं हुआ','हो गया'],mr:['CJN उघडा','अजून नाही','झाले']}

export function assist(text,lang,history){
  const q=text.toLowerCase().replace(/[’]/g,"'").replace(/é/g,'e').replace(/\s+/g,' ').trim().replace(/[?.!।]+$/,'')
  if(q.length>300||exclude.test(q))return
  const last=history.at(-1)
  const topic=last?.topic||(last?.explored?.includes('interview')?'ai':null)
  const i={en:0,hi:1,mr:2}[lang]
  const rule=rules.find(r=>(!r.after.length||r.after.includes(topic))&&r.answer[i]&&r.test.test(q))
  if(!rule)return
  const [path,label]=guide.links[rule.link]
  const chips=i===0?rule.chips:rule.kind==='troubleshoot'?labels[lang].slice(1):[]
  return {sender:'assistant',lang,content:rule.answer[i],topic:rule.topic,explored:[rule.id],
    follow_up_chips:chips,cta:rule.kind==='clarify'||rule.kind==='resolved'?null:
      {url:'https://cjnnow.com/'+path,label:i===0?label:labels[lang][0]}}
}
