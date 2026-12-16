// Flint uses reactions to keep a scoring route alive or reach the enemy Nexus.
module.exports=function flintReaction(before,side,prompt,variants,ctx){
 const other=1-side,home=[3,55]
 let best=-Infinity,pick=prompt.choice
 for(const {choice,frame:f} of variants){
  const own=f[5+side],opp=f[5+other],held=f[7+side],enemy=f[7+other]
  let v=(own-opp)*18+held*13-enemy*11+(held?3:0)+(f[9+side]-f[9+other])*.55
  let counter=0,ready=0
  for(const u of f[14]){
   const [t,s,p,h,e,r,,a]=u
   if(h<=0||p<0)continue
   const eq=e&~u[10],range=ctx.dist(p,home[1-s])
   const power=a-2*(t===16&&ctx.seals.includes(p))+2*((eq>>17)&1)
   const adjacent=range<=(t===6?2:3)+((eq>>2)&1)
   let z=4.8+h*.82+power*1.4+r*3+(7-range)*1.2
   if(adjacent)z+=power*1.7+1.5*(range===1)
   if(eq)z+=1.8+((eq>>7)&1)*1.6+((eq>>8)&1)+((eq>>10)&1)*1.4
   if(s===side&&ctx.seals.includes(p))z+=Math.min(3,h)*.7
   if(s===other&&r){
    ready++
    if(adjacent)counter=Math.max(counter,enemy?power:Math.min(1,power))
    if(prompt.kind===5&&ctx.dist(p,f[14][prompt.unit][2])<=3)z+=1.75
   }
   v+=s===side?z:-z
  }
  if(counter>=own)v-=150
  if(held>=opp&&enemy<own)v+=ready?14:350
  if(own<=enemy&&opp>held)v-=180
  if(choice===prompt.choice)v+=.001
  if(v>best){best=v;pick=choice}
 }
 return pick
}
