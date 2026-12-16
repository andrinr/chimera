// Sample at most one activation per phase per board, without seeing its outcome.
// Every alternative receives identical reply seeds, twice for each of four styles.
const {context,options,engine,prng,victory}=require('./arena.cjs')
const fs=require('fs'),assert=require('assert/strict'),m=engine(),random=prng(17307)
assert(m.api.continuation,'Build the study engine first')
const rows={},N=256
for(const slug of ['mini','medium']){
 const seen=new Set(),groups=rows[slug]={early:[],late:[]}
 while(seen.size<N){
  const n=Math.floor(random()*Boards.spec(slug).total)
  if(seen.has(n))continue
  seen.add(n)
  const ctx=context(slug,n),i=seen.size,seed=(10000+i)*16+(i%4)*5
  let f=m.start(seed,ctx.key),sample={},count={early:0,late:0}
  while(!f[13]&&(f[0]<64||m.state().phase!==0)){
   const {phase,side}=m.state(),when=f[0]<ctx.drafts?'early':'late'
   if(phase===2&&random()<1/++count[when])sample[when]={snap:m.snapshot(),frame:f,side}
   f=m.auto()
  }
  for(const [when,{snap,frame,side}] of Object.entries(sample)){
   m.restore(snap)
   const opts=options(m,frame,side),plans=new Map(),scores=[]
   let unfinished=0
   for(const o of opts){
    m.restore(snap);m.api.activate(o.id,o.index)
    const after=m.snapshot()
    let points=0
    for(let j=0;j<8;j++){
     m.restore(after);m.api.continuation(seed*10+j,j%4)
     let a=o.after
     while(!a[13]&&(a[0]<64||m.state().phase!==0))a=m.auto()
     const res=victory(a)
     if(res===null)unfinished++
     else points+=(1+res*(side?-1:1))/2
    }
    scores.push(points)
    const key=[o.id,o.kind,o.kind?o.target:-1].join('/')
    plans.set(key,Math.max(points,plans.get(key)||0))
   }
   const hi=Math.max(...scores),lo=Math.min(...scores),best=[...plans.values()]
   groups[when].push({n,round:frame[0],side,actions:opts.length,plans:plans.size,hi,lo,near:best.filter(x=>x>=hi-1&&x>=4).length,weak:best.filter(x=>x<=hi-4).length,unfinished})
  }
  if(i%32===0)console.log(slug,i)
 }
}
fs.writeFileSync('Checks/depth.json',JSON.stringify(rows))
