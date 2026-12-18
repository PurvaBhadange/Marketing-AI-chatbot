const words = s => s.toLowerCase().replace(/\bcgn\b/g,'cjn').match(/[a-z0-9]+/g)?.filter(w=>!('get what is how a the are on an can me my i you do does about of with it to for in and will please tell'.split(' ').includes(w))) || []
function terms(s){
 const list=words(s)
 return new Set([...list,...list.slice(1).map((w,i)=>list[i]+' '+w)])
}
export function index(rows){
 const counts=new Map()
 const data=rows.map(row=>{
   const tokens=terms(row.text)
   for(const w of tokens) counts.set(w,(counts.get(w)||0)+1)
   return {row,tokens}
 })
 const weight=w=>w==='cjn'?0.14:Math.log(1+rows.length/(1+(counts.get(w)||0)))
 const norm=set=>Math.sqrt([...set].reduce((s,w)=>s+weight(w)**2,0))
 for(const d of data)d.norm=norm(d.tokens)
 return query=>{
  const q=terms(query),length=norm(q)
  let best={score:0}
  for (const d of data){
   if(d.row.text.trim().toLowerCase()===query.trim().toLowerCase())return {...d.row,score:1}
   let dot=0
   for(const w of q)if(d.tokens.has(w))dot+=weight(w)**2
   const score=dot/(length*d.norm)
   if(score>best.score)best={...d.row,score}
  }
  return best
 }
}
export function review(line,find){
 const hit=find(line)
 const evidence=hit.score>=0.24?hit:null
 const risk=/\b(guarantee[sd]?|assured|fastest|best|instantly|proven)\b|100%|\bcjn is a (job portal|course provider)|@/i.test(line)
 const numbers=line.match(/\d+(?:\.\d+)?/g)||[]
 const unsupported=numbers.some(n=>!(evidence?.text.match(/\d+(?:\.\d+)?/g)||[]).includes(n))
 const status=risk||unsupported?'risk':!evidence?'missing':line===hit.text?'exact':'review'
 const reason={risk:risk?'Check promises, product descriptions and personal details.':'The closest source does not support every number.',missing:'No close wording in the confirmed material.',exact:'Matches the source wording.',review:'Related wording only. Check meaning before publishing.'}[status]
 return {claim:line,evidence,status,reason}
}
