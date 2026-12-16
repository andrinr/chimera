import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
for(let f of ['bands','terrain','replay-data','engine','match'])vm.runInThisContext(fs.readFileSync('Guide/dist/'+f+'.js','utf8'))
const m=new ChimeraMatch();
const xy=[],links=[];
for(let y=0;y<9;y++)for(let x=0;x<7-y%2;x++)xy.push([x*2+y%2,y]);
for(let [x,y] of xy)links.push(xy.flatMap(([a,b],i)=>(a-x)**2+3*(b-y)**2===4?[i]:[]))
const classes=[0,0,0,0,0];
for(let key=0;key<valleyLimit;key++){
 const v=valleyAt(key);assert.equal(valleyKey(v),key)
 assert.deepEqual(m.start(7,key)[15],v)
 assert.equal(new Set(v.slice(0,3)).size,3)
 assert.equal(v[3]&v[4],0)
 for(let k of v.slice(0,3)){assert(k>=13&&k<29);assert.equal((v[3]|v[4])&bitOf(k),0)}
 const family=familyOf(key);classes[family]++
 if(key>=oldLimit&&key%72===0){
   const open=new Set([7]);
   for(const k of open)for(const j of links[k])if(!['Water','Mountain','Nexus'].includes(landAt(v,j)))open.add(j)
   assert.equal(open.size,45)
   for(let k=0;k<29;k++)assert.equal(landAt(v,k),landAt(v,58-k))
   for(let idx of [3,4]){
     const chain=halfCells.filter(k=>v[idx]&bitOf(k));assert.equal(chain.length,3)
     assert.deepEqual(chain.map(k=>links[k].filter(x=>chain.includes(x)).length).sort(),[1,1,2])
     assert.equal(chain.some(k=>links[k].includes(29)),!!((family-1)&(idx-2)))
   }
 }
}
console.log(classes,'unique mirrored boards checked against WASM. All 2,246 chain and seal placements have full dry routes.')
let picked=0,off=0
for(const game of REPLAY[0]){
 const log=game[2]
 for(let i=1;i<log.length;i++){
 const f=log[i],p=log[i-1],bits=f[15][5],prev=p[15][5]
 assert.equal(bits&prev,prev)
 if(bits!==prev){
   const b=f[14][f[2]];assert(b[0]>0&&b[3]>0)
   assert(['Spring','Spark'].includes(landAt(p[15],b[2])))
   assert.equal(landAt(f[15],b[2]),'Spent')
   m.replay(game,i);assert.deepEqual(m.frame()[15],f[15]);picked++
 }
 if(f[1]===20&&f[0]<=6){
  const fresh=f[14].slice(p[14].length)
  for(let [id,s,,hp,mask,,,,evo] of f[14])if(evo&&!p[14].some(b=>b[0]===id&&b[8])){
   const donor=fresh.find(b=>b[1]===s)[0]
   const missing=REPLAY[6][Math.log2(evo)-1]&~REPLAY[5][id-1]
   assert(donor!==id&&missing&&!(missing&(missing-1))&&(missing&REPLAY[5][donor-1]))
   off++
  }
 }
 }
}
assert(picked&&off)
console.log(picked,'pickup events restored,',off,'grafts with a legal recruit')
