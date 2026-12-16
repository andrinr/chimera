'use strict';
const unitNums=names.map((_,i)=>i).slice(1),gearNums=parts.map((_,i)=>i).slice(1);
const forces=m=>['Fire','Nature','Stone','Wind'].filter((_,i)=>m&(1<<i)).join(' + ')||'Common';
const flank=j=>KIT.side.includes(j);
const allowed=(t,j,mask)=>t>0&&(flank(j)?KIT.stations[t]&&!KIT.side.some(n=>mask&(1<<n)):gearNums.filter(n=>!flank(n)&&(mask&(1<<n))).length<KIT.stats[t][2])&&!(REPLAY[6][j-1]&~REPLAY[5][t-1]);
const fitLabel=(v,unit)=>forces(REPLAY[unit?5:6][v-1]);
const choices=$('choices'), form=$('setupMatch'), fieldRound=()=>frames[pos][0];
let human=0,source=-1,sourceAt=0,history=[],undo=[],paused=false,watch=false,baseline=null;
const opt=(a,label,pick)=>a.map(x=>'<option value="'+x+'" '+(String(x)===String(pick)?'selected':'')+'>'+label(x)+'</option>').join('');
const select=(id,label,items)=>'<label>'+label+'<select id="'+id+'">'+items+'</select></label>';
const primary=label=>'<button id="commit" class="major">'+label+'</button>';
const symbols={
 Fire:'M12 2C13 8 5 9 5 15a7 7 0 0 0 14 0c0-4-2-7-4-8l-1 4zM12 14q-5 6 0 8 5-2 0-8',
 Nature:'M4 17C2 6 13 6 21 3c0 11-3 19-15 16M3 22l12-12',
 Stone:'M2 9l5-6h10l5 6-10 12zM2 9h20M8 9l4 12 4-12-4-6z',
 Wind:'M3 8h11a3 3 0 1 0-3-3M2 12h17a2 2 0 1 0-2-2M4 16h10a3 3 0 1 1-3 3',
 Common:'M12 2l9 5v10l-9 5-9-5V7zM7 12h10m-5-5v10',
 Attack:'M3 21l6-6m-5-4 9 9m-6-7L17 3h4v4L11 17',
 Vitality:'M12 21 3 12C-2 5 7 0 12 7c5-7 14-2 9 5z',
 Top:'M4 20v-7h16v7zM12 2v8m-4-4 4 4 4-4',
 Side:'M14 4h7v16h-7zM2 12h9m-4-4 4 4-4 4',
 Hatch:'M5 14C5 5 12-2 16 6c9 15-7 20-11 8zM5 13l5-3 4 4 5-3',
 Grow:'M5 21V14m7 7V10m7 11V6M4 9l7-6h-5m5 0v5',
 Share:'M5 9a3 3 0 1 0 0 6 3 3 0 1 0 0-6M8 11l8-5m-8 7 8 5M19 2a3 3 0 1 0 0 6 3 3 0 1 0 0-6m0 14a3 3 0 1 0 0 6 3 3 0 1 0 0-6',
 Copy:'M3 3h12v5H8v7H3zM8 8h13v13H8z',Ride:'M3 15l5-5 4 4 4-4 5 5v5H3zM12 2v7M8 5l4-3 4 3',
 Heavy:'M4 7h16l2 14H2zM9 7a3 3 0 1 1 6 0',Lock:'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3M12 14v3',
 Shift:'M3 7h17l-4-4m4 4-4 4M3 17h11l-4-4m4 4-4 4',
 Return:'M4 11a8 8 0 1 1 2 7M4 5v6h6',Salvage:'M4 3v12a8 6 0 0 0 16 0V3h-5v12a3 2 0 0 1-6 0V3z',
 Sockets:'M2 7h5v10H2zM10 7h4v10h-4zM17 7h5v10h-5z',
 Ready:'M2 12Q12-3 22 12 12 27 2 12zM12 9a3 3 0 1 0 0 6 3 3 0 1 0 0-6',
 Heal:'M9 3h6v6h6v6h-6v6H9v-6H3V9h6z',Step:'M4 5l7 7-7 7m9-14 7 7-7 7',
 Pull:'M2 12h20M6 8l4 4-4 4m12-8-4 4 4 4',Seal:'M12 2l9 5v10l-9 5-9-5V7zM8 12h8m-4-4v8'
};
const glyph=k=>typeof printIcons!=='undefined'&&printIcons[k]?'<svg class="glyph '+k+'" aria-hidden="true" viewBox="0 0 24 24" style="fill:currentColor;stroke:none"><path fill-rule="evenodd" d="'+printIcons[k]+'"/></svg>':'<svg class="glyph '+k+'" aria-hidden="true" viewBox="0 0 24 24"><path d="'+symbols[k]+'"/></svg>';
const powers=['','Hatch','Grow','Share','Copy','Ride','Heavy','Lock','Shift','Return','Salvage','Sockets','Ready','Heal','Step','Pull','Seal'];
const forceIcons=(k,unit)=>'<span class="forceLine">'+fitLabel(k,unit).split(' + ').map(f=>'<span>'+glyph(f)+f+'</span>').join('')+'</span>';
const partText=k=>edition?Keywords.card(k,false,edition?.drafts===3):'<span>'+KIT.effects[k]+'</span>';
function meters(a,h){
 return '<span class="meters">'+[['Attack',a,7],['Vitality',h,8]].map(([key,value,max])=>
  '<span class="meter">'+glyph(key)+key+'<span class="track" aria-hidden="true">'+Array.from({length:Math.max(value,max)},(_,i)=>'<i'+(i<value?' class="on"':'')+'></i>').join('')+'</span><b>'+value+'</b></span>').join('')+'</span>'
}
function describe(t){
 const [a,h]=edition?.stats[t]||KIT.stats[t],n=KIT.stats[t][2];
 return meters(a,h)+'<span class="mounts">'+glyph('Top')+n+' top '+glyph('Side')+(KIT.stations[t]?1:0)+' side</span>'+powerText(t)
}
function powerText(t){
 if(edition&&t)return Keywords.card(t,true,edition?.drafts===3);
 const act=ability(t).startsWith('Act');
 return '<span class="power">'+(t?glyph(powers[t]):'')+'<span><strong>'+(act?'Act':'Trait')+' · '+(powers[t]||'Hatchling')+'</strong> '+ability(t).replace(/^Act • /,'')+'</span></span>'
}
const fullExplain=$('explain').innerHTML;
const chosenSet=()=>layouts.find(s=>s.key===+$('format').value);
function formatHelp(n){
 const v=KIT.editions.find(v=>v.key===+$('format').value),s=chosenSet();
 $('explain').innerHTML=v?'<b>'+v.name+' · '+v.health+' Nexus health</b><br>'+v.drafts+' drafts, then one reserve per player. Board 0 is the original layout.':fullExplain;
 $('gameSeed').max=s?s.total-1:valleyLimit-1;
 $('seedLabel').textContent=s?'Board number':'Valley number';
 $('gameSeed').value=s?(Boards.valid(s,n)?n:0):Number.isInteger(n)&&n>=0&&n<valleyLimit?n:pickValley(4);
 $('gameSeed').oninput=()=>{
   const id=+$('gameSeed').value;
   $('designLink').href=s?'index.html?format='+s.name.toLowerCase()+'&board='+(Boards.valid(s,id)?id:0)+'#setup':'Collection.html?valley='+id+'#valley';
   $('designLink').textContent=s?'Design a board ↗':'Design a valley ↗';
 };
 $('gameSeed').oninput()
}
$('format').onchange=()=>formatHelp(+$('format').value===edition?.key?boardNumber:null);
function newMatch(key){stop();$('format').value=Number.isInteger(key)?'0':String(edition?.key||0);formatHelp(edition&&!Number.isInteger(key)?boardNumber:key);form.showModal()}
$('newGame').onclick=newMatch;
function cancelSetup(){form.close();if(liveMatch){refreshPlay();draw()}}
$('cancelMatch').onclick=cancelSetup;form.oncancel=e=>{e.preventDefault();cancelSetup()};
$('startForm').onsubmit=e=>{
 e.preventDefault();stop();form.close();source=-1;sourceAt=0;baseline=null;
 human=+$('side').value;
 liveMatch=new ChimeraMatch();
 const spec=chosenSet(),id=+$('gameSeed').value,seed=spec?Boards.encoded(spec,id):id,style=+$('style').value,botSeed=(+$('format').value?Math.floor(Math.random()*100000):seed)*16+style*(human?1:4);
 useEdition(seed);liveMatch.liveRules();frames=[liveMatch.start(botSeed,seed)];liveMatch.title=(edition?fieldTitle():'Seed '+seed)+' · '+$('style').selectedOptions[0].textContent;
 beginPlay(0)
};
function decisionPoint(side){
 if(!frames[pos][13])return pos;
 for(let j=pos;j>0;j--){
  let f=frames[j],id=f[2];
  if(id>=0&&f[14][id][1]===side||f[1]===20&&f[0]<=draftLimit())return j-1
 }
 return 0
}
function takeOver(side){
 stop();
 if(!liveMatch){
  source=+$('game').value;baseline=games[source][2];sourceAt=decisionPoint(side);
  let engine=new ChimeraMatch();
  engine.replay(games[source],sourceAt);
  liveMatch=engine;liveMatch.title=(edition?fieldTitle():'Seed '+games[source][1])+' · from event '+(sourceAt+1);
  frames=baseline.slice(0,sourceAt+1);
  human=side;beginPlay(sourceAt);
 }else{
  let index=decisionPoint(side);
  if(index<sourceAt){let chosenGame=source;exitMatch(index);$('game').value=chosenGame;takeOver(side);return}
  if(!history[index])return;
  human=side;orientSeat();undo=undo.filter(q=>q<index);resumeAt(index)
 }
}
$('north').onclick=()=>takeOver(0);$('south').onclick=()=>takeOver(1);
function controls(){
 const live=!!liveMatch;
 document.body.classList.toggle('playing',live);document.querySelector('aside').scrollTop=0;
 $('library').hidden=live;$('finishLine').hidden=!live;
 for(let id of ['matchInfo','choices','undoTurn','original'])$(id).hidden=!live;
 $('original').textContent=source<0?'Replays':'Original replay';
 $('play').disabled=false;$('play').textContent=live?'Auto play':'Play';
 $('first').title=live?'Review opening':'Restart';
}
function exitMatch(n){
 stop();let s=source<0?(edition?.key===400001?5:edition?.key===400002?6:0):source;
 liveMatch=null;watch=paused=false;history=[];undo=[];pads.clear();tapBoard=null;
 orientSeat();controls();$('game').value=s;load(s);seek(n??0)
}
$('original').onclick=()=>exitMatch(source<0?0:sourceAt);
function beginPlay(i){
 liveMatch.liveRules();
 orientSeat();
 undo=[];history=[];history[i]=liveMatch.snapshot();watch=paused=false;controls();
 pos=i;timeline();seek(i)
}
function resumeAt(i){
 stop();watch=paused=false;liveMatch.restore(history[i]);frames=frames.slice(0,i+1);history.length=i+1;
 timeline();seek(i)
}
$('undoTurn').onclick=()=>{if(undo.length){resumeAt(undo.pop())}};
function timeline(){
 $('line').max=frames.length-1;
 $('ticks').replaceChildren();
 let r=-1;
 frames.forEach((f,i)=>{
  if(f[0]===r)return;r=f[0];
  let b=document.createElement('button');b.textContent=r||'·';b.title=r?'Round '+r:'Setup';b.onclick=()=>{stop();watch=false;seek(i)};$('ticks').append(b);
 })
}
function push(f){
 if(!f){refreshPlay();draw();return}
 frames.push(f);history[frames.length-1]=liveMatch.snapshot();timeline();seek(frames.length-1,true)
}
function decision(act){
 if(!liveMatch||pos!==frames.length-1)return;
 stop();watch=paused=false;undo.push(pos);
 let changed=act();push(changed?liveMatch.frame():null)
}
function simulateAhead(){
 if(!liveMatch||pos!==frames.length-1||frames[pos][13])return;
 stop();watch=false;paused=false;
 let stopAfter=fieldRound()+30;
 while(liveMatch.state().phase!==4&&frames.at(-1)[0]<stopAfter){
  let f=liveMatch.auto();if(!f)continue;
  frames.push(f);history[frames.length-1]=liveMatch.snapshot();
  if(f[1]===22&&f[0]>draftLimit()&&!f[14].some(alive)&&[0,1].every(i=>f[11+i]>=1))break;
 }
 paused=liveMatch.state().phase!==4;
 timeline();seek(frames.length-1);
}
$('finishLine').onclick=simulateAhead;
function advanceBot(){
 if(!liveMatch||pos!==frames.length-1)return;
 let next=liveMatch.auto();
 if(next&&next[1]===22&&next[0]>draftLimit()&&!next[14].some(alive)&&[0,1].every(j=>next[11+j]>=1))paused=true;
 if(next&&next[1]===22&&next[0]%25===0)paused=true;
 push(next)
}
const oldPlay=$('play').onclick;
$('play').onclick=()=>{
 if(!liveMatch){oldPlay();return}
 if(pos!==frames.length-1){resumeAt(frames.length-1);return}
 if(frames[pos][13])return;
 stop();if(watch&&!paused){watch=false;paused=true}else{paused=false;watch=true}
 refreshPlay();draw()
};
$('first').onclick=()=>{stop();watch=false;seek(0)};
const autoControl=()=>'<div class="aux"><button id="hint">Let AI choose this turn</button></div>';
function wireExtras(){
 if($('hint'))$('hint').onclick=()=>decision(()=>!!liveMatch.auto());

 if(baseline){
  let ref=baseline.filter(f=>f[0]<=fieldRound()).at(-1);
  const p=document.createElement('p');p.id='compareLine';
  let end=ref[13]?'ended in round '+ref[0]:'end of round '+ref[0];
  p.textContent='Original · '+end+' · North '+Math.max(0,ref[5])+' / South '+Math.max(0,ref[6]);
  choices.append(p)
 }
}
// The dropdowns own the legal choices. Render the same choices as selectable illustrated cards.
function portrait(key,owner=human){
 if(key>0&&key<=16&&owner===1)return 'art/glaze/south/card'+key+'.png?v=23';
 const shared=KIT.editions.some(s=>key<=16?s.creatures.includes(key):s.upgrades.includes(key-16));
 return 'art/'+(shared?'glaze/':'')+'card'+key+'.png?v=23'
}
function draftCards(id,unit){
 const field=$(id);if(!field)return;
 const option=field.selectedOptions[0],n=+field.value;
 const name=k=>unit?names[k]:parts[k]+(KIT.shared.includes(k)&&!parts[k].includes('★')?' ★':''),image=k=>portrait(unit?k:k+16);
 const label=k=>unit?fitLabel(k,true):(flank(k)?'Side':'Top')+' · '+fitLabel(k,false);
 const opener=document.createElement('button');
 opener.className='pick';opener.type='button';opener.setAttribute('aria-haspopup','dialog');
 opener.innerHTML='<img alt="" src="'+image(n)+'"><span><small>'+(unit?'Creature':'Upgrade')+'</small><b>'+name(n)+'</b>'+label(n)+(option.textContent.includes('store')?' · store':'')+'</span>Change ›';
 field.parentElement.hidden=true;field.parentElement.after(opener);
 opener.onclick=()=>{
   const picker=$('picker'),cards=$('cards');cards.replaceChildren();
   $('pickerTitle').textContent='Choose '+(unit?'a creature':'an upgrade');
   for(const o of field.options){
      const k=+o.value,card=document.createElement('button');
      card.setAttribute('aria-pressed',String(o.selected));
      const mount=flank(k)?'Side':'Top';
      card.innerHTML='<span class="art"><img alt="" src="'+image(k)+'">'+(o.selected?'<strong aria-hidden="true">✓</strong>':'')+'</span><b>'+name(k)+'</b>'+forceIcons(k,unit)+(unit?describe(k):'<span class="mounts">'+glyph(mount)+mount+' mount</span>'+partText(k))+(o.textContent.includes('store')?'<strong>Keep in supply</strong>':'');
      card.onclick=()=>{picker.close();field.value=o.value;field.dispatchEvent(new Event('change'));choices.querySelectorAll('.pick')[unit?0:1]?.focus({preventScroll:true})};
      cards.append(card);
   }
   picker.showModal();picker.scrollTop=0
 };
}
const terrainKey={
 Seal:['S','#f6c267'],Spark:['ϟ','#f6c267'],Spring:['+','#f6c267'],
 Water:['≈','#d4e5ee'],Mountain:['▲','#cbd1d8'],Entry:['IN','#93cfcc'],
 Nexus:['♜','#b3d5ed'],Plain:['','#f4f5f6'],Spent:['·','#e8e3d6']
};
const marker=([mark,bg])=>'<i class="mark" aria-hidden="true" style="--swatch:'+bg+(bg==="#125989"?";color:white":"")+'">'+mark+'</i>';
const keyItem=(mark,k,desc)=>'<div class="keyItem"><b>'+marker(mark)+k+'</b>'+desc+'</div>';
$('turnKey').innerHTML=Keywords.turnKey();
$('tileKey').innerHTML=Object.entries(terrainKey).map(([k,mark])=>keyItem(mark,k,tileText[k])).join('');
$('moveKey').innerHTML=[
 ['○','#f9fdff','White ring','Move here, then choose Skip action. There are no other actions from this hex.'],
 ['●','#125989','Blue dot','Move here, then choose an action or skip it.'],
 ['✓','#bcaefb','Violet','Your active creature or selected destination. A seal always carries an S when empty.'],
 ['⚔','#fed7cf','Battle target','Tap a marked enemy to preview a battle. Being adjacent never starts a fight.'],
 ['−2','#fed7cf','Damage','Damage taken before saves and healing. When return hits differ, your creature shows the range until you choose a target.'],
 ['↺','#e0eefb','Dropped parts','A fallen creature leaves its remaining parts here. A sacrificed part is discarded. Salvage takes an action.'],
 ['ϟ','#e6f1fe','Extra movement','Dash or Burrow uses your action. Check the cost before confirming.']
].map(([symbol,bg,title,desc])=>keyItem([symbol,bg],title,desc)).join('');
$('keyStrip').insertAdjacentHTML('afterbegin',Object.entries(terrainKey).slice(0,5).map(([k,mark])=>'<span>'+marker(mark)+k+'</span>').join(''));
$('openKey').onclick=()=>{$('tableKey').innerHTML=Keywords.key(edition?.drafts!==3);if(!liveMatch)stop();else clearTimeout(autoTimer);$('legend').showModal();$('legend').scrollTop=0};
$('legend').onclose=()=>{if(liveMatch&&pos===frames.length-1&&!paused&&!frames[pos][13]){
 const st=liveMatch.state();
 if(!$('response0')&&(watch||st.phase===3||st.phase===2&&st.side!==human||st.phase===0&&!$('pickBody')))refreshPlay()
}};
$('closeKey').onclick=()=>$('legend').close();
$('dismiss').onclick=()=>$('picker').close();
$('randomBoard').onclick=()=>formatHelp(Math.floor(Math.random()*(+$('gameSeed').max+1)));
$('guideButton').onclick=()=>$('guideBack').click();
document.addEventListener('keydown',e=>{
 if(document.querySelector('dialog[open]')||e.altKey||e.metaKey||e.ctrlKey||e.target.closest('input,select,textarea,summary,[contenteditable]'))return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
 if(e.code==='Space'&&!e.target.closest('button')){e.preventDefault();$('play').click()}
});
function draftMenu(st,t=0,m=0,cell=-1,fit=''){
 const r=fieldRound()+1,lead=(r+1)%2,rescue=r>draftLimit(),u=frames[pos][14];
 let [first,firstGear,picked,stock,id,fresh,p]=liveMatch.draft(human,t,m,cell);
 if(id===undefined)return false;
 let computerFirst=lead!==human,other=rescue?null:computerFirst?first:null;
 let pool=unitNums.filter(j=>!(st.used&(1<<j))&&j!==other);
 // A reserve chosen by the leader is already unavailable to the second seat.
 if(rescue&&computerFirst&&id>u.length)pool=pool.filter(j=>liveMatch.draft(human,j)[5]===j);
 if(!pool.includes(fresh)){fresh=liveMatch.draft(human,0)[5];if(!pool.includes(fresh))pool.unshift(fresh)}
 const adults=u.map((v,k)=>[k,v[0],v[4]]).filter(([k])=>alive(u[k])&&u[k][1]===human&&u[k][0]);
 adults.unshift([id,fresh,0]);
 function route(v,j,mask){
  if(allowed(v,j,mask))return 'natural';
  if(st.grafts[human]||v===fresh||flank(j)||gearNums.filter(n=>!flank(n)&&(mask&(1<<n))).length>=KIT.stats[v][2])return '';
  const missing=REPLAY[6][j-1]&~REPLAY[5][v-1];
  return missing&&!(missing&(missing-1))&&(missing&REPLAY[5][fresh-1])?'graft':''
 }
 const fits=j=>adults.some(([,v,mask])=>route(v,j,mask));
 const market=gearNums.filter(j=>!(st.taken&(1<<j))&&(computerFirst||j!==firstGear));
 const nextGear=market.find(j=>(stock&~st.stock[human])&(1<<j));
 if(!rescue&&(!m||m!==nextGear)){
  let fallback=market.find(fits)||market[0];
  if(nextGear!==fallback)return draftMenu(st,fresh,fallback,cell);
 }
 let placements=table.map((q,k)=>k).filter(k=>inField(k)&&table[k][3]===(human?7:1)&&!u.some(v=>alive(v)&&v[2]===k));
 const overflow=!placements.length;
 if(overflow)placements=table.map((_,k)=>k).filter(k=>inField(k)&&liveMatch.draft(human,fresh,nextGear,k)[6]===k);
 if(!placements.includes(p))placements.push(p);
 const combos=[];
 for(let j of gearNums.filter(n=>stock&(1<<n)).sort((a,b)=>+(b===nextGear)-+(a===nextGear))){
  for(let [host,v,mask] of adults)if(route(v,j,mask))combos.push([host,j,v,route(v,j,mask)])
 }
 combos.sort((a,b)=>Number(b[1]===nextGear)-Number(a[1]===nextGear)||Number(a[3]==='graft')-Number(b[3]==='graft'));
 const items=combos.map(([host,j])=>host+'-'+j);items.push('hold');
 if(!items.includes(fit))fit=items[0];
 const label=val=>{let c=combos.find(([h,j])=>h+'-'+j===val);return c?(c[3]==='graft'?'Graft · ':'')+parts[c[1]]+' → '+names[c[2]]+(c[1]===nextGear?'':' (saved)') : 'Keep all in supply'};
 const sel=combos.find(([host,j])=>host+'-'+j===fit);
 const message=sel?.[3]==='graft'?names[fresh]+' lends '+missingForce(sel[2],sel[1])+' to '+names[sel[2]]+'. This spends your only sleeve.':'';
 const placed=placements.includes(cell)&&cell===p;
 trackRound(placed);
 pads.clear();
 for(const k of placements)pads.set(k,{label:hex(k),entry:true,selected:placed&&k===p});
 chosen=-1;
 const prompt=overflow?'Entry row full. Choose a highlighted tile nearest your Nexus.':'Choose an outlined entry tile on the board.';
 const where=placed?'Selected '+hex(p)+' · '+landAt(frames[pos][15],p):prompt;
 const slot='<div class="entryChoice"><small>Deploy on the board</small><p role="status">'+where+'</p><div id="entryKeys">'+placements.map(k=>'<button type="button" data-cell="'+k+'" aria-label="Select '+hex(k)+' for deployment" aria-pressed="'+(placed&&k===p)+'">'+hex(k)+'</button>').join('')+'</div></div>';
 const supply=gearNums.filter(j=>stock&(1<<j)&&j!==sel?.[1]).map(j=>parts[j]).join(', ');
 const equip=rescue?'':select('attach','Equip or save',opt(items,label,fit))+
   '<p class="fitHelp">'+(combos.length>1?'Attach one upgrade to a compatible ally.':combos.length?'':'No compatible mount is free.')+(supply?' You’ll keep <b>'+supply+'</b> in supply.':'')+'</p>'+
   (sel?.[3]==='graft'?'<p>'+message+'</p>':'');
 choices.innerHTML='<small>Round '+r+' · '+teams[lead]+' leads</small><h2>'+(rescue?'Call a reserve':'Draft & deploy')+'</h2>'+
  select('pickBody','Creature',opt(pool,j=>names[j]+' · '+fitLabel(j,true),fresh))+'<details><summary>Stats &amp; ability</summary>'+describe(fresh)+'<p>'+KIT.tales[fresh]+'</p></details>'+
  (rescue?'<p>Reserve only. No draft or free fit. You can still salvage.</p>':select('pickGear','Upgrade',opt(market,j=>(flank(j)?'Side · ':'Top · ')+parts[j]+(fits(j)?'':' · store'),nextGear))+partText(nextGear))+
  equip+slot+primary(placed?'Deploy '+names[fresh]+' · '+hex(p):'Select a tile to deploy')+autoControl();
 $('round').textContent='Round '+r;
 $('fallback').textContent=placed?hex(p)+' selected · Confirm deployment or tap another highlighted tile.':prompt;
 $('pickBody').onchange=e=>draftMenu(st,+e.target.value,nextGear,cell,fit==='hold'?fit:'');
 if(!rescue){$('pickGear').onchange=e=>draftMenu(st,fresh,+e.target.value,cell,fit==='hold'?fit:'');$('attach').onchange=e=>draftMenu(st,fresh,nextGear,cell,e.target.value)}
 if(!rescue&&combos.length<2){
   const field=$('attach');
   field.parentElement.hidden=true;
   if(combos.length){
     const group=document.createElement('div');
     group.className='equipChoice';group.setAttribute('role','group');group.setAttribute('aria-label','Equip or save');
     for(const o of field.options){
       const b=document.createElement('button');b.type='button';
       b.textContent=o.value==='hold'?'Save for later':(sel?.[3]==='graft'||combos[0][3]==='graft'?'':'Equip ')+o.textContent;
       b.setAttribute('aria-pressed',String(o.selected));
       b.onclick=()=>{field.value=o.value;field.dispatchEvent(new Event('change'));choices.querySelector('.equipChoice [aria-pressed=true]')?.focus({preventScroll:true})};
       group.append(b)
     }
     field.parentElement.after(group)
   }
 }
 const changePlace=k=>{
   draftMenu(st,fresh,nextGear,k,fit);
   const panel=document.querySelector('aside');
   if(panel.clientHeight<panel.scrollHeight&&panel.getBoundingClientRect().left>0){
     const diff=$('commit').getBoundingClientRect().bottom-panel.getBoundingClientRect().bottom+15;
     if(diff>0)panel.scrollTop+=diff
   }
 };
 for(const b of $('entryKeys').children)b.onclick=()=>{changePlace(+b.dataset.cell);$('entryKeys').querySelector('[aria-pressed=true]').focus({preventScroll:true})};
 tapBoard=(_,k)=>{if(!placements.includes(k))return false;changePlace(k);return true};
 $('commit').disabled=!placed;
 $('commit').onclick=()=>placed&&decision(()=>{let [host,j]=fit==='hold'||rescue?[-1,0]:fit.split('-').map(Number);return liveMatch.api.roundStart(human,fresh,nextGear||0,p,host,j,0)});
 draftCards('pickBody',true);draftCards('pickGear',false);
 if(sel&&!rescue){
   // Preview a copy. The actual fit is still committed with deployment.
   const [host,j,type,fitType]=sel;
   const model=host===id?[type,human,p,1,0,1,0,1,0,-1,0,0,0]:u[host].slice();
   model[4]|=1<<j;
   if(fitType==='graft')model[8]|=1<<j;
   const src=Figures.src(model),alt=names[type]+' with '+parts[j];
   if(host===id)choices.querySelector('.pick img').src=src;
   choices.querySelector('details').insertAdjacentHTML('beforeend','<figure class="fitting"><img src="'+src+'" alt="'+alt+'"><figcaption>Fit preview · '+alt+'</figcaption></figure>')
 }
 wireExtras();draw();return true
}
// Predict with the same resolver used on confirmation. A changed reaction
// invalidates later answers (e.g. a fallen defender opens another Kite tile).
function forecast(cmd,answers=[]){
 const view=liveMatch.step(cmd,human,answers);
 const f=frames[pos],after=view.frame,u=f[14],next=after[14];
 const who=i=>names[(u[i]||next[i])[0]],delta=[],costs=[];
 const action=after[2],side=u[action]?.[1];
 if(cmd&&after[1]===1&&u[action][0]===14){
  const wasSeal=landAt(f[15],u[action][2])==='Seal',atSeal=landAt(f[15],liveMatch.actions(action)[cmd[1]].dest)==='Seal';
  if(f[7+side]-Number(wasSeal)+Number(atSeal)===0)delta.push('No seal at impact · strike limited to 1')
 }
 if(edition&&((after[1]>=3&&after[1]<=12)||after[1]===15))costs.push('Act · 1 spark');
 if(action>=0&&after[1]===13&&u[action][4]&(1<<19)&&!u[action][11]&&next[action][11])costs.push('Twin Heads · 1 spark');
 for(let k=0;k<4;k++)if((after[15][5]^f[15][5])&(1<<k))delta.push(k<2?'Spark pickup · +1 spark':'Spring used · Heal 2');
 if(!edition&&after[1]===6)costs.push('Ready · 1 spark');
 if(!edition&&after[1]===7&&after[3]===action)costs.push('Self-heal · 1 spark');
 if(after[1]===15)delta.push('Mirror Scales cancels the action · 1 spark');
 if(after[1]===1&&after[7+side]===0&&u[action][0]!==14)delta.push('No seal held · strike limited to 1');
 for(const i of [human,1-human]){
  for(const [index,key] of [[5,'Nexus'],[7,'seals'],[9,'sparks']]){
   const a=f[index+i],b=Math.max(0,after[index+i]);
   if(a!==b)delta.push(teams[i]+' '+key+' '+a+' → '+b)
  }
 }
 for(const [i,a] of u.entries()){
  const b=next[i],events=[];
  if(!a[3]&&b[3])events.push('returns spent at '+hex(b[2]));
  if(a[3]&&!b[3]){
    const dropped=a[4]&(view.loot[b[2]]||0),lost=a[4]&~dropped;
    if(lost)events.push('sacrifices '+namesOf(lost));
    events.push('falls'+(dropped?' · drops '+namesOf(dropped)+' on '+hex(b[2]):''));
  }
  if(a[3]!==b[3])events.push('Vitality '+a[3]+' → '+b[3]);
  if(b[3]&&a[2]!==b[2])events.push(b[2]<0?'rides':hex(b[2]));
  if(b[3]&&a[4]&~b[4])events.push('sacrifices '+namesOf(a[4]&~b[4]));
  if(b[4]&~a[4]){
    const gained=b[4]&~a[4];
    events.push('fits '+namesOf(gained));
    if(view.used&gained)events.push('already used this round');
  }
  if(b[10]&~a[10])events.push('locked · '+namesOf(b[10]&~a[10]));
  if(!a[6]&&b[6])events.push('poisoned');
  if(!a[5]&&b[5]||i===action&&b[5]&&b[3])events.push('ready');
  if(events.length)delta.push(who(i)+' · '+events.join(' · '));
 }
 const titles=['','Save','Guard','Mirror Scales','Twin Heads','Kite · Shift','Cairn · Shift','Echo Bell · Shift'];
 const react=view.prompts.map((p,k)=>{
   const title=titles[p.kind]+(p.kind<5?' · '+who(p.unit):'');
   const describe=v=>{
     if(v<0)return ['','Let '+who(p.unit)+' fall','Take the hit','Allow the action','Skip extra hit','Stay in place','Leave allies in place','Keep the bell'][p.kind];
     switch(p.kind){
      case 1:return 'Save '+(v===10?2:1)+' · sacrifice '+parts[v];
      case 2:return who(v)+' takes the hit';
      case 3:return 'Cancel · 1 spark';
      case 4:return 'Deal 1 damage · 1 spark';
      case 5:return 'Step to '+hex(v)+' · '+landAt(f[15],v);
      case 6:return who(v)+' → '+hex(p.amount);
      case 7:return who(Math.floor(v/64))+' → '+hex(v%64)
     }
   };
   return '<div class="reaction">'+Keywords.icon(['','Save','Guard','Block','Hit','Shift','Shift','Shift'][p.kind])+select('response'+k,title,opt(p.options,describe,p.choice))+
    (p.kind===1?'<p>Hit leaves '+p.amount+' Vitality. '+(p.amount< -1?'Only Second Heart can save this creature.':'Discard one unlocked part or leave the equipment as salvage.')+'</p>':'')+'</div>'
 }).join('');
 const motion=['',edition?'Dash · 1 spark':'Dash · uses your action','Burrow · 1 spark'][view.route];
 if(motion)costs.unshift(motion);
 if(after[13])delta.push(Math.max(after[5],after[6])<=0?'Draw':teams[+(after[6]>after[5])]+' wins');
 const html=react+'<div class="outcome" aria-live="polite"><small>After this '+(action<0?'dusk':'turn')+'</small>'+
  costs.map(x=>'<strong>'+x+'</strong>').join('')+
  (delta.length?delta:['Hold position · spend this activation']).map(x=>'<div>'+x+'</div>').join('')+'</div>';
 const picks=view.prompts.map(p=>p.choice);
 return {html,view,bind(render){
   picks.forEach((_,k)=>$('response'+k).onchange=e=>{
     const scroll=document.querySelector('aside').scrollTop;
     render([...picks.slice(0,k),+e.target.value]);
     document.querySelector('aside').scrollTop=scroll;
     $('response'+k)?.focus({preventScroll:true})
   });
   $('commit').onclick=()=>decision(()=>liveMatch.step(cmd,human,picks,true))
 }}
}
function responseMenu(answers=[]){
 const prediction=forecast(null,answers),{prompts,frame}=prediction.view;
 if(!prompts.length)return false;
 if(frame[1]===13){
   const report=impacts.get(frame);
   incomingBattle={id:frame[2],battles:new Map([[frame[3],report]])}
 }
 const u=frames[pos][14],actor=u[frame[2]],target=u[frame[3]];
 const event=actor?names[actor[0]]+' '+({13:'battles',15:'targets',12:'swaps with',10:'locks',11:'pulls'}[frame[1]]||'targets')+' '+(target?names[target[0]]:'your team'):'Dusk damage';
 $('turnLine').querySelector('b').textContent='Your reaction · '+teams[human];
 document.body.classList.add('yourTurn');
 choices.innerHTML='<small>Your reaction · '+teams[human]+'</small><h2>'+event+'</h2><p>Choose your response. It uses no turn.</p>'+prediction.html+primary('Confirm response');
 $('fallback').textContent='Choose a response · '+event;
 prediction.bind(responseMenu);
 return true
}
let moveOptions=null,incomingBattle=null;
function moveMenu(id=-1,dest=-1,selected=-1,answers=[]){
 const u=frames[pos][14],ready=u.map((v,k)=>k).filter(k=>alive(u[k])&&u[k][1]===human&&u[k][5]);
 if(!ready.includes(id))id=ready[0];
 const a=u[id],start=a[2],plan=liveMatch.turnPlan(id,human);
 if(!plan.has(dest))dest=-1;
 const cell=plan.get(dest);
 const routeNames=['',edition?'Dash · 1 spark':'Dash','Burrow · 1 spark'];
 const route=routeNames[cell?.route]||'';
 const available=cell?[...cell.actions,...(cell.skip?[cell.skip]:[])]:[];
 // A normal move is only a proposed location. Never infer Pass, even if
 // nothing else is available. Dash and Burrow are actions in themselves.
 const selectedMove=cell?.travel||available.find(o=>o.index===selected);
 chosen=id;inspect();
 const stepName=!cell?'1 · Move or stay':route?'2 · '+route:'2 · Choose an action';
 $('turnLine').querySelector('b').textContent=names[a[0]]+' · '+stepName;
 const label=o=>{
  const j=o.target,b=u[j],enemy=b?names[b[0]]+' · '+hex(b[2]):'';
  const title=[route||'Skip action','Strike '+teams[1-human]+' Nexus','Salvage '+parts[o.aux]+' · '+hex(j),'Heal Nexus','Heal 1 · '+enemy,'Hatch at '+hex(j),j===id?'Ready 1 · Iri · 1 spark':'Ready 1 · '+enemy+' · 1 spark',j===id?'Heal 2 · Yarrow · 1 spark':'Heal 2 · '+enemy,'Ride '+enemy,'Fit '+parts[o.aux]+' on '+enemy,'Lock '+parts[o.aux]+' · '+enemy,'Pull '+enemy+' to '+hex(o.aux),'Swap with '+enemy,'Battle '+enemy,'Ferry '+enemy+' to '+hex(o.aux)][o.kind]||'Move'
  return edition&&o.kind>=3&&o.kind<=12&&!title.includes('spark')?title+' · 1 spark':title
 };
 pads.clear();
 if(!cell)for(const [k,p] of plan)pads.set(k,{action:p.actions.length>0,route:p.route});
 else pads.set(dest,{selected:true});
 const targetCell=o=>o.kind===1?(human?3:55):[2,5].includes(o.kind)?o.target:
  [4,6,7,8,9,10,11,12,13,14].includes(o.kind)?(o.target===id?dest:u[o.target]?.[2]):-1;
 if(selectedMove){
   const target=targetCell(selectedMove);
   if(target>=0&&target!==dest)pads.set(target,{target:true})
 }
 const prediction=selectedMove?forecast([id,selectedMove.index],answers):null;
 const battles=liveMatch.battles(id,human,cell,selectedMove,prediction?.view);
 moveOptions={id,ready,start,plan,dest,cell,route,selectedMove,label,battles};
 const moveLabel=k=>{
   const p=plan.get(k);
   return hex(k)+' · '+landAt(frames[pos][15],k)+(p.route?' · '+routeNames[p.route]+' · uses action':p.actions.length?' · action available':' · skip only')
 };
 const destination=cell?'':'<div class="moveControls"><button id="stay">Stay · '+hex(start)+'</button>'+
   '<select id="destination" aria-label="Move to a hex"><option value="-1" disabled selected>Move to…</option>'+
   opt([...plan.keys()].filter(k=>k!==start),moveLabel,-1)+'</select></div>';
 choices.innerHTML=(a[0]?'<img alt="" class="portrait" src="'+portrait(a[0])+'">':'')+'<small>Your turn · '+ready.length+' ready · '+hex(start)+'</small><h2>'+names[a[0]]+'</h2>'+
  select('actorPick','Ready creature',opt(ready,k=>names[u[k][0]]+' · '+hex(u[k][2])+' · '+u[k][7]+' / '+u[k][3],id))+
  meters(a[7],a[3])+powerText(a[0])+'<p>'+(a[0]===12?(a[12]?' Eye closed.':' Eye open.'):'')+(a[4]?' Fitted · '+namesOf(a[4])+'.':'')+toolStatus(a)+'</p>'+
  destination+(prediction?prediction.html+primary('Confirm · '+label(selectedMove)):'')+autoControl();
 $('actorPick').parentElement.hidden=true;
 $('actorPick').onchange=e=>moveMenu(+e.target.value);
 if(!cell){
  $('destination').onchange=e=>moveMenu(id,+e.target.value);
  $('stay').onclick=()=>moveMenu(id,start)
 }
 if(prediction)prediction.bind(next=>moveMenu(id,dest,selectedMove.index,next));
 $('fallback').textContent=stepName;
 tapBoard=(k,tile)=>{
  if(!cell){
   if(plan.has(tile)){moveMenu(id,tile);return true}
   if(ready.includes(k)){moveMenu(k);return true}
   return false
  }
  // The target of a follow-up can never silently move the active creature.
  if(!selectedMove){
   if(battles.has(k)){moveMenu(id,dest,battles.get(k).command.index);return true}
   const matches=cell.actions.filter(o=>targetCell(o)===tile);
   if(matches.length===1){moveMenu(id,dest,matches[0].index);return true}
   if(matches.length>1){
    for(const b of document.querySelectorAll('#actionButtons [data-command]'))
     b.classList.toggle('suggested',matches.some(o=>o.index===+b.dataset.command));
    $('actionHint').textContent='Choose an action for '+hex(tile)+' below.';
    return true
   }
  }
  return false
 };
 wireExtras();draw()
}
// Live play shows the next decision. Scrubbing always describes the visible event.
function trackRound(entry=false){
 const f=frames[pos],live=!!liveMatch&&pos===frames.length-1,st=live?liveMatch.state():null;
 const draft=live&&!f[13]&&st.phase===0,round=f[0]+Number(draft),early=round<=draftLimit();
 const ready=teams.map((_,i)=>f[14].filter(u=>alive(u)&&u[1]===i&&(draft||u[5])).length);
 const forMe=live&&!watch&&!paused&&!f[13];
 const actor=f[14][f[2]],deploy=entry||(!live&&f[1]===20&&(early||f[11]+f[12]>frames[Math.max(0,pos-1)][11]+frames[Math.max(0,pos-1)][12]));
 const phase=f[13]?(f[1]===22?3:2):live?(draft?+entry:st.phase):f[1]===22?3:f[1]===19||f[1]===20?+deploy:2;
 $('sheetLink').hidden=!edition;
 if(edition)$('sheetLink').href=edition.name+'-rules.html';
 $('roundLink').hidden=!edition;
 if(edition)$('roundLink').href='index.html?format='+edition.name.toLowerCase()+'&board='+boardNumber+'&round='+Math.max(1,round)+'#rounds';
 const labels=[early?'Draft':'Refresh',early?'Deploy':'Reserve','Take turns','Dusk'];
 const side=live?st.side:actor?.[1];
 const mine=forMe&&(draft||phase===2&&side===human);
 const who=j=>live&&!watch&&j===human?'You':teams[j];
 let line=f[13]?'Game over':!round?'Setup · North drafts first':phase===3?'Recover, then score seals':
  phase===2?(live?(mine?'Your turn':teams[side]+' to act'):teams[side]+' · '+names[actor?.[0]]) :
  (early?'Draft '+round+' of '+draftLimit()+' · '+teams[(round+1)%2]+' leads':deploy?'Reserve deployment':'Refresh and check reserves');
 if(live&&paused&&!f[13])line='Paused';
 if(live&&round)$('round').textContent='Round '+round;
 $('steps').innerHTML=labels.map((x,j)=>'<span '+(phase===j?'aria-current="step"':phase>j?'class="done"':'')+'><i>'+(phase>j&&!(j===1&&!early)?'✓':j+1)+'</i>'+x+'</span>').join('');
 if(phase===1&&live)line='Deploy · Confirm your tile';
 const order=live&&!watch?[human,1-human]:[0,1];
 $('turnLine').innerHTML='<b>'+line+'</b><span>'+(!round||f[13]?'':draft?'Ready before deployment · ':'Ready · ')+(!round||f[13]?'':order.map(j=>who(j)+' '+ready[j]).join(' / '))+'</span>';
 document.body.classList.toggle('yourTurn',mine);
 const teamsUI=$('score').querySelectorAll('.team');
 teamsUI.forEach((el,j)=>{
    const self=!!liveMatch&&j===human;
    el.classList.toggle('self',self);
    el.querySelector('small').textContent=(self?'You · ':'')+teams[j];
 });
}
function orientSeat(){
 document.body.dataset.seat=liveMatch?teams[human].toLowerCase():'replay';
}
function refreshPlay(){
 trackRound();

 pads.clear();moveOptions=incomingBattle=null;tapBoard=null;clearTimeout(autoTimer);
 $('fallback').textContent='';
 const reviewing=!!liveMatch&&pos!==frames.length-1;
 $('mode').textContent=liveMatch?(reviewing?'Review':watch?'Auto':'Solo'):'Replay';
 $('back').disabled=$('first').disabled=pos===0;
 $('next').disabled=pos===frames.length-1;
 $('play').disabled=!!liveMatch&&!reviewing&&!!frames[pos][13];
 $('play').classList.toggle('pause',liveMatch?watch&&!paused:playing);
 $('play').textContent=liveMatch?(reviewing?'Live':watch&&!paused?'Pause':'Auto play'):playing?'Pause':'Play';
 if(liveMatch){
    $('seed').textContent=edition?fieldTitle():'Valley '+valleyKey(frames[pos][15]);
    if(!reviewing)document.querySelector('aside').scrollTop=0
 }
 if(!liveMatch){
  $('north').hidden=$('south').hidden=false;$('north').textContent='Take over North';$('south').textContent='Take over South';
  if(frames[pos][13])$('fallback').textContent='Take over to retry that side’s last activation or draft.';
  return
 }
 const st=liveMatch.state(),f=frames[pos],past=pos!==frames.length-1;
 $('round').textContent=f[0]?'Round '+f[0]:'Setup';
 choices.innerHTML='';
 $('finishLine').disabled=past||!!f[13];
 $('north').hidden=!past&&!f[13]&&human===0;$('south').hidden=!past&&!f[13]&&human===1;
 $('north').textContent='Play North';$('south').textContent='Play South';
 $('undoTurn').disabled=!undo.length;
 $('matchInfo').innerHTML='<small>Your team · '+teams[human]+'</small><span>'+(st.reserves[human]?'Reserve used':'1 reserve')+' · '+(st.grafts[human]?'Sleeve used':'1 sleeve')+'</span>';
 if(edition&&!past&&!f[13]){
  const saved=liveMatch.api.carry(human),regular=edition.drafts===3?1:2;
  $('matchInfo').innerHTML+='<span>ϟ '+(st.phase===0?(regular+saved)+' this round · '+saved+' saved':f[9+human]+' available · '+(saved?saved+' saved if unused':'Refresh to '+regular))+'</span>'
 }
 if(past){
  choices.innerHTML='<h2>Reviewing event '+(pos+1)+'</h2><p>Play either side from here to replace the rest of this line. The saved simulation stays available.</p>'+primary('Return to live position');
  $('commit').onclick=()=>resumeAt(frames.length-1);
  return
 }
 if(f[13]){
  choices.innerHTML='<small>Final result</small><h2>'+$('who').textContent+'</h2><p>Round '+f[0]+' · '+(f[13]===3?'Empty board':f[13]===1?'Direct strike':'Seal scoring')+'</p>'+primary('Start another match');
  $('commit').onclick=newMatch;watch=false;
  if(baseline){const b=baseline.at(-1);choices.insertAdjacentHTML('beforeend','<p id="compareLine">Original · '+(Math.max(b[5],b[6])<=0?'Draw':teams[+(b[6]>b[5])]+' won')+' in round '+b[0]+'. Undo a choice to try another line.</p>')}
  return
 }
 if(paused||(!f[14].some(alive)&&f[0]>draftLimit()&&st.reserves.every(n=>n>=1)&&st.phase===0)){
  if(!f[14].some(alive)&&f[0]>draftLimit()&&st.reserves.every(n=>n>=1)){
   choices.innerHTML='<h2>Draw · empty field</h2><p>Both sides are out of creatures and reserves. No one can deal more damage.</p>'+primary('New game');
   $('play').disabled=$('finishLine').disabled=true;$('commit').onclick=newMatch;return
  }
  choices.innerHTML='<h2>Paused</h2><p>Resume manual play, change sides or let the computer continue. Simulate ahead pauses after 30 more rounds if neither side has won.</p>'+primary('Resume as '+teams[human]);
  $('commit').onclick=()=>{paused=watch=false;refreshPlay();draw()};return
 }
 if(!watch){
  if(st.phase===0&&draftMenu(st))return;
  if(st.phase===2&&st.side===human){moveMenu();return}
  if((st.phase===2||st.phase===3)&&responseMenu())return
 }
 const what=['Refreshing the field','',teams[st.side]+' is moving','Scoring seals'][st.phase];
 choices.innerHTML='<small>'+(watch?'Both sides on auto':'Computer turn')+'</small><h2>'+what+'…</h2>'+primary(watch?'Take back control':'Step now');
 $('commit').onclick=()=>{stop();if(watch){watch=false;refreshPlay();draw()}else advanceBot()};
 $('fallback').textContent=what+'…';
 autoTimer=setTimeout(advanceBot,(watch?1280:st.phase===2?1000:740)/+$('speed').value)
}
// Side lists use only the visible frame and collapse before they could cover the board.
let squadFrame,squadFocus;
showSquads=(units,margin)=>{
  const sides=$('squads');
  sides.hidden=margin<157;
  if(sides.hidden||(squadFrame===units&&squadFocus===chosen))return;
  squadFrame=units;squadFocus=chosen;
  for(const [side,list] of [$('tealList'),$('copperList')].entries()){
    list.replaceChildren();
    units.forEach((u,id)=>{
      if(!alive(u)||u[1]!==side)return;
      const b=document.createElement('button');
      b.className='member'+(u[5]?'':' spent');b.setAttribute('aria-pressed',String(chosen===id));
      b.title=names[u[0]]+' · '+hex(u[2])+' · '+(u[5]?'Ready':'Spent')+' · '+u[7]+' Attack · '+u[3]+' Vitality'+(u[4]?' · '+namesOf(u[4]):'');
      b.innerHTML=(u[0]?'<img alt="" src="'+Figures.src(u)+'">':'')+
        '<span><b>'+names[u[0]]+'</b><em>'+hex(u[2])+' · '+(u[5]?'Ready':'Spent')+'</em><span>'+u[7]+' ATK / '+u[3]+' VIT</span></span>';
      b.onclick=()=>{
        if(!liveMatch)stop();
        if($('actorPick')&&side===human&&u[5]){moveMenu(id);if(drawTactics)document.dispatchEvent(new Event('activeturn'));return}
        chosen=id;pickedTile=u[2];inspect();draw();
        if(drawTactics)document.dispatchEvent(new CustomEvent('pieceinfo',{detail:id}));
        $('fallback').textContent=b.title
      };
      list.append(b);
    })
  }
};
viewChange=refreshPlay;
const originalLoad=$('game').onchange;
$('game').onchange=e=>{originalLoad(e);refreshPlay()};
$('line').oninput=e=>{stop();watch=false;seek(+e.target.value)};
controls();refreshPlay();
// Keep original logs on disk for verification, and show current rules on the two starter boards.
function demo(seed,key){
 const bot=new ChimeraMatch();bot.liveRules();
 const log=[bot.start(seed,key)];
 while(!log.at(-1)[13])log.push(bot.auto());
 return log
}
for(const i of [5,6]){
 const g=games[i];g[2]=demo(g[1],g[3]);g[7]=4
}
const params=new URLSearchParams(location.search);
if(!params.has('match')&&!params.has('agent')&&!params.has('valley')&&!params.has('play')&&!params.has('board')){$('game').value=5;load(5);seek(1)}
if(params.has('match')){let k=+params.get('match');if(games[k]){$('game').value=k;load(k);seek(+params.get('at')||0)}}

