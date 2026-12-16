// Short, cancellable board events. Only the game engine changes the position.
const Motion=(()=>{
 const running=new Set(),temporary=new Set();
 const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
 function clear(){
   for(const a of running)a.cancel();
   for(const n of temporary)n.remove();
   running.clear();temporary.clear()
 }
 function play(el,frames,ms,delay=0,remove=false){
   if(!el)return;
   const rate=Math.max(.75,Number($('speed').value)||1);
   const a=el.animate(frames,{duration:ms/rate,delay:delay/rate,fill:'backwards',easing:'linear'});
   running.add(a);
   a.onfinish=a.oncancel=()=>{running.delete(a);if(remove){temporary.delete(el);el.remove()}}
 }
 function effect(board,c,style,text){
   const el=document.createElement('span');
   el.className='boardFx '+style;el.textContent=text;el.setAttribute('aria-hidden','true');
   el.style.left=c[0]+'px';el.style.top=c[1]+'px';
   board.append(el);temporary.add(el);return el
 }
 const shift=(dx,dy)=>dx+'px '+dy+'px';
 function hop(el,from,to,ms,delay=0,route=0){
   if(!el||!from||!to||from===to)return;
   const x=from[0]-to[0],y=from[1]-to[1];
   const lift=Math.min(20,Math.hypot(x,y)*.16);
   const steps=route===2?[
    {translate:shift(x,y),opacity:1},{translate:shift(x,y+lift),opacity:0,offset:.37},
    {translate:shift(0,lift),opacity:0,offset:.53},{translate:shift(0,0),opacity:1}
   ]:[
    {translate:shift(x,y),easing:'ease-in'},
    {translate:shift(x*.58,y*.58-lift),offset:.43,easing:'ease-out'},
    {translate:'0px 0px',offset:.88},{translate:shift(0,-lift*.09),offset:.94},{translate:'0px 0px'}
   ];
   play(el,steps,ms,delay)
 }
 function preview(before,m,points){
   if(reduced())return;
   const actor=m?.cell?m:before;
   if(!actor?.cell||actor.dest===actor.start)return;
   const [from,to]=m?.cell?[m.start,m.dest]:[before.dest,before.start];
   hop($('pawn'+actor.id),points[from],points[to],240,0,actor.cell.route)
 }
 function floatText(board,point,text,delay,style='loss'){
   const el=effect(board,point,'flying '+style,text);
   play(el,[{opacity:0,translate:'0 0'},{opacity:1,offset:.12,translate:'0 -.5em'},
     {opacity:1,offset:.69,translate:'0 -1.5em'},{opacity:0,translate:'0 -2.2em'}],460,delay,true)
 }
 function pulse(board,point,delay,style){
   const ring=effect(board,point,'wave '+style,'');
   play(ring,[{scale:.2,opacity:1},{scale:.9,opacity:.9,offset:.42},{scale:1.36,opacity:0}],330,delay,true)
 }
 function event({previous,projected},f,board,points){
   clear();if(reduced()||!previous)return;
   const [,kind,actor,target]=f,was=previous[14],now=f[14],report=impacts.get(f);
   const fight=kind===13,strike=kind===1;
   const start=projected?.cell&&actor===projected.id?projected.dest:was[actor]?.[2];
   const dest=report?.cell??now[actor]?.[2];
   const approach=start!=null&&start!==dest&&dest>=0?265:0;
   const impact=approach+(fight||strike?138:30);
   const location=i=>i===actor?dest:was[i]?.[2];
   const foe=strike?(was[actor][1]?3:55):was[target]?.[2];
   const nodes=new Map();
   now.forEach((u,i)=>{
     const old=was[i];let el=$('pawn'+i);
     const a=i===actor?start:old?.[2],b=i===actor?dest:u[2];
     if(!alive(old)){
       if(alive(u)){
         play(el,[{opacity:0,translate:'0 -1.5em'},{opacity:1,translate:'0 .12em',offset:.76},{translate:'0 0'}],320);
         pulse(board,points[u[2]],140,'birth')
       }
       return
     }
     if(!alive(u)){
       const tile=points[b]||points[a];
       el=effect(board,tile,'departed','');
       const img=document.createElement('img');img.src=Figures.src(old);img.alt='';el.append(img);
       play(el,[{opacity:1},{opacity:0,filter:'grayscale(1)',scale:.72}],260,impact+60,true)
     }
     if(!el)return;
     nodes.set(i,el);
     // Glide and swaps may put a piece somewhere else after the action.
     const final=alive(u)?u[2]:b;
     if(i===actor&&b!==final&&points[b]){
       const offset=k=>shift(points[k][0]-points[final][0],points[k][1]-points[final][1]);
       const duration=impact+340;
       play(el,[{translate:offset(a)},{translate:offset(b),offset:approach/duration},
        {translate:offset(b),offset:(impact+135)/duration},{translate:'0 0'}],duration)
     }else if(a!==final)hop(el,points[a],points[final],i===actor?approach:245,i===actor?0:approach,i===actor?report?.route:0);
     if(u[4]&~old[4])pulse(board,points[final],impact,'birth');
     if(!fight&&u[3]!==old[3]){
       const delta=u[3]-old[3];
       floatText(board,points[final]||points[a],(delta>0?'+':'−')+Math.abs(delta)+' ♥',impact,delta>0?'heal':'loss')
     }
   });
   if((fight||strike)&&points[dest]&&points[foe]){
     const [x,y]=points[dest],[X,Y]=points[foe];
     const lunges=fight?[actor,target]:[actor];
     for(const id of lunges){
       const sign=id===actor?1:-1;
       const figure=nodes.get(id)?.querySelector('.bust')||nodes.get(id)?.querySelector('img');
       const toward=k=>shift((X-x)*k*sign,(Y-y)*k*sign);
       play(figure,[{translate:'0 0'},{translate:toward(-.07),offset:.19},
         {translate:toward(strike ? .43 : .27),offset:.43},{translate:toward(-.05),offset:.76},{translate:'0 0'}],320,approach)
     }
     const contact=strike?points[foe]:[(X+x)/2,(Y+y)/2];
     pulse(board,contact,impact,'clash');
     const spark=effect(board,contact,'burst','');
     play(spark,[{scale:.35,opacity:0},{scale:1.15,opacity:1,offset:.22},{scale:1.35,opacity:0}],225,impact-25,true);
     if(fight)for(const [i,hits] of (report?.damage||[]).entries()){
       if(!hits)continue;
       const at=points[location(i)];
       floatText(board,at,'−'+hits,impact);
       if(i!==actor&&i!==target)pulse(board,at,impact,'clash')
     }
   }
   for(const side of [0,1]){
     const loss=previous[5+side]-f[5+side];
     if(loss)floatText(board,points[side?55:3],loss>0?'−'+loss:'+'+(-loss),impact,loss>0?'loss':'heal')
   }
   if(kind!==20&&kind!==19){
     const taken=previous[15][5]^f[15][5];
     for(let j=0;j<4;j++)if(taken&(1<<j)){
       const k=f[15][1+(j>>1)];
       floatText(board,points[j%2?58-k:k],j<2?'+1 ϟ':'Spring',impact+125,'pickup')
     }
   }
 }
 return {clear,preview,event}
})();
