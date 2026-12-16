// Each lesson starts with a normal board. Draft only available pieces and select
// real menu options. No scripted damage, free placements or test hooks.
const {engine,context,labels}=require('./arena.cjs'),assert=require('node:assert/strict'),fs=require('fs')
const lessons={}
function line(slug,key,title,script){
 const m=engine(),ctx=context(slug,key==='repeat'?499:0),seed=760003
 m.liveRules()
 const frames=[m.start(seed,ctx.key)],commands=[],answers=[],points={}
 const f=()=>frames.at(-1)
 function draft(n,s,a,b,p=9,q=48){
   const args=[n,s,a,b,p,q];assert(m.api.planRound(...args));commands.push(args);answers.push([]);frames.push(m.frame())
   for(const [t,j,k] of [[n,a,p],[s,b,q]]){
     const u=f()[14].find(v=>v[0]===t)
     assert(u[4]&(1<<j),REPLAY[2][t]+' cannot fit '+REPLAY[3][j]);assert.equal(u[2],k)
   }
 }
 function step(cmd=null,opts=[]){
   const view=m.step(cmd,2,opts)
   const picked=view.prompts.map(p=>p.choice)
   assert.deepEqual(m.step(cmd,2,picked,true),view)
   answers.push(picked);commands.push(cmd);frames.push(view.frame);return view
 }
 function id(t){return f()[14].findIndex(a=>a[0]===t)}
 function pick(t,x,kind=0,target){
   const i=id(t),u=f()[14][i]
   assert(u&&u[5]&&u[1]===m.state().side,'wrong side or spent '+REPLAY[2][t])
   const opts=m.actions(i),o=opts.find(o=>o.dest===x&&o.kind===kind&&(!target||o.target===id(target)))
   assert(o,JSON.stringify([slug,key,REPLAY[2][t],x,kind,target,opts.filter(o=>o.kind===kind).map(o=>[o.dest,o.target])]))
   return [i,o.index]
 }
 function point(name){points[name]={at:frames.length-1,seat:m.state().side?'south':'north'}}
 const move=(...args)=>step(pick(...args)),end=()=>{assert.equal(m.state().phase,3);step()}
 script({draft,move,end,point,step,pick,id,m,f})
 const last=frames.length-1
 while(!f()[13]&&frames.length<300){
   if(m.state().phase===0){frames.push(m.auto());commands.push(null);answers.push([])}
   else step()
 }
 assert(f()[13])
 const record=[slug+' · '+title,seed,frames,ctx.key,commands,null,answers,4]
 for(let k=0;k<=last;k++)m.replay(record,k)
 m.replay(record,frames.length-1)
 console.log(slug,key,points,last+' scripted events, '+frames.length+' frames reproduced')
 lessons[slug+'-'+key]={record,points,last}
}
for(const slug of ['mini','medium']){
 line(slug,'relay','Tessel and Swift Limbs',({draft,move,end,point,pick,m,id,f,step})=>{
  draft(3,14,2,1);move(14,36);move(3,16);end()
  draft(6,9,7,10,9,49)
  point('try')
  const cmd=pick(6,22)
  assert.equal(m.step(cmd,2).route,0)
  const snap=m.snapshot()
  m.step(pick(3,17),2,[],true);m.step(pick(9,42),2,[],true)
  // C5 is no longer beside Orun at B3. The two-hex route disappears.
  assert(!m.actions(id(6)).some(o=>o.dest===22))
  m.restore(snap)
  step(cmd);assert.equal(f()[7],1)
 })
 line(slug,'bell','Keel and Echo Bell',({draft,move,end,point,pick,m,id,f,step})=>{
  draft(11,14,24,1,9,49);move(14,30);move(11,28);end()
  draft(3,6,2,7,10,49);move(11,35);move(14,23);move(3,30);move(6,43);end()
  draft(13,9,9,10,9,49)
  move(14,22);move(3,42)
  point('defend')
  const snap=m.snapshot()
  m.step(pick(6,36),2,[],true)
  const blocked=m.step(pick(11,48,1),2)
  assert.equal(f()[6]-blocked.frame[6],1)
  m.restore(snap)
  move(6,43,13,3)
  point('try')
  const hit=pick(11,48,1),before=f()[6]
  assert.equal(before-m.step(hit,2,[-1]).frame[6],1)
  step(hit);assert.equal(before-f()[6],4);assert.equal(f()[14][id(3)][2],36)
 })
}
line('medium','repeat','Iri and Burr',({draft,move,end,point,pick,m,id,f,step})=>{
 draft(7,6,7,13);move(6,41);move(7,28);assert.equal(m.api.carry(0),1);end()
 draft(12,13,2,9,9,49);assert.equal(f()[9],3)
 move(7,35,10,6);move(13,42,13,7)
 point('try')
 move(12,28,6,7);assert.equal(f()[9],1)
 assert.equal(m.state().side,1)
 const snap=m.snapshot()
 m.step(pick(6,41,13,7),2,[],true)
 assert(m.actions(id(7)).some(o=>o.kind===10&&o.target===id(13)))
 m.restore(snap)
 move(6,41,13,7);point('lock')
 const branch=m.snapshot()
 m.step(pick(7,35),2,[],true)
 const healed=m.step(null,2).frame[14][id(13)][3]
 m.restore(branch)
 move(7,35,10,13)
 assert.equal(f()[14][id(13)][10],1<<9);assert.equal(f()[14][id(6)][10],1<<13)
 end();assert.equal(healed-f()[14][id(13)][3],1)
})
fs.writeFileSync('Guide/dist/pair-games.js','const PAIR_GAMES='+JSON.stringify(lessons)+';')
fs.writeFileSync('Checks/pair-games.json',JSON.stringify(Object.fromEntries(Object.entries(lessons).map(([k,v])=>[k,v.points])),null,2))