if(params.has('agent')){
 const g=Number(params.get('agent')),i=agentOffset+g;
 if(Number.isInteger(g)&&AGENT_GAMES[g]){$('game').value=i;load(i);seek(+params.get('at')||0)}
}
const lesson=typeof PAIR_GAMES!=='undefined'?PAIR_GAMES[params.get('pair')]:null;
if(lesson?.record){const i=games.indexOf(lesson.record);$('game').value=i;load(i);seek(lesson.points[params.get('point')]?.at??1)}
const selectedLayout=Boards.spec(params.get('format')),requested=Number(params.get('board'));
if(Boards.valid(selectedLayout,requested)&&requested>0){
 // Play the requested layout using current rules.
 const key=Boards.encoded(selectedLayout,requested),seed=300000+requested;
 const log=demo(seed,key);
 const label=selectedLayout.name+' · Board '+requested,i=games.length;
 games.push([label,seed,log,key,null,null,null,4]);$('game').add(new Option(label,i));$('game').value=i;load(i);seek(+params.get('at')||0);
}
if(params.has('play')&&selectedLayout){newMatch(null);$('format').value=String(selectedLayout.key);formatHelp(requested)}
else if(params.has('play'))newMatch(params.has('valley')?Number(params.get('valley')):null);
else if(params.has('seat'))takeOver(params.get('seat')==='south'?1:0);
// Optional worked examples open on an editable preview, never an executed move.
if(params.has('try')&&liveMatch&&source>=0&&liveMatch.state().phase===2&&liveMatch.state().side===human){
 const cmd=games[source][4]?.[pos];
 if(cmd?.length===2){
  const [id,index]=cmd,o=liveMatch.actions(id)[index];
  if(o)moveMenu(id,o.dest,o.kind?index:-1);
 }
}

// Linked examples stop at the action picker with a legal move proposed.
if(moveOptions&&params.has('move')){
 const [from,to]=params.get('move').split('-');
 const id=moveOptions.ready.find(i=>hex(frames[pos][14][i][2])===from);
 const dest=table.findIndex(c=>c[2]===to);
 if(id!==undefined&&dest>=0&&liveMatch.actions(id).some(o=>o.dest===dest&&o.kind===13))moveMenu(id,dest)
}
