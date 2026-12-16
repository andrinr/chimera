const fs=require('fs'),zlib=require('zlib'),assert=require('assert/strict')
const {engine,context,options,labels}=require('../arena.cjs')
const stats={},examples=require('../../Checks/trial-examples.json')
const m=engine(),games=JSON.parse(fs.readFileSync('Guide/dist/playtest-games.js','utf8').split('...')[1].trim().slice(0,-2))
const inspect=({index,at})=>[games[index][2][at],games[index][2][at+1]]
const [before,after]=inspect(examples.mirror)
const actor=after[2],target=after[3],side=after[14][actor][1]
assert.equal(after[1],15);assert.equal(after[14][target][1],side)
assert.equal(after[10-side],before[10-side]-1)
console.log('Mirror canceled a friendly swap and charged the other side',examples.mirror.board,REPLAY[2][after[14][actor][0]],REPLAY[2][after[14][target][0]])
const [a,b]=inspect(examples.sola)
assert(b[14].some((u,i)=>u[0]===9&&u[3]===2&&u[5]&&!a[14][i][3]))
assert.equal(b[1],22)
console.log('Sola marked ready at dusk on return',examples.sola.board)
const burrow=games[4][2].findIndex((f,i)=>f[1]===0&&f[2]>=0&&f[14][f[2]][0]===3&&f[4]===49&&f[14][f[2]][2]===17)
assert(burrow>0)
const bur=games[4][2][burrow],prev=games[4][2][burrow-1]
console.log('Burrow H4 to C5',burrow,'South sparks',prev[10],bur[10],'pickup flags',prev[15][5],bur[15][5],'event',bur[1])
const agents=['River','Ridge','Flint']
for(const slug of ['mini','medium']){
 const rows=JSON.parse(zlib.gunzipSync(fs.readFileSync('Checks/'+slug+'-trial.json.gz')))
 const v=KIT.editions.find(v=>v.name.toLowerCase()===slug)
 const N=new Set(rows.map(x=>x.n)).size
 assert.equal(rows.length,N*12)
 assert(rows.every(r=>r.result!==null&&r.end))
 for(const [pool,key] of [[v.creatures,'units'],[v.upgrades,'parts']])for(const j of pool)assert(rows.some(r=>r[key]&(1<<j)))
 for(const j of v.upgrades.filter(j=>KIT.side.includes(j)))assert(rows.some(r=>r.gearUsed&(1<<j)))
 const count=(rs,k)=>rs.filter(x=>x[k]).length
 const pct=(n,d)=>+(n*100/d).toFixed(1)
 function block(rs){
  const n=rs.length
  const value=(r,who)=>.5+(.5*r.result*(r.seats[0]===who?1:-1))
  const score=(name,other)=>{const a=rs.filter(r=>r.seats.includes(name)&&(!other||r.seats.includes(other)));return pct(a.reduce((sum,r)=>sum+value(r,name),0),a.length)}
  const order=rs.map(r=>r.round).sort((a,b)=>a-b)
  const g={n,median:(order[n/2]+order[n/2-1])/2,turns:rs.reduce((sum,r)=>sum+r.turns,0),draws:n-count(rs,'result'),direct:rs.filter(r=>r.end===1).length,sealWin:rs.filter(r=>r.end===2&&r.result).length,north:pct(rs.reduce((sum,r)=>sum+(1+r.result)/2,0),n)}
  for(const k of ['early','late','preFinal','reserve','sideUsed','sideFit','saved','salvage','spark','spring','water','mountain','duel','returned','revivedReady','swapCancelAlly','graft','yarrowSeen','yarrow','iriSeen','iri','comeback'])g[k]=count(rs,k)
  for(const k of agents)g[k]=score(k)
  for(const [x,y] of [['River','Ridge'],['Ridge','Flint'],['Flint','River']])g[x+y]=score(x,y)
  return g
 }
 stats[slug]={N,all:block(rows),fixed:block(rows.filter(r=>r.mode==='fixed')),auto:block(rows.filter(r=>r.mode==='auto'))}
 console.log(slug,'coverage',v.creatures.length,'creatures and',v.upgrades.length,'upgrades, all side types triggered')
 console.log(stats[slug].all)
}
fs.writeFileSync('Checks/trial-summary.json',JSON.stringify({...stats,burrow:burrow-1},null,2))
