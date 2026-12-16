// Ridge values retained scoring positions and survivable counterattacks.
// Evaluate the public result of each legal activation, then estimate likely replies.
module.exports=function choose(frame,side,options,ctx){
  const {dist,seals}=ctx, opp=1-side, bases=[3,55]
  const alive=u=>u[2]>=0 && u[3]>0
  const has=(u,k)=>!!((u[4]&~u[10])&(1<<k))
  const on=p=>seals.includes(p)
  const bitcount=x=>{let n=0;while(x){n++;x&=x-1}return n}
  const lethal=(u,dmg)=>dmg>=u[3]&&!has(u,10)&&(!(u[4]&~u[10])||dmg>u[3]+1)
  const late=Math.min(frame[5],frame[6])<=3
  const hpweight=late?6.4:4.2
  const urgent=frame[5+side]<=3
  const bestNow=new Map()
  for(const o of options){
    const gain=frame[5+opp]-o.after[5+opp]
    if(gain>=frame[5+opp])return options.indexOf(o)
    bestNow.set(o.id,Math.max(bestNow.get(o.id)||0,gain))
  }
  function score(o){
    const f=o.after,own=f[5+side],enemy=f[5+opp],held=f[7+side],against=f[7+opp]
    const units=f[14].filter(alive),enemyReady=units.some(u=>u[1]===opp&&u[5])
    const ownReady=units.some(u=>u[1]===side&&u[5])
    const free=seals.filter(k=>!units.some(u=>u[2]===k))
    let value=(own-enemy)*hpweight+(held-against)*(late?8.1:7.2)
    let danger=0,opHit=0,ourHit=0
    const armor=u=>has(u,7)||units.some(b=>u!==b&&u[1]===b[1]&&b[0]===3&&has(b,7)&&dist(u[2],b[2])===1)
    for(const u of units){
      const [t,s,p,h,eq,ready,,atk]=u
      const ours=s===side,seal=on(p),d=dist(p,bases[1-s])
      const stride=(t===6?1:2)+has(u,2)
      const arm=armor(u),eqVal=bitcount(eq)*1.75+has(u,10)*1.5+arm*1.8+has(u,8)*1.2+has(u,9)*1.15
      const power=atk-(t===16&&seal?2:0)
      let unit=3.9+power*1.25+h*.85+eqVal+(t===12?1:0)
      if(t===9)unit-=1.3
      if(!ours&&ready)unit+=2.5
      if(seal)unit+=(h>=4?.8:.1)+(t===16?2:0)+(p===29?.35:0)
      const potential=power+2*has(u,17),hit=(ours?held:against)?potential:Math.min(potential,1)
      if(d<=stride+1){
        unit+=Math.min(potential,ours?enemy:own)*(d===1?.96:.58)
        if(ready){
          if(ours)ourHit=Math.max(ourHit,hit)
          else opHit=Math.max(opHit,hit)
        }
      }else unit-=Math.min(6,d-stride-1)*.36
      if(!seal){
        let nearest=5
        for(const k of seals)nearest=Math.min(nearest,dist(p,k)+(free.includes(k)?0:1))
        unit-=.46*nearest
      }
      // A killable defender may concede both material and a seal before dusk.
      if(ours&&enemyReady){
        for(const v of units){
          if(v[1]===side||!v[5])continue
          const gap=dist(v[2],p),reach=(v[0]===6?1:2)+has(v,2)
          if(gap>reach+1)continue
          const strike=v[7]-(v[0]===16&&gap>1&&on(v[2])?2:0)-arm
          const counter=atk-armor(v),dies=lethal(u,strike),trades=lethal(v,counter)&&!(has(v,8)&&!has(u,8)&&dies)
          let risk=dies?(seal?11:6)+(ready?2:0):.35*Math.max(0,strike)
          if(trades)risk-=5
          if(gap>1)risk*=.68
          if(has(u,8)&&!has(v,8)&&trades)risk=0
          if(seal&&((v[0]===15&&gap<=reach+2)||has(v,4)))risk=Math.max(risk,4)
          danger=Math.max(danger,risk)
        }
      }
      value+=(ours?unit:-unit)
    }
    value-=danger
    if(opHit>=own)value-=500
    else value-=1.7*opHit
    if(ourHit>=enemy)value+=enemyReady?6:60
    else value+=.65*ourHit
    // An unopposed dusk has an exact score. A contested one is only a forecast.
    const win=held>=enemy,loss=against>=own
    if(!enemyReady&&win&&!loss)value+=1100
    if(!ownReady&&!enemyReady){
      if(loss&&!win)value-=1100
      if(loss&&win)value=0
    }else{
      if(win&&!loss)value+=enemyReady?14:0
      if(loss&&!win)value-=ownReady?9:35
      if(urgent&&held===0&&against>0)value-=5
    }
    if(o.kind===6)value+=5.9
    if(o.kind===10)value+=.4
    if(o.kind===1)value+=.55
    if(o.kind!==1&&bestNow.get(o.id))value-=.4
    if(o.kind===0&&frame[14][o.id][2]===o.dest&&on(o.dest))value-=.05
    return value
  }
  let best=-Infinity,k=0
  for(let i=0;i<options.length;i++){
    const v=score(options[i])
    if(v>best){best=v;k=i}
  }
  return k
}
