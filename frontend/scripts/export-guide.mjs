import { readFileSync, writeFileSync } from 'node:fs'
const records=JSON.parse(readFileSync(new URL('../../knowledge/cjn/qa_records.json',import.meta.url)))
const guide=records.map(({question,answer,audience})=>{
  // Price snapshots in the source go stale. Never put them into chat answers.
  if(answer.includes('Rs.')) answer='AI Interview is paid per session. Confirm the current fee in the candidate portal before paying.'
  return {question,answer,audience}
})
writeFileSync(new URL('../src/answers.json',import.meta.url),JSON.stringify(guide,null,2)+'\n')
