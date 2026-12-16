const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const {engine}=require('./arena.cjs')
for(const file of ['agent-games','draft-games'])vm.runInThisContext(fs.readFileSync('Guide/dist/'+file+'.js','utf8'))
const m=engine(),all=[...AGENT_GAMES,...DRAFT_GAMES]
let positions=0
for(const game of all){
 for(let step=0;step<game[2].length;step++){m.replay(game,step);positions++}
}
console.log(all.length,'paired replays,',positions,'takeover positions regenerated exactly')
const depth=require('../Checks/depth.json')
for(const slug of ['mini','medium']){
 const samples=Object.values(depth[slug]).flat()
 assert(samples.every(x=>x.actions>=x.plans&&x.plans>=1&&!x.unfinished))
 const total=samples.reduce((n,r)=>n+8*r.actions,0)
 console.log(slug,samples.length,'sampled positions,',total,'completed continuations')
}
