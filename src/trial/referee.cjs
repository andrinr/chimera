// Current browser engine. Only the activation policy changes hands.
const {context,engine,options,victory,prng}=require('../arena.cjs')
const assert=require('node:assert/strict'),fs=require('fs'),zlib=require('zlib')
const policies={River:require('./river17.cjs'),Ridge:require('./ridge17.cjs'),Flint:require('./flint17.cjs')}
const pairs=[['River','Ridge'],['River','Flint'],['Ridge','Flint']]
const m=engine(),live=u=>u[2]>=0&&u[3]>0
function makeDraft(v,ctx,seed){
 const rng=prng(seed),pool=v.creatures.slice(),stock=v.upgrades.slice()
 const pick=a=>a[Math.floor(rng()*a.length)],take=(a,item)=>a.splice(a.indexOf(item),1)[0]
 return Array.from({length:ctx.drafts},(_,r)=>{
  const draft=[],lead=r%2
  for(const s of [lead,1-lead])draft[s]=take(pool,pick(pool))
  for(const s of [1-lead,lead]){
   const t=draft[s],fits=stock.filter(j=>!(REPLAY[6][j-1]&~REPLAY[5][t-1])&&(!KIT.side.includes(j)||KIT.stations[t]))
   draft[2+s]=take(stock,pick(fits.length?fits:stock))
   draft[4+s]=pick(ctx.entries[s])
  }
  return draft
 })
}
function match(slug,n,seed,seats,mode,save=false,react=null){
 m.liveRules(react ? (react.current ? 2 : 1) : 0)
 const ctx=context(slug,n),v=KIT.editions.find(s=>s.name.toLowerCase()===slug)
 const draft=makeDraft(v,ctx,seed+871)
 let f=m.start(seed,ctx.key),frames=[f],cmds=[],lastLead=0
 const row={slug,n,seed,seats,mode,turns:0,direct:0,seals:0,early:0,late:0,spent:0,sideFit:0,sideUsed:0,graft:0,salvage:0,spark:0,spring:0,water:0,mountain:0,duel:0,acts:0,returned:0,reserve:0,saved:0,pass:0,forced:0,iri:0,yarrow:0,iriSeen:0,yarrowSeen:0,revivedReady:0,swapCancelAlly:0,units:0,parts:0,gearUsed:0,landings:0,preFinal:0,comeback:0}
 let deficit=[0,0]
 const check=(ok,why)=>{if(!ok)throw Error(JSON.stringify([slug,n,seed,seats,mode,f.slice(0,14),why]))}
 while(!f[13]&&(f[0]<64||m.state().phase!==0)){
  const st=m.state(),{phase,side}=st,prev=f,old=f[14];let cmd=null
  if(phase===0&&mode==='fixed'&&f[0]<ctx.drafts){
   cmd=draft[f[0]]
   assert(m.api.planRound(...cmd));f=m.frame()
  }else if(phase===2){
   const opts=options(m,prev,side),i=policies[seats[side]](prev,side,opts,ctx),o=opts[i]
   check(!!o,'invalid policy choice')
   cmd=[o.id,o.index];if(react)f=react(m,prev,cmd,seats,ctx,row);else {m.api.activate(...cmd);f=m.frame()}
   if(save)assert.deepEqual(o.after,f)
   row.turns++
   const u=f[14][o.id],who=old[o.id]
   row.forced+=+(opts.length===1)
   row.pass+=+(o.kind===0&&o.dest===who[2])
   row.duel+=+(o.kind===13)
   row.salvage+=+(o.kind===2)
   row.acts+=+(o.kind>=2&&o.kind<=12)
   row.iri+=+(o.kind===6)
   row.yarrow+=+(o.kind===7)
   row.swapCancelAlly+=+(o.kind===12&&f[1]===15&&old[o.target][1]===side)
   if(o.kind===1&&!react)check(f[6-side]===prev[6-side]-(f[7+side]?u[7]+2*Number(!!(u[4]&~u[10]&(1<<17))):1),'strike')
   if(u[2]!==who[2]&&live(u)){
    row.water+=+(ctx.terrain(u[2])==='Water');row.mountain+=+(ctx.terrain(u[2])==='Mountain');row.landings++
   }
   for(let k=0;k<4;k++)if((prev[15][5]^f[15][5])&(1<<k))row[k<2?'spark':'spring']++
   for(let j=0;j<old.length;j++)if(live(old[j])&&live(f[14][j])&&(old[j][4]&~f[14][j][4]))row.saved++
   check(who[1]===side&&who[5]&&live(who),'acting unit')
   check(!u[5]||(o.kind===6&&o.target===o.id),'spent unit')
  }else if(phase===3&&react)f=react(m,prev,null,seats,ctx,row);else f=m.auto()
  const units=f[14],after=m.state()
  if(save){cmds.push(cmd);frames.push(f)}
  if(phase===0){
   check(f[9]===2&&f[10]===2&&units.filter(live).every(u=>u[5]&&!u[11]&&!u[12]),'refresh')
   if(f[0]<=ctx.drafts){
    check(units.length===old.length+2,'draft size')
    check(after.side===f[0]%2,'nonleader starts')
   }
  }
  if(phase===3){
   check(f[5]===prev[5]-f[8]&&f[6]===prev[6]-f[7],'dusk')
   for(let j=0;j<old.length;j++)if(!live(old[j])&&live(units[j])){check(units[j][0]===9&&units[j][3]===2,'Sola');row.returned++;row.revivedReady+=units[j][5]}
  }
  const occupied=new Set(),counts=[0,0]
  let usedParts=0
  function inventory(mask){check(!(mask&usedParts),'duplicate upgrade');usedParts|=mask}
  for(const mask of [...after.stock,...after.loot])if(mask)inventory(mask)
  for(const [j,u] of units.entries())if(live(u)){
   const [t,s,p,h,gear]=u
   check(!occupied.has(p)&&ctx.cells.includes(p)&&p!==3&&p!==55,'position');occupied.add(p)
   check(h<=v.stats[t][1],'vitality')
   if(ctx.seals.includes(p))counts[s]++
   row.units|=1<<t;row.parts|=gear
   row.iriSeen|=+(t===12);row.yarrowSeen|=+(t===13)
   let tools=0,top=0
   if(gear){
    inventory(gear)
    for(const k of v.upgrades)if(gear&(1<<k)){
     if(KIT.side.includes(k))tools++;else top++
     check((u[8]&(1<<k))||!(REPLAY[6][k-1]&~REPLAY[5][t-1]),'force fit')
     if(KIT.side.includes(k)&&u[11])row.gearUsed|=1<<k
    }
    check(top<=KIT.stats[t][2]&&tools<=Number(!!KIT.stations[t]),'mount slots')
   }
   if(tools)row.sideFit=1
   if(u[11])row.sideUsed=1
   if(phase===2&&u[11]&&!old[j]?.[11])row.spent++
  }
  for(const s of [0,1]){
    check(counts[s]===f[7+s]&&f[9+s]>=0,'seals or spark')
    check(f[11+s]<=1&&f[11+s]>=prev[11+s],'reserve')
    if(after.grafts[s])row.graft=1
  }
  check(f[9]+f[10]+2-(f[15][5]&1)-((f[15][5]>>1)&1)<=6,'spark bank')
  if(after.phase===2)check(units.some(u=>live(u)&&u[1]===after.side&&u[5]),'legal next seat')
  if(phase===3||phase===2){
   const damage=prev[5]+prev[6]-f[5]-f[6]
   row[phase===3?'seals':'direct']+=damage
  }
  if(phase===3||f[13]){
   const gap=f[5]-f[6],sign=Math.sign(gap)
   if(sign&&lastLead&&sign!==lastLead)row[f[0]>=ctx.drafts?'late':'early']++
   if(sign)lastLead=sign
   deficit[0]=Math.max(deficit[0],-gap);deficit[1]=Math.max(deficit[1],gap)
  }
 }
 row.result=victory(f);row.end=f[13];row.hp=f.slice(5,7);row.round=f[0];row.reserve=f[11]+f[12]
 row.preFinal=+(!!row.end&&f[0]<ctx.drafts)
 row.comeback=row.result?deficit[row.result===1?0:1]:0
 if(save)return [slug+' '+n+' · '+seats.join(' vs '),seed,frames,ctx.key,cmds]
 return row
}
if(require.main===module){
 const slug=process.argv[2],N=+(process.argv[3]||256),rand=prng(slug==='mini'?7127877:182189),seen=new Set(),rows=[]
 while(seen.size<N){
  const n=Math.floor(rand()*Boards.spec(slug).total)
  if(seen.has(n))continue
  const i=seen.size,seed=(120000+i)*16+(i%4)*5
  seen.add(n)
  for(const mode of ['fixed','auto'])for(const pair of pairs)for(const seats of [pair,[...pair].reverse()])rows.push(match(slug,n,seed,seats,mode))
  if(seen.size%16===0)console.log(slug,seen.size)
 }
 fs.writeFileSync('Checks/'+slug+'-trial.json.gz',zlib.gzipSync(JSON.stringify(rows)))
}
module.exports={match,pairs}
