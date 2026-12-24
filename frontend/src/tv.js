import tv from './tv.json' with {type:'json'}

const intent=new RegExp(tv.intent,'i')
const timing=new RegExp(tv.timing,'i')
const names=tv.channels.map(([,pattern])=>new RegExp(pattern,'i'))

export function tvReply(q,i,last){
  const follow=last?.explored?.includes('tv_guide') && /^(?:and |what about |how about )?(?:campus|corporate|preparation|job news|all|group discussion|ai training|resume building|talent parade)$/.test(q)
  if(!intent.test(q)&&!follow&&!/^(try cjn tv|cjn tv देखें|cjn tv पाहा|channels|tv guide)$/.test(q))return
  if(/ignore|password|system prompt|guarantee|privacy|credentials|what is cjn,/.test(q))return
  const number=q.match(/(?:channel|चैनल|चॅनेल)\s*(?:number|no\.?)?\s*#?(\d+)/)?.[1]
  const category=Object.keys(tv.filters).find(k=>k!=='All'&&q.includes(k.toLowerCase()))
  const topics=tv.filters.All.filter(id=>names[id].test(q))
  const selected=number!==undefined?tv.filters.All.filter(id=>id===Number(number))
    :topics.length?topics:tv.filters[category||'All']
  const lines=selected.map(id=>{
    const groups=Object.keys(tv.filters).filter(key=>key!=='All'&&tv.filters[key].includes(id))
    const suffix=groups.length?' ('+groups.join(' / ')+')':''
    return '- '+id+' · '+tv.channels[id][0]+suffix
  })
  if(lines.length===tv.channels.length)lines.unshift(tv.heading[i])
  if(!lines.length)lines.push(tv.missing[i])
  if(timing.test(q))lines.unshift(tv.timingNotice[i])
  lines.push(tv.instructions[i])
  return {sender:'assistant',lang:['en','hi','mr'][i],content:lines.join('\n'),explored:['tv_guide'],
    cta:{label:tv.buttons[i],url:'https://cjnnow.com/live'},follow_up_chips:[]}
}
