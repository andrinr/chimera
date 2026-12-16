// Reproducible two-seat matches and counterfactual forks. Commands are [unit, option].
// A null command advances the normal automated draft, reserve, CPU move or dusk.
const fs=require('fs'),assert=require('node:assert/strict'),zlib=require('zlib')
const {context,engine,options,prng,victory,labels}=require('./arena.cjs')
const policies={River:require('./agents/river.cjs'),Ridge:require('./agents/ridge.cjs')}
const m=engine(),root=__dirname+'/../Checks/'
const score=(result,s)=>result===null?null:(1+(s?-result:result))/2
function play(ctx,seed,seats,mode='clean',focus=-1,noise=0,save=false){
 let f=m.start(seed,ctx.key),changed=0,pivot=null,actions=0,eligible=0,leader=0,flip=0;
 const random=prng(noise),cmds=[],frames=[f]
 while(!f[13]&&(f[0]<64||m.state().phase!==0)){
   const {phase,side}=m.state(),policy=seats[side];
   let cmd=null;
   if(phase===2&&policy!=='CPU'){
     const opts=options(m,f,side)
     let pick=policies[policy](f,side,opts,ctx)
     assert(opts[pick])
     if(side===focus&&opts.length>1){
       eligible++;
       if(((mode==='late'||mode==='runner')&&f[0]>=ctx.drafts&&changed===0)||(mode==='noise'&&random()<.25)||mode==='random'){
         // Exclude the policy choice. On the single fork also exclude equivalent visible results.
         let other=opts.filter((o,k)=>k!==pick)
         if(mode==='late'||mode==='runner'){
           const a=JSON.stringify(opts[pick].after.slice(5))
           other=other.filter(o=>JSON.stringify(o.after.slice(5))!==a)
         }
         if(other.length){
           const alt=mode==='runner'?other[policies[policy](f,side,other,ctx)]:other[Math.floor(random()*other.length)]
           if(!pivot)pivot={at:cmds.length,r:f[0],planned:[opts[pick].id,opts[pick].index],alt:[alt.id,alt.index],n:opts.length}
           changed++;pick=opts.indexOf(alt)
         }
       }
     }
     const o=opts[pick];cmd=[o.id,o.index];m.api.activate(...cmd);f=m.frame()
     if(save)assert.deepEqual(f,o.after)
   }else f=m.auto()
   if(phase===2)actions++
   if(phase===3||f[13]){
      const sign=Math.sign(f[5]-f[6])
      if(sign&&leader&&sign!==leader&&f[0]>=ctx.drafts)flip++
      if(sign)leader=sign
   }
   cmds.push(cmd)
   if(save)frames.push(f)
 }
 const result=victory(f)
 return {result,r:f[0],finish:f[13],hp:f.slice(5,7),flip,actions,changed,eligible,pivot,...(save?{cmds,frames}:{})}
}
function sweep(slug,N){
 const rng=prng(slug==='mini'?2754389:8812177),seen=new Set(),out=[]
 const total=Boards.spec(slug).total
 while(seen.size<N){
   const n=Math.floor(rng()*total)
   if(seen.has(n))continue
   seen.add(n)
   const j=seen.size-1,ctx=context(slug,n),style=j%4,seed=(48000+j)*16+5*style
   const row={board:n,seed,style,gap:Boards.band(Boards.spec(slug),n)[3],legs:[]}
   for(const turn of [0,1]){
     const seats=turn?['Ridge','River']:['River','Ridge']
     const base=play(ctx,seed,seats),leg={seats,base,tests:[]}
     for(const side of [0,1]){
        const noise=Math.imul(seed+1,997)+side*7171
        const cpu=[...seats];cpu[1-side]='CPU'
        const alt=play(ctx,seed,seats,'late',side,noise)
        if(!alt.changed)assert.equal(alt.result,base.result)
        leg.tests.push({noiseSeed:noise,late:alt,runner:play(ctx,seed,seats,'runner',side,noise),noise:play(ctx,seed,seats,'noise',side,noise),cpu:play(ctx,seed,cpu)})
     }
     row.legs.push(leg)
   }
   out.push(row)
   if(seen.size%32===0)console.log(slug,seen.size,Date.now())
 }
 fs.writeFileSync(root+slug+'-league.json.gz',zlib.gzipSync(JSON.stringify(out)))
}
if(require.main===module)sweep(process.argv[2],Number(process.argv[3]||2048))
module.exports={play,score}
