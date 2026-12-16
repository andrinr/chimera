const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs')
const {engine}=require('./arena.cjs'),m=engine(),root='Guide/dist/'
for(const key of ['keywords','agent-games','draft-games','playtest-games','rematches'])vm.runInThisContext(fs.readFileSync(root+key+'.js','utf8'))
for(const v of KIT.editions){
 for(const [isUnit,items] of [[true,v.creatures],[false,v.upgrades]]){
  for(const item of items){
   const code=Keywords.card(item,isUnit)
   assert(code.includes('class="when"')&&code.includes('<svg')&&!code.includes('undefined'))
  }
 }
 for(const effect of ['Shift','Attack','Heal'])assert.equal(Keywords.lesson(effect,v.name==='Medium').split('effectRow').length,4)
 console.log(v.name,v.creatures.length,'creature and',v.upgrades.length,'upgrade keyword cards')
}
const games=[...AGENT_GAMES,...DRAFT_GAMES]
let steps=0,prompts=0,candidates=0,example
for(const [gi,g] of games.entries()){
 if(gi<8)continue
 for(let at=0;at<g[2].length-1;at++){
  m.replay(g,at);m.liveRules(2) // Preserve the action indices in archived games.
  const {phase,side}=m.state()
  if(phase!==2&&phase!==3)continue
  const cmd=g[4][at]
  for(const seat of [0,1]){
   const turn=side===seat?cmd:null,prev=m.frame(),snap=m.snapshot()
   const view=m.step(turn,seat);steps++
   assert.deepEqual(prev,m.frame());assert.deepEqual(snap,m.snapshot())
   const defaults=[]
   for(const p of view.prompts){
    assert.equal(p.owner,seat);prompts++
    if(side!==seat&&phase===2&&!example)example={gi,at,seat,kind:p.kind}
    for(const answer of p.options){
     const answers=[...defaults,answer],out=m.step(turn,seat,answers)
     assert.equal(out.prompts[defaults.length].choice,answer)
     assert.deepEqual(snap,m.snapshot())
     assert.deepEqual(out.frame,m.step(turn,seat,answers,true).frame)
     m.restore(snap);candidates++
    }
    defaults.push(p.choice)
   }
  }
 }
}
assert(example)
console.log({steps,prompts,candidates,example})
