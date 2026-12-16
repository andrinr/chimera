// River: hold a seal, then convert spare movers into direct Nexus pressure.
// Compare only the legal immediate outcomes supplied by the referee.
module.exports=function choose(frame,side,options,ctx){
 const {dist,seals}=ctx,foe=1-side;
 const bases=[3,55];
 let best=-Infinity,pick=0;
 for(let index=0;index<options.length;index++){
    const {after:f,id,kind}=options[index];
    if(f[5+foe]<=0)return index;
    const u=f[14],own=f[7+side],opp=f[7+foe];
    const mine=f[5+side],other=f[5+foe];
    let value=(mine-other)*10+(own-opp)*16+(+!!own-+!!opp)*3;
    let ready=0,theirs=0,hitUs=0,hitThem=0;
    for(let i=0;i<u.length;i++){
      const a=u[i],p=a[2],hp=a[3],t=a[0],s=a[1],up=a[5],atk=a[7];
      if(p<0||hp<=0)continue;
      const mask=a[4]&~a[10],on=seals.includes(p);
      const range=(t===6?1:2)+!!(mask&4);
      const d=dist(p,bases[1-s]);
      const ds=Math.min(dist(p,seals[0]),dist(p,seals[1]),dist(p,seals[2]));
      // Value occupying the contested center, material, and reusable equipment.
      let v=(t===9?4:7)+1.2*hp+1.4*atk+2*!!mask+1.4*!!(mask&128)+1.2*!!(mask&256);
      v+=up?4:0;
      if(on)v+=Math.min(4,hp)*.64+(t===16?2:0);
      v-=.75*(d-1)+.85*ds;
      if(up){ready++;if(s===foe)theirs++}
      const distanceBonus=d===1?1.2:d<=range+1?.93:d<=range+2?.35:0;
      const power=atk+2*!!(mask&(1<<17));
      const damage=f[7+s]>0?power:Math.min(power,1);
      v+=distanceBonus*(1.7+damage*1.65);
      if(up&&d<=range+1&&!on){
         if(s===foe)hitUs=Math.max(hitUs,damage);
         else hitThem=Math.max(hitThem,damage);
      }
      // Don't let a fragile unspent unit die before it moves. An
      // occupied seal needs more protection than an open approach.
      let danger=0;
      for(let j=0;j<u.length;j++){
         const b=u[j];
         if(b[1]===s||!b[5]||b[2]<0||b[3]<=0)continue;
         const reach=(b[0]===6?2:3)+!!(b[4]&4);
         const gap=dist(p,b[2]);
         if(gap>reach)continue;
         let harm=b[7]-!!(mask&128);
         if((mask&256)&&!(b[4]&256)&&atk>=b[3]+(b[4]?2:0))continue;
         if(harm>=hp&&!(mask&1024)&&(!mask||harm>=hp+2)){
            danger=Math.max(danger,(on?10:4)*(gap===1?1:.7)+(up?2:0));
         }
      }
      v-=danger;
      value+=s===side?v:-v;
    }
    // Check end-of-round outcomes before spending time on the next turn.
    const ours=mine-opp,enemy=other-own;
    if(!ready&&(ours<=0||enemy<=0)){
       value=enemy<=0?(ours<=0?0:100000):-100000;
    }else{
       if(enemy<=0&&ours>0)value+=theirs?19:800;
       if(ours<=0&&enemy>0)value-=30;
       if(hitUs>=mine)value-=55;
       if(hitThem>=other)value+=theirs?7:60;
       if(kind===6)value+=3.2;
       // Prefer an actual strike over a positional tie.
       if(kind===1)value+=1.9;
       if(f[14][id][3]>0&&seals.includes(f[14][id][2]))value+=.06;
    }
    if(value>best){best=value;pick=index}
 }
 return pick
}
