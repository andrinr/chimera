const fs=require('fs'),assert=require('node:assert/strict'),{engine,context}=require('../arena.cjs'),m=engine()
const games=[]
for(const n of [4,0,5]){
 const a=require('./lines/flint18late.json').alt[n]
 games.push(['Kite · '+({4:'Center seal',0:'Land on C3',5:'Stay put'})[n],a.seed,a.frames,context('medium',2132).key,a.cmds.map(c=>c.cmd),[],a.cmds.map(c=>c.answers)])
}
for(const n of [10,-1]){
 const a=require('./lines/river18-14-24-'+n+'-manual.json')
 games.push(['Sola · '+(n===10?'Spend Second Heart':'Let Sola fall'),a.seed,a.frames,context('mini',4084).key,a.cmds,[],a.responses])
}
for(const n of ['save','fall','stay']){
 const a=require('./lines/ridge18games.json')[n]
 games.push(['Scree · '+({save:'Sacrifice Fangs',fall:'Fall and glide',stay:'Fall and stay'})[n],a.seed,a.frames,context('medium',14349).key,a.commands,[],a.choices])
}
let count=0
for(const g of games){
 for(let i=0;i<g[2].length;i++){m.replay(g,i);count++}
 console.log(g[0],g[2].at(-1).slice(5,7))
}
console.log('Replayed every position in eight new lines',count)
const source=JSON.parse(fs.readFileSync('Guide/dist/playtest-games.js','utf8').split('...')[1].trim().slice(0,-2))
for(const [i,at,side,kind] of [[3,14,0,1],[4,16,1,0],[7,31,0,-1],[5,16,2,-2]]){
 const g=source[i]
 m.replay(g,at);m.liveRules()
 const before=m.frame(),snap=m.snapshot(),cmd=g[4][at],view=m.step(cmd,side)
 assert.deepEqual(before,m.frame());assert.deepEqual(snap,m.snapshot())
 if(kind===1)assert.equal(view.prompts[0].choice,10)
 if(kind===0){assert.equal(view.route,2);assert.equal(view.frame[10],before[10]-1)}
 if(kind===-1){assert.equal(view.frame[1],12);assert.equal(view.frame[10],before[10])}
 if(kind===-2)assert(view.frame[14].some((u,j)=>u[0]===9&&u[3]===2&&!u[5]&&!before[14][j][3]))
 assert.deepEqual(m.step(cmd,side,[],true).frame,view.frame)
}
console.log('Preview rollback, sacrifice, Burrow cost, friendly Mirror and Sola spent verified')
fs.writeFileSync('Guide/dist/rematches.js','DRAFT_GAMES.push(...'+JSON.stringify(games)+');\n')
