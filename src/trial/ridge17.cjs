// Ridge 0.17. Score each public outcome for vulnerability to the best immediate
// reply, preserving an activation and a clear counterstrike lane where possible.
const memory=new WeakMap()
const has=(u,i)=>!!((u[4]&~u[10])&(1<<i))
const alive=u=>u[2]>=0&&u[3]>0
const falls=(u,d)=>u[3]<=d&&!has(u,10)&&(!(u[4]&~u[10])||d>=u[3]+2)
const nature=[3,7,9,11,12,13],stone=[3,6,8,11,13,15,16],home=[3,55]
module.exports=function choose(frame,side,options,ctx){
 const {seals,dist,cells}=ctx,foe=1-side
 if(!memory.has(ctx)){
   const edges=[],water=[],ridge=[]
   for(const k of cells){
     edges[k]=cells.filter(j=>dist(k,j)===1&&!home.includes(j))
     water[k]=ctx.terrain(k)==='Water';ridge[k]=ctx.terrain(k)==='Mountain'
   }
   memory.set(ctx,{edges,water,ridge})
 }
 const {edges,water,ridge}=memory.get(ctx)
 function lane(u,units,target,r){
   if(dist(u[2],target)>r+1)return false
   const wings=has(u,1),wet=wings||nature.includes(u[0])||has(u,2),climb=wings||stone.includes(u[0])||has(u,4)
   let fringe=[u[2]],seen=new Set(fringe)
   for(let step=0;step<=r;step++){
      const next=[]
      for(const k of fringe){
         const occupied=k!==u[2]&&units.some(v=>v[2]===k)
         if(!occupied&&dist(k,target)===1)return true
         if(step===r||occupied&&!(wings&&!u[11]))continue
         for(const p of edges[k])if(!seen.has(p)&&(!water[p]||wet)&&(!ridge[p]||climb)){
           seen.add(p);next.push(p)
         }
      }
      fringe=next
   }
   return false
 }
 const nearEnd=Math.min(frame[5],frame[6])<=3,bodyScale=nearEnd?.72:1
 let best=-Infinity,pick=0
 for(let j=0;j<options.length;j++){
   const {after:f,id,kind,target}=options[j],hp=f[5+side],eh=f[5+foe],held=f[7+side],lost=f[7+foe]
   if(eh<=0)return j
   const units=f[14].filter(alive)
   const aReady=units.some(u=>u[1]===side&&u[5]),bReady=units.some(u=>u[1]===foe&&u[5])
   if(!bReady&&eh<=held&&hp>lost)return j
   const aura=(u,k)=>has(u,k)||units.some(t=>t[0]===3&&t[1]===u[1]&&dist(u[2],t[2])===1&&has(t,k))
   const stride=u=>(u[0]===6?1:2)+aura(u,2)
   let score=(hp-eh)*10+(held-lost)*16+((!!held)-(!!lost))*3
   let reply=0,hit=0,follow=0,freeScore=0,intercept=0
   for(const u of units){
      const [t,s,p,h,g,r,,atk]=u,on=seals.includes(p),own=s===side
      const d=dist(p,home[1-s]),reach=stride(u)
      const armor=aura(u,7),atkBase=atk-2*(t===16&&on)
      let value=bodyScale*((t===9?6:10)+h*1.72+atkBase*2+armor*4.5+aura(u,9)*2+has(u,8)*3+has(u,10)*3+(g?2.4:0))
      if(t===12&&!u[12]&&f[9+s])value+=3
      value+=r?(own?2:5):0
      if(on)value+=Math.min(4,h)*.7+(t===16?4:0)
      else{
        let closest=6
        for(const seal of seals)closest=Math.min(closest,dist(p,seal)+(units.some(v=>v[2]===seal)?1.5:0))
        value-=1.3*closest
        if(!own&&r&&closest<=reach+(t!==6))freeScore=1
      }
      value-=.65*d
      if(d<=reach+1&&lane(u,units,home[1-s],reach)){
         const power=atkBase+2*has(u,17),full=f[7+s]>(+on)
         const damage=full?power:1
         value+=(d===1?2.5:1.7)*damage
         if(r){
            if(own)follow=Math.max(follow,damage)
            else hit=Math.max(hit,damage)
         }
      }
      if(own&&bReady){
        for(const e of units){
          if(e[1]===side||!e[5])continue
          const gap=dist(e[2],p),limit=stride(e)
          if(gap>limit+2)continue
          if(on&&((e[0]===15&&gap>=2)||(has(e,4)&&gap<=limit+1)))intercept=Math.max(intercept,10)
          if(gap>limit+1)continue
          const deals=e[7]-armor-(e[0]===16&&gap>1&&seals.includes(e[2])?2:0)
          const returns=atk-aura(e,7)
          const killed=falls(u,deals),trade=falls(e,returns)
          if(trade&&has(u,8)&&!has(e,8))continue
          if(killed&&gap>1&&!lane(e,units,p,limit))continue
          const exchange=trade&&!(killed&&has(e,8)&&!has(u,8))
          let risk=(killed?10+on*15+r*4:0)+1.7*Math.min(h,deals)-returns*.75
          if(exchange)risk-=11+seals.includes(e[2])*9
          reply=Math.max(reply,risk)
        }
      }
      score+=own?value:-value
   }
   score-=Math.max(reply*.78,intercept,hit*7)
   score+=Math.min(eh,follow)*(bReady?2:6)
   if(hit>=hp)score-=2000
   if(follow>=eh)score+=bReady?12:900
   if(!aReady&&!bReady&&lost>=hp)score=held>=eh?0:-3000
   else if(eh<=held&&hp>lost)score+=27
   else if(lost>=hp)score-=aReady?20:90
   if(!aReady&&lost+freeScore>=hp&&eh>held)score-=18
   if(kind===6)score+=target===id?.9:5
   if(kind===7&&f[14][target][3]===frame[14][target][3])score-=1
   if(kind===1)score+=.75
   if(score>best){pick=j;best=score}
 }
 return pick
}
