// Rerun identical seats, seeds, openings and activation policies.
// Keep both reaction and move policies fixed. Compare the archived run to the current rules.
const fs=require('fs'),z=require('zlib'),assert=require('node:assert/strict')
const {match}=require('./referee.cjs')
const policies={River:require('./river18.cjs'),Flint:require('./flint18.cjs'),Ridge:require('./ridge18.cjs')}
const slug=process.argv[2]
const old=JSON.parse(z.gunzipSync(fs.readFileSync('Checks/'+slug+'-rematch.json.gz')))
let verified=0,alternatives=0
function react(m,prev,cmd,seats,ctx,row){
 const answers=[]
 let view=m.step(cmd,2)
 while(answers.length<view.prompts.length){
  const p=view.prompts[answers.length],name=seats[p.owner]
  const variants=p.options.map(choice=>({...(choice===p.choice?view:m.step(cmd,2,[...answers,choice])),choice}))
  const choice=policies[name](prev,p.owner,p,variants,ctx)
  assert(p.options.includes(choice),JSON.stringify([name,p,choice]))
  const next=variants.find(v=>v.choice===choice)
  ;(row.reactions??=[]).push([p.kind,p.owner,p.choice,choice])
  alternatives+=variants.length
  answers.push(choice);view=next
 }
 const result=m.step(cmd,2,answers,true)
 assert.deepEqual(result.frame,view.frame)
 verified++;return result.frame
}
react.current=true
const rows=[]
for(const r of old){
 const q=match(slug,r.n,r.seed,r.seats,r.mode,false,react)
 assert(q.end&&!q.revivedReady&&!q.swapCancelAlly)
 rows.push(q)
 if(rows.length%512===0)console.log(slug,rows.length)
}
const sum=f=>rows.reduce((t,r,i)=>t+Number(f(r,old[i])),0)
const stats={games:rows.length,verified,alternatives,changedResult:sum((r,o)=>r.result!==o.result),reversed:sum((r,o)=>r.result*o.result<0),changedReaction:sum(r=>!!r.reactions?.some(a=>a[2]!==a[3])),late:sum(r=>r.late>0),beforeLate:sum((r,o)=>o.late>0),earlyEnd:sum(r=>r.preFinal),reserves:sum(r=>!!r.reserve),north:sum(r=>(r.result+1)/2)/rows.length,details:{}}
for(const [k,name] of ['','Save','Guard','Mirror','Twin','Kite','Cairn','Bell'].entries())if(k){
 const entries=rows.flatMap(r=>r.reactions||[]).filter(a=>a[0]===k)
 stats.details[name]=[entries.length,entries.filter(a=>a[2]!==a[3]).length]
}

stats.scoredNorth=stats.north
stats.unfinished=sum(r=>!r.end)
stats.turns=sum(r=>r.turns)
stats.changedScore=sum((r,o)=>r.hp.join()!==o.hp.join())
stats.draws=sum(r=>!r.result)
stats.byReason={direct:sum(r=>r.end===1),seals:sum(r=>r.end===2),empty:sum(r=>r.end===3)}
console.log(stats)
fs.writeFileSync('Checks/'+slug+'-audit20.json',JSON.stringify(stats,null,2))
