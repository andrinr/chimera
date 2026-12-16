const {context,engine,options,prng,victory}=require('./arena.cjs')
const fs=require('node:fs'),assert=require('node:assert/strict'),zip=require('node:zlib')
const root=__dirname+'/../Checks/',agents={River:require('./agents/river.cjs'),Ridge:require('./agents/ridge.cjs')}
const m=engine()
function ratings(slug){
 const rows=fs.readFileSync(root+slug+'-screen.csv','utf8').trim().split('\n').slice(1).map(l=>l.split(',').map(Number))
 const map={}
 for(const [t,a,b,,,,n,w,d,o] of rows)if(!b){map[t]??={};map[t][a]=(w+.5*d)/(n-o)}
 return map
}
function draft(v,rank,side,policy,seed,ctx){
 const pool=v.creatures.slice(),gear=v.upgrades.slice(),draw=prng(seed),plan=[]
 function take(list,order,style,u){
   const ranked=list.slice().sort((x,y)=>order(y)-order(x)||x-y)
   const take=style==='uniform'?ranked.length:Math.min(2,ranked.length)
   return (style==='weak'?ranked.reverse():ranked)[Math.floor(u*take)]
 }
 for(let r=0;r<v.drafts;r++){
   const row=[],order=[r%2,1-r%2],style=s=>s!==side?'ranked':policy==='first'?r===0?'weak':'ranked':policy;
   for(const s of order){
      const score=t=>{
        const a=gear.filter(j=>rank[t][j]!=null).map(j=>rank[t][j]).sort((a,b)=>b-a)
        return a.length?.5*rank[t][0]+.5*a[0]:rank[t][0]-.12
      }
      const t=take(pool,score,style(s),draw())
      row[s]=t;pool.splice(pool.indexOf(t),1)
   }
   for(const s of order.reverse()){
      const scores=rank[row[s]],fit=gear.filter(j=>scores[j]!=null)
      const part=take(fit.length?fit:gear,j=>scores[j]||0,style(s),draw())
      row[2+s]=part;gear.splice(gear.indexOf(part),1)
   }
   for(let s=0;s<=1;s++){
      const a=ctx.entries[s];row[4+s]=a[Math.floor(draw()*a.length)]
   }
   plan.push(row)
 }
 return plan
}
function run(ctx,seed,plan,side,agent,when,save=false){
 let f=m.start(seed,ctx.key),frames=[f],cmds=[],pivot=-1,played=0,notes=[]
 const coord=()=>f[14].map(u=>[ctx.names[u[0]],u[2]])
 while(!f[13]&&(f[0]<64||m.state().phase!==0)){
   const {phase,side:active}=m.state()
   let cmd=null
   if(phase===0&&f[0]<ctx.drafts){
      cmd=plan[f[0]]
      assert(m.api.planRound(...cmd))
      f=m.frame();played++
      const recruits=f[14].slice(-2)
      for(const u of recruits)assert.equal(u[0],cmd[u[1]])
      if(save)notes[frames.length]='Draft · North takes '+ctx.names[cmd[0]]+' and '+ctx.parts[cmd[2]]+'. South takes '+ctx.names[cmd[1]]+' and '+ctx.parts[cmd[3]]+'.'
   }else if(phase===2&&active===side&&agent&&f[0]>=when){
      if(pivot===-1)pivot=cmds.length
      const opts=options(m,f,side),o=opts[agents[agent](f,side,opts,ctx)]
      cmd=[o.id,o.index];m.api.activate(...cmd);f=m.frame()
      if(save)assert.deepEqual(f,o.after)
   }else f=m.auto()
   cmds.push(cmd);if(save)frames.push(f)
 }
 const result=victory(f)
 return {out:result===null?null:result*(side?-1:1),pivot,played,rounds:f[0],hp:f.slice(5,7),...(save?{cmds,frames,notes}:{})}
}
function sweep(slug,N){
 const rank=ratings(slug),v=KIT.editions.find(v=>v.name.toLowerCase()===slug),s=Boards.spec(slug)
 const rng=prng(slug==='mini'?8168:17333),seen=new Set(),all=[]
 while(seen.size<N){
   const n=Math.floor(rng()*s.total);if(seen.has(n))continue
   const k=seen.size;seen.add(n)
   const ctx=context(slug,n),seed=16*(101000+k)+5*(k%4),coin=Math.floor(rng()*4294967296)
   for(const side of [0,1]){
     const agent=((k>>2)+side)%2?'Ridge':'River'
     const data={n,seed,coin,agent,side}
     for(const policy of ['ranked','uniform','first','weak']){
        const plan=draft(v,rank,side,policy,coin,ctx)
        data[policy]=run(ctx,seed,plan,side,null,0)
        if(policy==='weak'||policy==='first'||policy==='ranked')data[policy+'Plus']=run(ctx,seed,plan,side,agent,1)
        if(policy==='weak'||policy==='first')data[policy+'Late']=run(ctx,seed,plan,side,agent,ctx.drafts)
     }
     all.push(data)
   }
   if(seen.size%128===0)console.log(slug,seen.size)
 }
 fs.writeFileSync(root+slug+'-picks.json.gz',zip.gzipSync(JSON.stringify(all)))
}
function example(slug,policy,late){
 const data=JSON.parse(zip.gunzipSync(fs.readFileSync(root+slug+'-picks.json.gz'))),rank=ratings(slug)
 const v=KIT.editions.find(v=>v.name.toLowerCase()===slug),k=policy+(late?'Late':'Plus')
 for(const row of data){
   const {n,side,agent,coin,seed}=row
   if(row[policy].out!==-1||row[k].out!==1||row[k].played!==v.drafts)continue
   const ctx=context(slug,n),plan=draft(v,rank,side,policy,coin,ctx)
   const x=run(ctx,seed,plan,side,null,0,true),y=run(ctx,seed,plan,side,agent,late?v.drafts:1,true)
   if(x.played!==v.drafts||y.pivot<0)continue
   const at=y.pivot,f=y.frames[at]
   if(late&&f[5+side]>=f[6-side])continue
   assert.deepEqual(x.frames.slice(0,at+1),y.frames.slice(0,at+1))
   const games=[x,y].map((q,i)=>{
      const title=v.name+' '+n+' · '+(i?agent+' recovers':'Same draft · CPU')
      const game=[title,seed,q.frames,ctx.key,q.cmds,q.notes]
      for(let j=0;j<q.frames.length;j++)m.replay(game,j)
      return game
   })
   return {games,info:{slug,n,side,agent,at,round:f[0],hp:f.slice(5,7),end:[x.hp,y.hp],plan,policy,late}}
 }
}
if(require.main===module)sweep(process.argv[2],Number(process.argv[3]||1024))
module.exports={example}
