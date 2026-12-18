import guide from './guide.json' with {type:'json'}
const broad = ['rec_candidate','cand_prepare_jobs','cjn_what_is']
const patterns = Object.keys(guide).filter(k=>!broad.includes(k)).concat(broad)
  .map(k=>[k,new RegExp(guide[k].pattern,'iu')])
const exact = new Map()
for (const [id,c] of Object.entries(guide)) {
  for (const q of [...c.english,c.hi[0],c.mr[0]]) exact.set(q.toLowerCase(),id)
}

export function topic(query) {
  const q = query.trim().toLowerCase()
  if (exact.has(q)) return exact.get(q)
  if (/गारंटी|हमी|guarantee|पक्की|नक्की|गॅरंटी/.test(q)) return 'pol_no_guarantee'
  if (/कीमत|शुल्क कितना|किती पैसे|फी किती|price|vacancies|आज की|आजच्या/.test(q)) return null
  if (/^(cjn|सीजेएन) (क्या है|म्हणजे काय|काय आहे)[?. ]*$/.test(q)) return 'cjn_what_is'
  return patterns.find(([,regex])=>regex.test(q))?.[0]
}

export function localTopics(text){
  const parts=text.split(/[?।,;!]+|\s+(?:और|आणि|तसेच|and)\s+/i)
  return [...new Set(parts.map(topic).filter(id=>guide[id]))]
}
