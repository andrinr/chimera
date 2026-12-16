'use strict';
const [games,,names,parts]=REPLAY,$=k=>document.getElementById(k);
const agentOffset=games.length;
AGENT_GAMES.push(...DRAFT_GAMES);
games.push(...AGENT_GAMES);
if(typeof PAIR_GAMES!=='undefined')for(const entry of Object.values(PAIR_GAMES))games.push(entry.record);
let replayIndex=0;
const missingForce=(type,j)=>['Fire','Nature','Stone','Wind'].filter((_,i)=>(REPLAY[6][j-1]&~REPLAY[5][type-1])&(1<<i)).join(' + ');
const table=[],teams=['North','South'],namesOf=m=>parts.filter((p,j)=>m&(1<<j)).join(', ');
for(let j=0;j<9;j++)for(let i=0;i<7-j%2;i++)table.push([(i-3+.5*(j%2))*40,(4-j)*20*Math.sqrt(3),String.fromCharCode(65+j)+(i+1),j]);
// Hex buttons, portraits and aim lines share the same screen-space coordinates.
function boardLayout(field,w,h,direction,wide){
 const cols=1+2*Math.max(...field.map(k=>Math.abs(table[k][0]/40)));
 const dx=Math.min(138,(w-10)/(cols+.04),(h-10)/(wide?5:5.8));
 const dy=Math.min(dx*.88,(h-12)/9.48);
 return {dx,dy,extra:(w-dx*cols)/2,centres:table.map(([x,,,row])=>[w/2+direction*x*dx/40,h/2+direction*(row-4)*dy])}
}
function toolStatus(u){const m=KIT.side.find(n=>u[4]&(1<<n));return m?' '+parts[m]+' · '+(u[10]&(1<<m)?'locked':u[11]?'spent':'ready')+'.':''}
let edition=null,boardNumber=0;
function useEdition(key){
 const [s,n]=Boards.decode(key);
 boardNumber=n;edition=KIT.editions.find(v=>v.key===(s?.key??key))||null;guideBack(edition,n)
}
function guideBack(v,n){$('guideBack').href=v?'index.html?format='+v.name.toLowerCase()+'&board='+n+'#setup':'Collection.html#lab'}
function ability(t){return edition?.abilities?.[t]||abilities[t]}
function fieldTitle(){return edition.name+' · Board '+boardNumber}
const inField=k=>!edition||edition.cells.includes(k);
const draftLimit=()=>edition?.drafts||6;
const alive=u=>u&&u[2]>=0&&u[3]>0, hex=k=>table[k]?.[2]||'off board';
let liveMatch=null,pads=new Map(),centres=[],viewChange=()=>{},tapBoard=null,autoTimer=0;
let pickedTile=-1,showSquads=()=>{};
let frames,pos,chosen=-1,playing=false,clock;
let drawTactics=null;
function draw(animate=false){drawTactics?.(animate)}
function inspect(){
 let u=frames[pos][14][chosen];
 if(u&&edition&&typeof Keywords!=='undefined'){
  $('details').innerHTML='<b>'+names[u[0]]+' · '+(alive(u)?hex(u[2])+' · '+u[7]+' ATK · '+u[3]+' VIT':u[3]?'riding':'fallen')+'</b>'+Keywords.card(u[0])+
   parts.map((p,j)=>u[4]&(1<<j)?'<div class="effectKeyTitle">'+p+(u[10]&(1<<j)?' · locked':KIT.side.includes(j)&&u[11]?' · spent':'')+'</div>'+Keywords.card(j,false):'').join('');
  return
 }
 $('details').textContent=u?names[u[0]]+' · '+(alive(u)?hex(u[2])+' · '+u[7]+' ATK · '+u[3]+' VIT'+(u[6]?' · poisoned':'')+(u[9]>=0?' · carries a rider':''):u[3]?'riding':'fallen')+'. '+ability(u[0])+(u[4]?' Equipped with '+namesOf(u[4])+'.':'')+toolStatus(u)+(u[10]?' Locked '+namesOf(u[10])+'.':''):'Teal plays North. Copper plays South. Gold hexes mark seals.';
}
function seek(i,animate=false){
 const before=pos;
 pos=i=Math.max(0,Math.min(frames.length-1,i));
 const transition=animate&&pos===before+1?{previous:frames[before],projected:typeof moveOptions!=='undefined'?moveOptions:null}:null;
 let x=frames[i],p=frames[Math.max(0,i-1)], [r,e,id,target,start]=x,now=x[14],old=p[14],u=now[id],v=now[target];
 pickedTile=-1;chosen=id;
 $('tileInfo').textContent=(edition?fieldTitle():'Valley '+valleyKey(x[15]))+' · Select a tile to read its rule.';
 for(let k=0;k<4;k++)if((x[15][5]^p[15][5])&(1<<k))pickedTile=k%2?58-x[15][1+(k>>1)]:x[15][1+(k>>1)];
 $('round').textContent=r?'Round '+r:'Setup';$('event').textContent=(i+1)+' / '+frames.length;$('line').value=i;
 Array.from($('ticks').children).forEach((b,j)=>b.classList.toggle('active',r===(liveMatch?j:j+1)));
 const starting=liveMatch&&edition&&pos===frames.length-1&&!x[13]&&liveMatch.state().phase===0;
 const budget=edition?.drafts===3&&(liveMatch||games[replayIndex][7]>=3)?1:2;
 const held=starting?[0,1].map(j=>budget+liveMatch.api.carry(j)):r?[x[9],x[10]]:[budget,budget],onMap=2-(x[15][5]&1)-((x[15][5]>>1)&1),bank=6-held[0]-held[1]-onMap;
 $('score').innerHTML=teams.map((a,j)=>'<div class="team" style="--hp:'+Math.max(0,Math.min(100,x[5+j]*100/(edition?.health||15)))+'%" title="Nexus health"><small>'+a+'</small><b>'+Math.max(0,x[5+j])+'</b><span>'+x[7+j]+' seal'+(x[7+j]===1?'':'s')+' <br><span class="statGap"> · </span>'+held[j]+' spark'+(held[j]===1?'':'s')+'</span></div>').join('')+
  '<div class="bankStrip" aria-label="Six spark coins"><span>Bank '+bank+' · Map '+onMap+'</span><b aria-hidden="true">'+['north','south','map','spent'].map((kind,j)=>('<i class="'+kind+'">ϟ</i>').repeat([held[0],held[1],onMap,bank][j])).join('')+'</b></div>';
 let headline=e===19?'The valley':e===20?r<=draftLimit()?'Draft & deploy':x[11]+x[12]>p[11]+p[12]?'Reserve arrives':'Refresh':e===22?'Seal scoring':names[u[0]];
 let verbs=['Moves or waits','Strikes the Nexus','Salvages from '+hex(target),'Restores its Nexus','Mends','Hatches at '+hex(target),'Readies','Heals','Rides','Equips','Locks a part on','Pulls','Swaps with','Battles','Ferries','Mirror cancels the Act on'];
 let body=e===19?['Each Nexus starts with '+(edition?.health||15)+' health.']:e===20?['All creatures ready.']:e===22?[edition?'Resolve recovery, then score seals.':'Resolve poison, recovery and seals.']:[(start!==u[2]&&alive(u)?hex(start)+' → '+hex(u[2])+' · ':'')+((e===0&&start!==u[2])?'Moves':verbs[e])+((e===4||e>=6&&e<=15)&&v?' '+names[v[0]]:'')+'.'];
 if(id>=0&&e===6)body.push((id===target?'Iri readies herself on the seal. ':'')+'One spark spent. The eye closes until refresh.');
 if(id>=0&&e===7&&id===target)body.push('Yarrow spends one spark to heal herself.');
 if(pickedTile>=0)body.push(hex(pickedTile)+(landAt(p[15],pickedTile)==='Spark'?' · +1 spark.':' · spring used.'));
 now.forEach((b,k)=>{
  let a=old[k],n=names[b[0]];
  if(!alive(a)&&alive(b))body.push(teams[b[1]]+' adds '+n+' at '+hex(b[2])+'.');
  if(alive(a)&&!b[3]){
    const drops=typeof floorParts!=='undefined'&&floorParts.has(x)?a[4]&(floorParts.get(x)[b[2]]||0):null;
    if(drops!==null&&(a[4]&~drops))body.push(n+' sacrifices '+namesOf(a[4]&~drops)+'.');
    body.push(n+' falls at '+hex(b[2])+'.'+(drops?' Drops '+namesOf(drops)+'.':''));
  }
  else if(alive(a)&&b[3]!==a[3])body.push(n+' '+a[3]+' → '+b[3]+' VIT.');
  let gain=b[4]&~(a?.[4]||0);
  if(b[11]&&!a?.[11]&&toolStatus(b)&&!gain)body.push(n+' turns the rotor.'+toolStatus(b));
  if(gain){body.push(n+' gains '+namesOf(gain)+'.');if(gain&b[8]){chosen=k;let j=parts.findIndex((_,j)=>gain&(1<<j));if(b[8]&(1<<j))body.push(names[now.find((c,k)=>k>=old.length&&c[1]===b[1])[0]]+' lends '+missingForce(b[0],j)+' through the graft.')}}
  if(b[3]&&a&&(a[4]&~b[4]))body.push(n+' sacrifices '+namesOf(a[4]&~b[4])+' to survive.');
 });
 for(let j=0;j<2;j++)if(x[5+j]!==p[5+j])body.push(teams[j]+' Nexus '+p[5+j]+' → '+Math.max(0,x[5+j])+'.');
 $('phase').textContent=x[13]?'Game over':id<0?r?'Round '+r:'Setup':teams[u[1]]+' · '+hex(start);
 if(x[13]){body.unshift(headline+'.');headline=x[13]===3||Math.max(x[5],x[6])<=0?'Draw':teams[+(x[6]>x[5])]+' wins'}
 const note=!liveMatch&&games[replayIndex]?.[5]?.[i];
 if(note)body.push(note);
 $('who').textContent=headline;$('story').textContent=body.join(' ');inspect();
 let pts=frames.slice(0,i+1).map((f,j)=>[j*220/Math.max(1,frames.length-1),31-1.7*(f[5]-f[6])]);
 $('plot').innerHTML='<path stroke="#baa" d="M0 31H220"/><polyline fill="none" stroke="#176966" stroke-width="2" points="'+pts.join(' ')+'"/><circle r="3" cx="'+pts[i][0]+'" cy="'+pts[i][1]+'" fill="#a0462e"/>';
 viewChange();
 draw(transition);
 if(i===frames.length-1&&playing)stop()
}
function stop(){clearTimeout(clock);clearTimeout(autoTimer);playing=false;$('play').classList.toggle('pause',false);$('play').textContent=liveMatch?'Auto play':'Play'}
function advance(){if(!playing)return;seek(pos+1,true);if(playing)clock=setTimeout(advance,1550/+$('speed').value)}
function step(d){if(liveMatch&&pos===frames.length-1&&d>0)return;stop();if(liveMatch)watch=false;seek(pos+d,true)}
$('play').onclick=()=>{if(playing)return stop();if(pos===frames.length-1)seek(0);playing=true;$('play').classList.toggle('pause',true);$('play').textContent='Pause';advance()};
$('line').oninput=e=>{stop();seek(+e.target.value)};$('first').onclick=()=>{stop();seek(0)};$('back').onclick=()=>step(-1);$('next').onclick=()=>step(1);
function load(n,initial=false){
 stop();replayIndex=n;useEdition(games[n][3]);let [name,seed,f]=games[n];frames=f;$('line').max=f.length-1;
 // Rebuild hit reports and the contents of each hex for archived recordings.
 if(typeof ChimeraMatch!=='undefined'&&!floorParts.has(f.at(-1))){
   new ChimeraMatch().replay(games[n],f.length-1)
 }
 $('seed').textContent=edition?fieldTitle()+' · '+edition.drafts+' drafts':valleyTypes[familyOf(games[n][3])]+' · Valley '+games[n][3];
 $('ticks').replaceChildren();
 for(let j=1;j<=frames.at(-1)[0];j++){
  let b=document.createElement('button');b.textContent=j;b.title='Round '+j;b.onclick=()=>{stop();seek(frames.findIndex(q=>q[0]===j))};$('ticks').append(b)
 }
 seek(initial?Math.max(0,frames.findIndex(q=>q[0]===5&&q[1]===13)):0)
}
games.forEach(([name],j)=>$('game').add(new Option(name,j)));
$('game').onchange=e=>load(+e.target.value);
load(0,true);
