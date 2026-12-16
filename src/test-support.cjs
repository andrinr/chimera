const {context,engine,options}=require('./arena.cjs'),assert=require('node:assert/strict')
const m=engine(),count={iri:0,yarrow:0,selfIri:0,selfYarrow:0,farIri:0,farYarrow:0,repeat:0}
m.liveRules()
for(const slug of ['mini','medium']){
 const kit=KIT.editions.find(x=>x.name.toLowerCase()===slug)
 for(let n=0;n<150;n++){
  const ctx=context(slug,n),seed=18045+n
  let f=m.start(seed,ctx.key)
  while(!f[13]&&f[0]<30){
   const {phase,side}=m.state()
   if(phase===2){
    const u=f[14]
    for(const [id,a] of u.entries()){
     if(![12,13].includes(a[0])||!a[5]||a[1]!==side||a[2]<0||a[3]<=0)continue
     const iri=a[0]===12,snap=m.snapshot()
     if(iri&&a[12]){assert(!m.actions(id).some(o=>o.kind===6));count.repeat++}
     for(const o of m.actions(id)){
      if(o.kind!==(iri?6:7))continue
      const y=u[o.target],self=o.target===id,dist=self?0:ctx.dist(o.dest,y[2])
      assert.equal(y[1],side);assert(dist<=2)
      if(iri){
       assert(!a[12]&&f[9+side]>0)
       assert(self?ctx.seals.includes(o.dest):!y[5])
       count.iri++;if(self)count.selfIri++;if(dist===2)count.farIri++
      }else{
       assert(y[3]<kit.stats[y[0]][1]);if(self)assert(f[9+side]>0)
       count.yarrow++;if(self)count.selfYarrow++;if(dist===2)count.farYarrow++
      }
      m.api.activate(id,o.index)
      const next=m.frame(),b=next[14][o.target]
      const sparkPickup=ctx.terrain(o.dest)==='Spark'&&landAt(f[15],o.dest)==='Spark'
      if(!sparkPickup)assert.equal(next[9+side],f[9+side]-1)
      if(iri){assert(b[5]);assert(next[14][id][12]);if(self&&m.state().side===side)assert(!next[14].some(v=>v[1]!==side&&v[2]>=0&&v[3]>0&&v[5]))}
      else {assert(b[3]>=Math.min(y[3]+2,kit.stats[y[0]][1]));assert(b[3]<=kit.stats[y[0]][1])}
      m.restore(snap)
     }
    }
   }
   f=m.auto()
  }
 }
}
console.log(count)
assert(Object.values(count).every(Boolean))
