// CASE_ENGINE enables test-only board setup. All choices and damage use the game engine.
const assert=require('node:assert/strict')
if(!process.env.CASE_ENGINE)throw Error('Set CASE_ENGINE to a wasm.sh fixture build')
process.env.STUDY_ENGINE=process.env.CASE_ENGINE
const {engine,context}=require('./arena.cjs')
const m=engine(),api=m.api,mask=(...ids)=>ids.reduce((x,n)=>x|1<<n,0)
const unit=i=>m.frame()[14][i]
function setup(version=2,slug='medium'){m.start(122,context(slug,0).key);m.liveRules(version)}
const add=(t,s,p,h,parts=[],ready=1)=>api.position(t,s,p,h,mask(...parts),ready)
function pick(id,dest,kind,target,aux){
 const opts=m.actions(id).filter(o=>o.kind===kind&&o.dest===dest&&(target==null||o.target===target)&&(aux==null||o.aux===aux))
 assert.equal(opts.length,1,JSON.stringify([id,dest,kind,target,aux,opts]))
 return [id,opts[0].index]
}
let tested=0
function run(cmd,answers=[]){
 const image=m.snapshot(),preview=m.step(cmd,2,answers)
 assert.deepEqual(image,m.snapshot())
 assert.deepEqual(m.step(cmd,2,answers,true),preview)
 tested++
 return preview
}
function test(name,fn){fn();console.log('PASS',name)}
test('A used pair of Wings cannot be refreshed by changing owners',()=>{
 for(const version of [1,2]){
  setup(version);add(14,0,29,2,[1]);add(8,1,23,4)
  api.turn(0,2,11);run(pick(0,28,0));assert.equal(unit(0)[11],1)
  api.drop(0,5);assert.equal(api.scrap(28),mask(1))
  run(pick(1,28,2));assert.equal(unit(1)[11],version===2?1:0)
  api.resetRound();assert.equal(unit(1)[11],0)
 }
})
test('Shield Fan cannot guard twice through salvage',()=>{
 for(const version of [1,2]){
  setup(version);add(6,0,29,7);add(16,1,30,4);add(8,1,23,1,[12]);add(15,1,22,4)
  api.turn(0,2,11);run(pick(0,29,13,1),[2]);assert.equal(unit(2)[3],0)
  run(pick(3,23,2));api.turn(0,2,11)
  // Use a second attacker for the next hit in this round.
  add(9,0,36,2)
  const view=run(pick(4,36,13,1))
  assert.equal(view.prompts.some(p=>p.kind===2),version===1)
 }
})
test('Burr’s lock follows a salvaged part through dusk',()=>{
 setup();add(14,0,29,1,[7]);add(16,1,28,3);api.lockPart(0,7);api.drop(0,1)
 api.turn(1,2,11);run(pick(1,29,2));assert.equal(unit(1)[10],mask(7));api.dusk();assert.equal(unit(1)[10],0)
})
test('Kite cannot take a free step after a winning Nexus strike',()=>{
 setup();add(14,0,49,2);api.turn(0,2,1);const v=run(pick(0,49,1));assert.equal(v.frame[13],1);assert.equal(v.prompts.length,0)
})
test('Cairn cannot move the same ally twice with a swap',()=>{
 setup();add(8,0,29,4,[4]);add(6,0,28,4);api.turn(0,2,11)
 const view=run(pick(0,22,12,1));assert(!view.prompts.some(p=>p.kind===6));assert.equal(unit(1)[2],22)
})
test('Echo Bell can secure a seal before checking strike damage',()=>{
 // Find a legal formation with one ally between the attack tile and a seal.
 const c=context('medium',0)
 const line=c.cells.find(k=>c.dist(k,55)===1&&c.cells.some(p=>c.dist(k,p)===1&&c.dist(p,36)===1&&p!==55))
 const ally=c.cells.find(p=>c.dist(p,line)===1&&c.dist(p,36)===1&&p!==55)
 setup();add(13,0,line===49?48:49,5,[24]);add(6,0,ally,7);api.turn(0,2,11)
 const cmd=pick(0,line,1)
 assert.equal(m.step(cmd,2,[-1]).frame[6],10)
 const v=run(cmd);assert.equal(v.frame[6],9);assert.equal(unit(1)[2],36);assert.equal(unit(1)[5],1)
})
test('Iri can ready herself once, on a seal, without taking consecutive turns',()=>{
 setup();add(12,0,28,4);add(6,1,30,6);api.turn(0,2,11)
 assert(!m.actions(0).some(o=>o.kind===6&&o.dest===28))
 run(pick(0,29,6,0));assert.equal(m.frame()[9],1);assert.equal(m.state().side,1)
 run(pick(1,30,0));assert(!m.actions(0).some(o=>o.kind===6))
})
test('Sola waits for a free entry and returns only once, spent',()=>{
 setup(2,'mini');add(9,0,28,2);for(const k of context('mini',0).entries[0])add(k===9?8:6,0,k,4)
 api.drop(0,3);api.dusk();assert.equal(unit(0)[3],0);api.drop(1,5);api.dusk()
 assert.equal(unit(0)[3],2);assert.equal(unit(0)[5],0);api.drop(0,2);api.dusk();assert.equal(unit(0)[3],0)
})
test('Ordinary sacrifice stops at −1. Second Heart also saves below −1',()=>{
 for(const [gear,damage,left] of [[13,2,1],[13,3,1],[13,4,0],[10,4,2]]){
  setup();add(9,0,29,2,[gear]);api.drop(0,damage)
  assert.equal(unit(0)[3],left);assert.equal(api.scrap(29),left?0:mask(gear))
 }
})
test('A full creature leaves its spring. A shifted ally does not collect a spark',()=>{
 setup();add(13,0,17,5);api.turn(0,2,11);run(pick(0,17,0));assert.equal(m.frame()[15][5],0)
 setup();add(8,0,15,6);add(6,0,16,5);api.turn(0,2,11);run(pick(0,22,0),[1]);assert.equal(unit(1)[2],15);assert.equal(m.frame()[9],2)
})
test('Yarrow cannot spend a pickup before ending her turn',()=>{
 setup();add(13,0,16,3);api.turn(0,0,11);assert(!m.actions(0).some(o=>o.kind===7));run(pick(0,15,0));assert.equal(m.frame()[9],1)
})
test('No seal caps Siege Horn too, and dusk can bring both Nexuses to zero',()=>{
 setup();add(6,0,49,7,[17]);api.turn(0,2,11);run(pick(0,49,1));assert.equal(m.frame()[6],10)
 setup();add(6,0,22,5);add(8,1,36,3);api.turn(1,2,1);api.turn(0,2,1);api.dusk()
 assert.deepEqual(m.frame().slice(5,7),[0,0]);assert.equal(m.frame()[13],2)
})
test('Mini and Medium pay for Dash and Act. A saved pickup expires after one refresh',()=>{
 for(const [slug,base] of [['mini',1],['medium',2]]){
  setup(4,slug);api.income();assert.deepEqual(m.frame().slice(9,11),[base,base])
  const tile=m.frame()[15][1]
  add(13,0,tile,3);api.turn(0,0,11)
  assert(!m.actions(0).some(o=>o.kind===7));run(pick(0,tile,0))
  assert.equal(api.carry(0),1);api.income()
  assert.equal(m.frame()[9],base+1);assert.equal(api.carry(0),0)
  api.income();assert.equal(m.frame()[9],base)
  setup(4,slug);add(13,0,29,3);add(8,0,28,3);api.turn(0,1,11)
  run(pick(0,29,7,1));assert.equal(m.frame()[9],0);assert.equal(unit(1)[3],5)
  setup(4,slug);add(13,0,9,5);api.turn(0,1,11)
  let dash=m.actions(0).find(o=>!o.kind&&m.step([0,o.index],2).route===1&&o.dest!==m.frame()[15][1])
  assert(dash);api.turn(0,0,11);assert(!m.actions(0).some(o=>o.dest===dash.dest))
  api.turn(0,1,11);run(pick(0,dash.dest,0));assert.equal(m.frame()[9],0)
 }
})
test('Guard splits the preview and a dropped part stays on the correct hex',()=>{
 setup(4);add(6,0,29,7);add(16,1,30,4);add(8,1,23,1,[12])
 api.turn(0,2,11)
 const cmd=pick(0,29,13,1),unblocked=m.step(cmd,2,[-1]);
 assert.equal(impacts.get(unblocked.frame).damage[1],3)
 const v=run(cmd,[2]),report=impacts.get(v.frame)
 assert.equal(report.defenderGuard,2);assert.equal(report.damage[2],3);assert.equal(report.damage[1],0)
 assert.equal(floorParts.get(v.frame)[23],mask(12))
})
test('A save spends a part while preserving raw damage and leaving no salvage',()=>{
 setup(4);add(6,0,29,7);add(11,1,30,3,[9]);api.turn(0,2,11)
 const v=run(pick(0,29,13,1),[9])
 assert.equal(impacts.get(v.frame).damage[1],3);assert.equal(unit(1)[3],1)
 assert.equal(floorParts.get(v.frame)[30],0);assert.equal(unit(1)[4],0)
})
console.log(tested,'preview / commit pairs identical')
