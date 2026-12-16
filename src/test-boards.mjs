import assert from 'node:assert/strict'
import fs from 'node:fs'
import {gunzipSync} from 'node:zlib'
import vm from 'node:vm'
for(let f of ['bands','terrain','layouts','boards','replay-data','engine','match','kit'])vm.runInThisContext(fs.readFileSync('Guide/dist/'+f+'.js','utf8'))
const xy=[],links=[],m=new ChimeraMatch()
for(let y=0;y<9;y++)for(let x=0;x<7-y%2;x++)xy.push([x*2+y%2,y])
for(const [x,y] of xy)links.push(xy.flatMap(([a,b],j)=>(a-x)**2+3*(b-y)**2===4?[j]:[]))
for(const spec of layouts){
 const v=KIT.editions.find(v=>v.key===spec.key)
 const base=Boards.at(spec,0)
 assert.deepEqual(base,[v.outer,v.spark,v.spring,...[v.water,v.mountain].map(q=>q.reduce((x,k)=>x|bitOf(k),0)),0])
 assert.equal(Boards.valid(spec,spec.total),false)
 const rows=gunzipSync(fs.readFileSync('Checks/'+v.name+'-boards.csv.gz')).toString().trim().split('\n').slice(1)
 assert.equal(rows.length,spec.total)
 let games=0
 for(let n=0;n<spec.total;n++){
   const a=Boards.at(spec,n),key=Boards.encoded(spec,n),f=m.start(300000+n,key)
   assert.equal(Boards.number(spec,a),n)
   assert.deepEqual(Boards.decode(key),[spec,n])
   assert.deepEqual(f[15],a)
   assert.deepEqual(f.slice(5,7),[v.health,v.health])
   const types=v.cells.map(k=>landAt(a,k))
   for(const [type,num] of Object.entries({Nexus:2,Entry:v.widths[1]*2,Spark:2,Spring:2,Seal:3,Water:v.water.length*2,Mountain:v.mountain.length*2}))assert.equal(types.filter(x=>x===type).length,num)
   const free=new Set(v.cells.filter(k=>!['Water','Mountain','Nexus'].includes(landAt(a,k))))
   const open=new Set([9])
   for(const k of open)for(const j of links[k])if(free.has(j))open.add(j)
   assert.equal(open.size,free.size)
   if(n%spec.span===0){
     const [o,i,j]=a
     const swapped=Boards.move(spec,n,i,j)
     assert.deepEqual(Boards.at(spec,swapped),[o,j,i,...a.slice(3)])
     for(const gap of [0,1,2,...(v.name==='Medium'?[3]:[])]){
       const k=Boards.shuffle(spec,n,gap)
       assert.notEqual(k,n)
       if(gap)assert.equal(Boards.band(spec,k)[3],gap)
     }
     const record=[f]
     while(!record.at(-1)[13]&&record.length<1500){
        const next=m.auto()
        if(next)record.push(next)
     }
     assert(record.at(-1)[13])
     const row=rows[n].split(',').map(Number),last=record.at(-1)
     assert.deepEqual([300000+n,last[0],last[13],last[5],last[6]],[row[0],row[2],row[3],row[13],row[14]])
     m.replay(['Board',300000+n,record,key],Math.floor(record.length/2));games++
   }
 }
 console.log(spec.name,spec.total,'layouts verified for ID roundtrip, counters, tile quantities, paths and WASM parity.',games,'match replay checkpoints tested.')
}
