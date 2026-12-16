import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
for(let f of ['dist/replay-data','dist/engine','match'])vm.runInThisContext(fs.readFileSync('Guide/'+f+'.js','utf8'))
const m=new ChimeraMatch();
for(let game of REPLAY[0]){
 const log=game[2],n=log.length;
 m.replay(game,n-1);console.log('Exact replay',game[0],n)
 for(let at=0;at<n-1;at++){
  m.replay(game,at);
  if(m.state().phase!==2)continue;
  const before=m.snapshot(),u=log[at][14],s=m.state().side,id=u.findIndex(v=>v[1]===s&&v[2]>=0&&v[3]>0&&v[5]);
  const moves=m.actions(id);assert(moves.length);assert.deepEqual(before,m.snapshot())
  m.api.activate(id,moves.at(-1).index);
  const alt=m.frame();assert.equal(alt[2],id);
  m.restore(before);assert.deepEqual(m.auto(),log[at+1])
 }
}
vm.runInThisContext(fs.readFileSync('Guide/dist/kit.js','utf8'))
m.liveRules()
let runs=0,manualTurns=0,total=0
for(let mode of [null,...KIT.editions])for(let seat=0;seat<2;seat++)for(let k=1;k<=256;k++){
 let f=m.start(310+k*17,mode?.key??196560+(k*751+seat*491)%161712)
 runs++
 for(let i=0;i<500&&f[0]<40&&!f[13];i++){
  const st=m.state();let changed;
  if(st.phase===0){
   const snapshot=m.snapshot()
   let [first,firstGear]=m.draft(seat);
   let roster=Array.from({length:16},(_,j)=>j+1).filter(j=>!(st.used&(1<<j))&&j!==first);
   let t=roster.length?roster[k%roster.length]:0
   let [,taken]=m.draft(seat,t)
   let gear=Array.from({length:24},(_,j)=>j+1).filter(j=>!(st.taken&(1<<j))&&j!==taken&&(!KIT.side.includes(j)||KIT.stations[t])&&!(REPLAY[6][j-1]&~REPLAY[5][t-1]))
   let j=gear[k%gear.length]||0
   let [,,,stock,host,v,p]=m.draft(seat,t,j)
   assert.deepEqual(snapshot,m.snapshot())
   changed=m.api.roundStart(seat,t,j,p??-1,host??-1,j,0)
   if(host!=null){
    let body=m.frame()[14][host]
    assert.equal(v,body[0]);assert.equal(p,body[2])
    if(f[0]<(mode?.drafts??6)&&j)assert(body[4]&(1<<j))
   }
  }else if(st.phase===2&&st.side===seat){
   let units=f[14],ready=units.map((a,j)=>a[1]===seat&&a[5]&&a[2]>=0&&a[3]?j:-1).filter(j=>j>=0)
   const unit=ready[k%ready.length],options=m.actions(unit)
   const preference=options.filter(o=>o.kind===1||o.kind===13||o.kind>1&&k%2===1)
   const pool=preference.length?preference:options
   changed=m.api.activate(unit,pool[(k+i)%pool.length].index)
   manualTurns++
  }else changed=!!m.auto()
  if(changed)f=m.frame()
  let occupied=new Set(),gear=0
  for(let [t,s,p,h,mask] of f[14]){
   if(mode){assert(mode.creatures.includes(t));if(h>0&&p>=0)assert(mode.cells.includes(p));assert.equal(mask&~mode.upgrades.reduce((s,b)=>s|(1<<b),0),0)}if(h>0&&p>=0){assert(!occupied.has(p));occupied.add(p);assert(p!==3&&p!==55)}
   let flanks=KIT.side.filter(q=>mask&(1<<q)).length;assert(flanks<=1&&(!flanks||KIT.stations[t]));assert(mask.toString(2).split('1').length-1-flanks<=KIT.stats[t][2]);assert.equal(mask&gear,0);gear|=mask
  }
  for(let s=0;s<2;s++)assert(f[14].filter(a=>a[1]===s&&a[8]).length<=1);
  assert(f[9]>=0&&f[10]>=0&&f[9]+f[10]+2-(f[15][5]&1)-((f[15][5]>>1)&1)<=6);total++
 }
}
console.log(runs,'games across both seats under the four-force rules,',manualTurns,'manual activations,',total,'steps checked')
