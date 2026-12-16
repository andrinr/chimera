// Validate recordings and occupied cells on the tactical board.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const dir='Guide/dist/',el={}
class Control{
 constructor(){this.clientWidth=180;this.clientHeight=164;this.value='1';this.children=[];this.classList={toggle(){}}}
 addEventListener(){}
 replaceChildren(){this.children=[]}
 add(b){this.children.push(b)}
 append(b){this.add(b)}
}
for(let [,id] of fs.readFileSync(dir+'replay.html','utf8').matchAll(/ id="(.*?)"/g))el[id]=new Control()
const box=vm.createContext({devicePixelRatio:1,atob,window:{},document:{getElementById:id=>el[id],createElement:()=>new Control()},Option:class{},ResizeObserver:class{observe(){}},cancelAnimationFrame(){},clearTimeout(){}})
const run=s=>vm.runInContext(s,box)
for(let f of ['layouts','boards','bands','terrain','replay-data','agent-games','draft-games','playtest-games','rematches','abilities','kit','engine','match','pair-games','replay'])run(fs.readFileSync(dir+f+'.js','utf8'))
assert(run('pos>=0&&pos<frames.length'))
// Phone, landscape, desktop and zoomed views, with both player orientations.
for(const game of [0,5,6]){
 run('load('+game+')');
 for(const [w,h,wide] of [[320,204,false],[390,407,false],[472,281,true],[753,953,true],[640,708,false]]){
   const field=run('table.map((_,k)=>k).filter(inField)');
   const layout=dir=>run('boardLayout(table.map((_,k)=>k).filter(inField),'+[w,h,dir,wide].join()+')');
   const a=layout(1),b=layout(-1);
   assert.equal(new Set(field.map(k=>a.centres[k].join())).size,field.length);
   for(const k of field){
     const [x,y]=a.centres[k];
     assert(Math.abs(x+b.centres[k][0]-w)<1e-6&&Math.abs(y+b.centres[k][1]-h)<1e-6);
     assert(x>=a.dx/2&&x<=w-a.dx/2&&y>=.695*a.dy&&y<=h-.695*a.dy);
   }
 }
}
const lessons=run('Object.values(PAIR_GAMES).map(e=>games.indexOf(e.record))')
assert.equal(lessons.length,5)
for(let j=0;j<run('games.length');j++){
 run('load('+j+')')
 const n=run('frames.length')
 for(let i=0;i<n;i++){
   run('seek('+i+')')
   assert.equal(run('frames[pos][14].filter(alive).every(u=>inField(u[2]) && Number.isFinite(u[7]))'),true)
   assert(run('floorParts.get(frames[pos]).length===59'))
   assert(run('frames[pos][1]!==13||impacts.get(frames[pos]).damage.every(n=>n>=0)'))
   assert(!el.story.textContent.includes('undefined'))
   assert.equal((el.score.innerHTML.match(/ϟ/g)||[]).length,6)
   assert(run('frames[pos][0]===0 || frames[pos][9]+frames[pos][10]+2-(frames[pos][15][5]&1)-((frames[pos][15][5]>>1)&1)<=6'))
   assert(run('new Set(frames[pos][14].filter(alive).map(u=>u[2])).size===frames[pos][14].filter(alive).length'))
 }
 if(j<5)assert.equal(el.who.textContent,['South wins','South wins','South wins','South wins','North wins'][j])
 console.log('Replay',j+1,n,'events passed',el.who.textContent)
}
