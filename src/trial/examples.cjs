// Save human-readable checkpoints, including two manual lines and a replayable fork.
const fs=require('fs'),zlib=require('zlib'),assert=require('assert/strict')
const {match}=require('./referee.cjs')
const {engine,options,context,victory,labels}=require('../arena.cjs')
const river=require('../agents/river.cjs'),ridge=require('../agents/ridge.cjs'),flint=require('./flint17.cjs')
const m=engine()
const games=require('./flint17examples.json'),northGame=require('./river17-game.json'),choices=require('./ridge17actions.json')
const at=13
for(const g of games)assert.deepEqual(g[2].slice(0,at+1),games[0][2].slice(0,at+1))
// Enumerate the complete decision tree one ply deep. Resume identical policies.
const opening=m.replay(games[0],at),ctx=context('mini',2132),snap=m.snapshot()
const forks=options(m,opening,1).map(o=>{
 m.restore(snap);m.api.activate(o.id,o.index);let f=m.frame()
 while(!f[13]&&f[0]<64){
  const {phase,side}=m.state()
  if(phase===2){
   const opts=options(m,f,side),move=opts[[ridge,flint][side](f,side,opts,ctx)]
   m.api.activate(move.id,move.index);f=m.frame()
  }else f=m.auto()
 }
 return {actor:ctx.names[opening[14][o.id][0]],dest:labels[o.dest],kind:o.kind,index:o.index,target:o.target,round:f[0],hp:f.slice(5,7),result:victory(f)}
})
fs.writeFileSync('Checks/mini-2132-branches.json',JSON.stringify(forks,null,2))
console.log(forks.length,'options',forks.filter(r=>r.result===-1).length,'South wins',forks.filter(r=>!r.result).length,'draw or open')
games.push(northGame)
const med=context('medium',14349),seed=131799
let f=m.start(seed,med.key),steps=[f],notes=[],cmds=[],k=0
while(!f[13]&&f[0]<64){
 const {side,phase}=m.state();let cmd=null
 if(phase===2){
  const opts=options(m,f,side),i=side?choices[k][0]:river(f,side,opts,med)
  if(side){notes[steps.length]=choices[k][1];k++}
  const o=opts[i];cmd=[o.id,o.index];m.api.activate(...cmd);f=m.frame()
 }else f=m.auto()
 steps.push(f);cmds.push(cmd)
}
assert.equal(k,choices.length)
games.push(['Ridge · Medium 14349',seed,steps,med.key,cmds,notes])
const meta={}
for(const slug of ['mini','medium']){
 const rows=JSON.parse(zlib.gunzipSync(fs.readFileSync('Checks/'+slug+'-trial.json.gz')))
 function save(name,r,find){
  assert(r)
  const g=match(slug,r.n,r.seed,r.seats,r.mode,true)
  assert.deepEqual(g[2].at(-1).slice(5,7),r.hp)
  const pos=g[2].findIndex((f,j,a)=>j&&find(f,a[j-1]))
  assert(pos>0)
  meta[name]={slug,board:r.n,seats:r.seats,index:games.length,at:pos-1,round:g[2][pos][0],note:g[2][pos].slice(0,14)}
  games.push(g)
 }
 if(slug==='medium'){
  save('mirror',rows.find(r=>r.swapCancelAlly),(a,b)=>a[1]===15&&b[14][a[2]][1]===b[14][a[3]][1])
  save('rush',rows.find(r=>r.preFinal&&r.end===1&&r.mode==='auto'&&r.seats[r.result===1?0:1]==='Flint'),a=>a[13]===1)
 }else{
  save('sola',rows.find(r=>r.revivedReady),(a,b)=>a[1]===22&&a[14].some((u,i)=>u[0]===9&&!b[14][i][3]&&u[3]&&u[5]))
  save('swing',rows.find(r=>r.comeback>=3&&r.late&&r.mode==='auto'&&r.seats.includes('River')),(a,b)=>a[0]>=3&&(a[5]-a[6])*(b[5]-b[6])<=0&&a[5]!==a[6]&&a[5]-a[6]!==b[5]-b[6])
 }
}
const branches=require('./ridge17report.json')
assert.deepEqual(branches.full.frames,games[4][2])
for(const [id,label] of [['early','Strike first'],['open','Battle Keel']]){
 const b=branches[id]
 assert.deepEqual(b.frames.slice(0,41),steps.slice(0,41))
 games.push(['Medium 14349 · '+label,b.seed,b.frames,med.key,b.cmds])
}
let checkpoints=0
for(const g of games){
 for(let j=0;j<g[2].length;j++){m.replay(g,j);checkpoints++}
 console.log(g[0],g[2].length,g[2].at(-1).slice(5,7))
}
console.log(checkpoints,'takeover checkpoints verified')
const count=file=>JSON.parse(fs.readFileSync('Guide/dist/'+file+'-games.js','utf8').split('=').slice(1).join('=').trim().replace(/;$/,'')).length
meta.offset=count('agent')+count('draft')
fs.writeFileSync('Checks/trial-examples.json',JSON.stringify(meta,null,2))
fs.writeFileSync('Guide/dist/playtest-games.js','DRAFT_GAMES.push(...'+JSON.stringify(games)+');\n')
