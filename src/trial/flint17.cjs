// Flint. Prefer a breach this turn and set up an immediate second strike after refresh.
// All evaluations use only the displayed position after the candidate move.
module.exports=function flint(frame,side,opts,ctx){
 const enemy=1-side, home=[3,55],{dist,seals,entries}=ctx
 let best=-Infinity,k=0
 for(let j=0;j<opts.length;j++){
  const {after:f,kind,id}=opts[j],units=f[14],hp=f[5+side],target=f[5+enemy],ours=f[7+side],theirs=f[7+enemy]
  if(target<=0)return j
  let v=(frame[5+enemy]-target)*15+(hp-frame[5+side])*8
  v+=ours*10-theirs*9+(ours?2:0)
  let us=0,them=0,burst=0,retaliation=0,siege=0,risk=0
  for(let i=0;i<units.length;i++){
   const u=units[i],p=u[2],h=u[3]
   if(p<0||h<=0)continue
   const t=u[0],s=u[1],ready=u[5],mine=s===side,kit=u[4]&~u[10],seal=seals.includes(p)
   const stride=(t===6?1:2)+((kit>>2)&1),d=dist(p,home[1-s])
   const power=u[7]-(t===16&&seal?2:0),hit=power+2*((kit>>17)&1)
   const contact=d<=stride+1&&entries[1-s].some(cell=>cell===p||(dist(cell,p)<=stride&&!units.some(a=>a[2]===cell&&a[3]>0)))
   let z=2.8+power*.92+h*.56+1.65*!!kit+((kit>>7)&1)*1.8+((kit>>10)&1)*1.3
   if(ready){if(mine)us++;else them++;z+=2.4}
   if(t===9)z-=1
   if(t===16&&seal)z+=3
   if(t===12&&ready&&!u[12]&&f[9+s])z+=1.6
   if(contact){
     const damage=f[7+s]?hit:Math.min(hit,1)
     z+=(mine?2.25:1.15)*hit+(d===1?1.7:0)
     if(ready){
       if(mine){burst+=damage;siege=Math.max(siege,damage)}
       else {retaliation+=damage;risk=Math.max(risk,damage)}
     } else if(s===(frame[0]+1)%2 && damage>=f[6-s])z+=5
   }
   if(t)z+=(mine?1.35:.42)*(6-d)
   if(d>stride+1&&!seal)z-=(mine?.44:.2)*Math.min(dist(p,seals[0]),dist(p,seals[1]),dist(p,seals[2]))
   if(mine&&id===i&&contact){
    for(const a of units){
     if(a[1]===enemy&&a[5]&&a[2]>=0&&a[3]>0&&dist(p,a[2])<=(a[0]===6?2:3)+((a[4]>>2)&1)&&a[7]>=h+((kit>>7)&1)&&!kit){z-=5;break}
    }
   }
   v+=mine?z:-z
  }
  v+=burst*4.5-retaliation*4.2
  if(kind===6)v+=4
  if(kind===1)v+=1.2
  if(risk>=hp)v-=900
  if(siege>=target)v+=them?22:900
  if(ours>=target&&theirs<hp)v+=them?21:1100
  if(theirs>=hp&&ours<target)v-=us?19:800
  if(!us&&!them&&ours>=target&&theirs>=hp)v=0
  if(v>best){best=v;k=j}
 }
 return k
}
