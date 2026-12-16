// River 17. Secure and sustain the valley, bank excess activations for the last move.
module.exports=function choose(frame,side,opts,ctx){
 const {dist,seals}=ctx,foe=side^1;
 let best=-Infinity,choice=0;
 for(let j=0;j<opts.length;j++){
    const {after:f,id,kind,target}=opts[j],units=f[14];
    if(f[5+foe]<=0)return j;
    const ready=[0,0],pressure=[0,0],reach=[0,0],area=[0,0],coverage=[0,0],income=[0,0];
    for(const a of units){
       const [t,s,p,h,m,up,,atk]=a;
       if(p<0||h<=0)continue;
       const mask=m&~a[10],on=seals.includes(p),speed=(t===6?1:2)+!!(mask&4);
       const gate=dist(p,s?3:55),strike=atk+2*!!(mask&(1<<17));
       const hit=f[7+s]>on?strike:Math.min(1,strike);
       ready[s]+=up;
       let v=(t===9?4:8)+h*1.55+atk*1.6+up*4+2*!!mask+2*!!(mask&128)+1.5*!!(mask&1024);
       let risk=0,near=0;
       const d=Math.min(dist(p,seals[0]),dist(p,seals[1]),dist(p,seals[2]));
       for(const b of units){
          if(a===b||b[2]<0||b[3]<=0)continue;
          const gap=dist(p,b[2]);
          if(b[1]===s){
             if(gap<=2&&seals.includes(b[2]))near++;
             if(t===12&&gap<=2&&!a[12]&&up&&!b[5]&&f[9+s])v+=1.6;
             if(t===13&&gap<=2&&b[3]<=3)v+=1.6;
          }else if(b[5]&&gap<=(b[0]===6?2:3)+!!(b[4]&4)){
             const harm=b[7]-!!(mask&128);
             if(harm>=h&&!(mask&1024)&&(!mask||harm>=h+2))risk=Math.max(risk,(on?10:5)+3*up);
             else if(harm>=h-1)risk=Math.max(risk,1.3);
          }
       }
       v-=risk;
       v+=on?17+Math.min(h,4)*.84+(t===16?2:0):Math.min(near,1)*1.65;
       v-=d*1.2+gate*.65;
       if(up){
          if(gate<=speed+1)pressure[s]=Math.max(pressure[s],hit);
          if(!on&&d<=speed+Number(t!==6))reach[s]++;
       }
       if(gate<=speed+1)v+=hit*1.7;
       if(gate===1)v+=1;
       if((t===12&&!a[12]&&up)||(t===13&&up&&h<5)||((mask&(1<<11|1<<19|8))&&!a[11]))income[s]++;
       for(let k=0;k<3;k++)if(dist(p,seals[k])<=1)coverage[s]|=1<<k;
       area[s]+=v;
    }
    for(const s of [side,foe]){
       const covered=coverage[s];
       area[s]+=f[5+s]*10+3*!!f[7+s]+3*Math.min(reach[s],3-f[7]-f[8]);
       area[s]+=1.9*((covered&1)+((covered>>1)&1)+(covered>>2));
       area[s]+=1.2*Math.min(f[9+s],income[s]);
    }
    let score=area[side]-area[foe];
    if(kind===7)score+=1.2+(target!==id?.5:0);
    if(kind===6)score+=target===id?2:3;
    if(kind===2)score+=1.1;
    const mine=f[5+side]-f[7+foe],other=f[5+foe]-f[7+side];
    if(!ready[0]&&!ready[1]&&(mine<=0||other<=0))score=other<=0?(mine<=0?0:1e6):-1e6;
    else{
       if(pressure[foe]>=f[5+side])score-=55;
       if(pressure[side]>=f[5+foe])score+=ready[foe]?8:65;
       if(other<=0&&mine>0)score+=ready[foe]?25:175;
       if(mine<=0&&other>0)score-=37;
    }
    if(score>best){best=score;choice=j}
 }
 return choice
}
