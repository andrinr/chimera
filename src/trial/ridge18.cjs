// Ridge evaluates reactions from the resulting public position. Prefer keeping
// a viable defender on a seal and keeping the last spark for a ready ally.
module.exports=function ridgeReaction(before,side,prompt,variants,ctx){
 const {dist,seals}=ctx
 const foe=side^1
 const has=(u,m)=>!!((u[4]&~u[10])&(1<<m))
 const alive=u=>u[2]>=0&&u[3]>0
 const value=f=>{
    const units=f[14].filter(alive)
    if(f[13])return f[13]===3||Math.max(f[5],f[6])<=0?0:f[5+side]>0?1e6:-1e6
    let score=12*(f[5+side]-f[5+foe])+17*(f[7+side]-f[7+foe])
    let exposure=0
    for(const u of units){
       const [t,s,p,h,g,ready,,attack]=u,ours=s===side,on=seals.includes(p)
       const d=dist(p,s===1?3:55),reach=(t===6?1:2)+has(u,2)
       const hit=f[7+s]>+on?attack+2*has(u,17):1
       const gear=has(u,7)*4+has(u,9)*3+has(u,10)*4+has(u,8)*3+has(u,13)*2
       let mat=(t===9?6:10)+1.7*h+attack*2.1+ready*4+gear+(g?2:0)
       mat+=on?Math.min(4,h):-.85*Math.min(...seals.map(k=>dist(p,k)))
       mat+=d<=reach+1?hit*(ready?3:1.5):-.5*d
       if(ours){
          for(const v of units){
             if(v[1]!==foe||!v[5]||dist(p,v[2])>(v[0]===6?2:3)+has(v,2))continue
             const excess=v[7]-has(u,7)-h
             if(excess>=0&&!has(u,10)&&(!(g&~u[10])||excess>1))exposure=Math.max(exposure,on?13:7)
          }
       }
       score+=ours?mat:-mat
    }
    for(const s of [side,foe]){
       const sparks=f[9+s]
       const potential=units.some(u=>u[1]===s&&u[5]&&((u[0]===12&&!u[12])||u[0]===13||has(u,3)))
       score+=(s===side?1:-1)*(sparks*.25+(sparks&&potential?2.9:0))
       if(f[7+s]>=f[6-s])score+=(s===side?1:-1)*45
    }
    return score-exposure
 }
 let best=-Infinity,pick=prompt.choice
 for(const v of variants){
   // Preserve optional tools if the measurable outcomes tie.
   const score=value(v.frame)+(v.choice===-1?.05:0)
   if(score>best){best=score;pick=v.choice}
 }
 return pick
}
