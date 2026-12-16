// River favors resilient seal carriers, preserving armor and the option
// to survive excess damage before spending parts on positional advantages.
module.exports = function react(before,side,prompt,variants,ctx){
  let best=-Infinity,pick=prompt.choice;
  for(const {choice,frame:f} of variants){
    const enemy=1-side, us=f[5+side], them=f[5+enemy];
    let score=15*(us-them)+19*(f[7+side]-f[7+enemy]);
    if(them<=0 && us>0)score+=1e5;
    if(us<=0 && them>0)score-=1e5;
    if(us-f[7+enemy]<=0)score-=30;
    if(them-f[7+side]<=0)score+=30;
    for(const a of f[14]){
      const [type,s,p,h,gear,ready,,atk]=a;
      if(h<=0||p<0)continue;
      const active=gear&~a[10],on=ctx.seals.includes(p);
      const gate=ctx.dist(p,s?3:55);
      let worth=9+atk*1.4+h*(on?2.6:1.6)+ready*4;
      worth+=!!active*2.4+!!(active&128)*2.2+!!(active&1024)*3.8;
      worth+=!!(active&256)*1.9+!!(active&512)*1.5+!!(active&4)*.7;
      if(active&(1<<17))worth+=gate<=3?3:.5;
      if(gate<=3)worth+=atk*(f[7+s]>Number(on)?1.1:.2);
      worth-=.48*gate+.9*Math.min(...ctx.seals.map(k=>ctx.dist(p,k)));
      if((type===12&&!a[12]&&ready)||(type===13&&ready&&h<5)||((active&((1<<19)|(1<<11)|8))&&!a[11]))worth+=Number(f[9+s]>0);
      score+=s===side?worth:-worth;
    }
    score+=.22*(f[9+side]-f[9+enemy]);
    score+=choice===prompt.choice?.01:0;
    if(score>best){best=score;pick=choice}
  }
  return pick
}
