// Tactical board for matches and recorded frames. The resolver still owns every legal move.
(()=>{
 const root=document.body,board=$('flatBoard'),rail=document.querySelector('aside'),arena=document.querySelector('.arena');
 const transport=document.querySelector('.transport'),pan=$('pan'),zoomButton=$('enlarge');
 const panel=$('panels'),roster=$('roster'),layers=$('hexLayer'),actors=$('pieceLayer');
 const hpMax=u=>(edition?.stats[u[0]]||KIT.stats[u[0]]||[1,1])[1];
 const sideName=j=>liveMatch?j===human?'You':'CPU':teams[j];
 const color=j=>j?'#aa4725':'#026c65';
 const teamKey=j=>j?'south':'north';
 const active=()=>liveMatch&&pos===frames.length-1&&!frames[pos][13]&&!paused&&!watch;
 let mode='turn',extra=0,lastFrame,lastMenu,geometry='',inspectId=-1,readTile=-1;
 const large=()=>matchMedia('(min-width:761px), (orientation:landscape) and (min-width:610px) and (max-height:500px)').matches;
 function expand(on){
  root.classList.toggle('expanded',on);
  $('expandPanel').setAttribute('aria-expanded',String(on));
  $('expandPanel').textContent=on?'⌄':'⌃';$('expandPanel').setAttribute('aria-label',on?'Collapse controls':'Expand controls')
 }
 function openPage(page,reset=true){
  mode=page;root.dataset.page=page;
  panel.querySelectorAll('[data-page]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.page===page)));
  roster.hidden=page!=='units';
  if(reset)rail.scrollTop=0;
  if(page==='units')listUnits()
 }
 panel.onclick=e=>{
   const b=e.target.closest('button');if(!b)return;
   if(b.dataset.page)openPage(b.dataset.page);else expand(!root.classList.contains('expanded'))
 };
 function hpBar(u){
   const max=Math.max(u[3],hpMax(u));
   return '<span class="life" aria-hidden="true" style="--hp:'+100*u[3]/max+'%;--steps:'+max+'"></span>'
 }
 function unitInfo(u,id){
  const type=u[0],ready=u[5],title=names[type],p=Figures.src(u);
  return '<div class="unitInfo '+teamKey(u[1])+'">'+(type?'<img alt="" src="'+p+'">':'')+
    '<div><b>'+title+'</b><small>'+hex(u[2])+' · '+(ready?'Ready':'Spent')+'</small></div>'+
    '<div class="numbers"><span>'+glyph('Attack')+u[7]+' <em>ATK</em></span><span>'+glyph('Vitality')+u[3]+'/'+hpMax(u)+'</span>'+hpBar(u)+'</div></div>';
 }
 function listUnits(){
  const f=frames[pos],units=f[14],drops=floorParts.get(f)?.[readTile],sides=liveMatch?[human,1-human]:[0,1];
  roster.innerHTML=(readTile>=0?'<div class="tileNote"><b>'+hex(readTile)+' · '+landAt(f[15],readTile)+'</b> '+tileText[landAt(f[15],readTile)]+(drops?'<p><b>Dropped here · '+namesOf(drops)+'</b><br>Salvage one compatible part into a free socket as your action.</p>':'')+'</div>':'')+
   sides.map(j=>'<h3 style="color:'+color(j)+'">'+teams[j]+(liveMatch?' · '+sideName(j):'')+'</h3>'+
    (units.map((u,i)=>!alive(u)||u[1]!==j?'':'<div class="unitRow"><button data-unit="'+i+'" aria-expanded="'+(i===inspectId)+'">'+unitInfo(u,i)+'</button>'+
     (i===inspectId?'<div class="unitSkills"><div class="modelStand"><button aria-label="Turn left" data-turn="-1">↶</button><img class="assembled" alt="'+names[u[0]]+(u[4]?' with '+namesOf(u[4]):'')+'" src="'+Figures.src(u,true)+'" data-angle="0"><button aria-label="Turn right" data-turn="1">↷</button></div>'+powerText(u[0])+parts.map((p,k)=>u[4]&(1<<k)?'<h4><img src="'+portrait(k+16)+'" alt="">'+p+(u[10]&(1<<k)?' · locked':flank(k)&&u[11]?' · spent':'')+'</h4>'+partText(k):'').join('')+
     (moveOptions?.ready.includes(i)?'<button class="major" data-activate="'+i+'">Play '+names[u[0]]+'</button>':'')+'</div>':'')+'</div>').join('')||'<p>No creatures deployed</p>')).join('');
  if(inspectId>=0)revealUnit()
 }
 function revealUnit(){
  const b=roster.querySelector('[aria-expanded=true]');
  if(b)rail.scrollTop+=b.getBoundingClientRect().top-panel.getBoundingClientRect().bottom-8
 }
 roster.onclick=e=>{
  const b=e.target.closest('button');if(!b)return;
  if(b.dataset.turn){
    const img=roster.querySelector('.assembled'),u=frames[pos][14][inspectId];
    img.dataset.angle=(+img.dataset.angle+Number(b.dataset.turn)+4)%4;
    img.src=Figures.src(u,true,+img.dataset.angle);return
  }
  if(b.dataset.activate){openPage('turn');moveMenu(+b.dataset.activate);return}
  inspectId=inspectId===+b.dataset.unit?-1:+b.dataset.unit;listUnits();draw()
 };
 function focusTurn(){expand(false);openPage('turn');readTile=inspectId=-1}
 function selectCell(k){
  const f=frames[pos],i=f[14].findIndex(u=>alive(u)&&u[2]===k),kind=landAt(f[15],k);
  if(moveOptions?.cell&&k===moveOptions.dest&&i<0&&mode==='turn'){
    const canTarget=moveOptions.cell.actions.some(o=>[2,5].includes(o.kind)&&o.target===k);
    if(!canTarget){rail.scrollTop=0;return}
  }
  if(!liveMatch)stop();
  pickedTile=k;readTile=k;inspectId=i;
  $('tileInfo').textContent=hex(k)+' · '+kind+' · '+tileText[kind];
  const m=moveOptions;
  if((mode!=='units'||i<0&&pads.has(k))&&tapBoard&&active()){
   if(tapBoard(i,k)){focusTurn();draw();return}
  }
  if(!m){chosen=i;inspect()}
  if(i>=0||mode==='units'||floorParts.get(f)?.[k]){openPage('units')}
  else{
    $('fallback').textContent='';
    if(!large())openPage('units')
  }
  draw()
 }
 board.onclick=e=>{const b=e.target.closest('[data-hex]');if(b)selectCell(+b.dataset.hex)};
 document.addEventListener('pieceinfo',e=>{
   inspectId=e.detail;readTile=frames[pos][14][inspectId][2];openPage('units');draw()
 });
 document.addEventListener('activeturn',focusTurn);
 const defs={
  Water:'<path d="M-21 -7q5 -6 11 0t11 0t11 0t11 0M-21 3q5 -6 11 0t11 0t11 0t11 0M-21 13q5 -6 11 0t11 0t11 0t11 0" fill="none" stroke="#28759c" stroke-width="4.5" stroke-linecap="round"/>',
  Mountain:'<path d="M-24 15L-5 -19L5 -2L12 -11L26 15Z" fill="#54738b"/><path d="M-5 -19L-12 -6L-5 -8L2 -5Z" fill="white"/><path d="M-5 -8L9 15H-5Z" fill="#3b546d"/>',
  Seal:'<path d="M0 -24L21 -12V12L0 24L-21 12V-12Z" fill="#ffedaf" stroke="#ab6705" stroke-width="3"/><text y="10" font-size="29" font-weight="900" fill="#895100">S</text>',
  Spark:'<circle r="22" fill="#ffce55" stroke="#c38716" stroke-width="2.5"/><path d="M2 -17L-12 3H-2L-5 18L12 -4H3L8 -17Z" fill="#775109"/>',
  Spring:'<circle r="21" fill="#ffefa8" stroke="#bc8a1a" stroke-width="2.5"/><path d="M-5 -14H5V-5H14V5H5V14H-5V5H-14V-5H-5Z" fill="#426335"/>',
  Entry:'<text y="9" font-size="26" font-weight="800">IN</text>',
  Nexus:'<path d="M-21 -19H-12V-11H-5V-19H5V-11H12V-19H21V-3L16 2V13H21V19H-21V13H-16V2L-21 -3Z" fill="white"/><path d="M-4 19V9A4 4 0 0 1 4 9V19" fill="currentColor"/>',
  Spent:'<circle r="4" fill="#98aebd"/>'
 };
 const hexShape='50,1 99,29 99,85 50,113 1,85 1,29';
 const tiles={Water:['#b9e0f5','#79aec4'],Mountain:['#d4dfe7','#95aab9'],Seal:['#ffda78','#c18a23'],Spark:['#fff7dd','#d1b371'],Spring:['#fff7dd','#d1b371'],Plain:['#f9fcfe','#b4cbd9'],Spent:['#eef4f7','#c5d3dc']};
 function tileSvg(kind,side,selected,target){
   const [face,edge]=tiles[kind]||[kind==='Nexus'?color(side):side?'#f7d6c3':'#c6ede6',color(side)];
   const border=selected?'#6444c8':target?'#ad372a':edge;
   return '<svg class="ground" viewBox="0 0 100 118" preserveAspectRatio="none" aria-hidden="true"><polygon points="'+hexShape+'" transform="translate(0 4)" fill="'+edge+'"/><polygon points="'+hexShape+'" fill="'+(selected?'#ece8ff':face)+'" stroke="'+border+'" stroke-width="'+(selected||target?5:1.65)+'" stroke-linejoin="round"/><polygon points="'+hexShape+'" transform="translate(4 4) scale(.92)" fill="none" stroke="white" opacity=".7" stroke-width="1.8"/></svg>'
 }
 function battleLabels(m){
   const labels=new Map();
   if(!m?.battles.size)return labels;
   const reports=[...m.battles.values()];
   const mark=(id,values,enemy,guard=false)=>{
     const lo=Math.min(...values),hi=Math.max(...values);
     const amount=lo===hi?String(lo):lo+'–'+hi;
     labels.set(id,{enemy,guard,amount,html:'<b class="hitTag'+(!hi?' blocked':'')+'">'+(hi?'−':'')+amount+'</b>'+
       (enemy?'<i class="fightTag">⚔</i>':guard?'<i class="fightTag">◇</i>':'')})
   };
   mark(m.id,reports.map(v=>v.damage[m.id]),false);
   for(const [id,v] of m.battles)mark(id,[v.damage[id]],!incomingBattle);
   for(const v of reports)for(const id of [v.attackerGuard,v.defenderGuard]){
    if(id>=0&&!labels.has(id))mark(id,reports.map(q=>q.damage[id]),false,true)
   }
   return labels
 }
 let paintedFrame=null,paintedPlan=null;
 function drawFlat(transition=null){
   if(!frames?.[pos])return;
   const w=board.clientWidth,h=board.clientHeight;
   if(!w||!h)return;
   const f=frames[pos],rev=liveMatch&&human===0?-1:1;
   const m=moveOptions,units=f[14].slice(),drops=floorParts.get(f),hits=battleLabels(m||incomingBattle);
   if(m?.cell){
     // A projected location only. The match is untouched until confirmation.
     units[m.id]=units[m.id].slice();units[m.id][2]=m.dest
   }
   const previewChange=paintedFrame===f&&paintedPlan!==m&&((paintedPlan?.dest??-1)!==(m?.dest??-1));
   const oldPlan=paintedPlan;
   if(paintedFrame!==f||previewChange)Motion.clear();
   paintedFrame=f;paintedPlan=m;
   const field=table.map((_,k)=>k).filter(inField);
   const sig=[w,h,large(),rev,edition?.key,boardNumber,field.length].join();
   if(sig!==geometry){
     Motion.clear();geometry=sig;layers.replaceChildren();actors.replaceChildren();
     const layout=boardLayout(field,w,h,rev,large());
     const {dx,dy}=layout;
     centres=layout.centres;
     extra=layout.extra;
     board.classList.toggle('tight',dx<46||dy<23);
     board.style.setProperty('--dx',dx+'px');board.style.setProperty('--dy',dy+'px');
     board.style.setProperty('--fs',Math.max(8,Math.min(15,dx*.161,dy*.295))+'px');
     for(const k of field){
      const b=document.createElement('button');b.type='button';b.dataset.hex=k;b.id='hex'+k;b.className='hex';
      b.style.left=centres[k][0]+'px';b.style.top=centres[k][1]+'px';layers.append(b)
     }
   }
   const usedIds=new Set();
   for(const k of field){
     const p=pads.get(k),b=$('hex'+k),j=table[k][3]>4?1:0,kind=landAt(f[15],k);
     const id=units.findIndex(u=>alive(u)&&u[2]===k),u=units[id],isActor=m?.id===id;
     const selected=!!p?.selected||isActor||mode==='units'&&k===readTile;
     const hit=hits.get(id),target=!!p?.target||!!hit?.enemy;
     let description=hex(k)+' · '+kind,tag='';
     if(p?.entry){
       description='Deploy on '+description+(p.selected?' · selected':'');
       tag='<span class="entryTag">'+hex(k)+'</span>'
     }else if(m&&p&&!u&&!target){
       description+=p.selected?' · selected destination':p.route?' · '+(p.route===1?'Dash':'Burrow')+' · uses action':p.action?' · move then act':' · move then skip';
       tag='<span class="routeTag '+(p.selected?'action':p.route?'paid':p.action?'action available':'walk')+'">'+(p.selected?'✓':p.route?'ϟ':'')+'</span>'
     }
     if(isActor&&!m.cell)description+=' · Stay';
     if(u)description+=' · '+teams[u[1]]+' '+names[u[0]]+' · '+u[3]+' of '+hpMax(u)+' health · '+u[7]+' attack · '+(u[5]?'Ready':'Spent')+(u[4]?' · Fitted '+namesOf(u[4]):'');
     if(hit)description+=(hit.enemy?' · Battle target':hit.guard?' · Guard':'')+' · takes '+hit.amount+' damage';
     if(drops?.[k])description+=' · Dropped '+namesOf(drops[k]);
     if(isActor&&m.cell)description+=' · proposed location';
     b.setAttribute('aria-label',description);b.title=description;
     b.className='hex '+kind+(u?' occupied':'')+(tag?' legal':'')+(selected?' aim':'')+(target?' target':'');
     const key=[kind,j,selected,target,tag,!!u,!!m,drops?.[k]].join('|');
     if(b.dataset.style!==key){
       b.dataset.style=key;
       b.innerHTML=tileSvg(kind,j,selected,target)+'<span class="terrain" style="color:'+color(j)+'"><svg viewBox="-30 -30 60 60" aria-hidden="true" fill="currentColor" text-anchor="middle">'+(defs[kind]||'')+'</svg></span>'+tag+
       (drops?.[k]?'<span class="lootTag">↺'+gearNums.filter(n=>drops[k]&(1<<n)).length+'</span>':'')+
       ((!u&&!p?.entry&&kind!=='Nexus'&&(tag||kind==='Plain'))?'<span class="coord">'+hex(k)+'</span>':'')
     }
     if(!u)continue;
     const i='pawn'+id;usedIds.add(i);
     let el=$(i);
     if(!el){el=document.createElement('div');el.id=i;actors.append(el)}
     el.dataset.cell=k;
     el.style.left=centres[k][0]+'px';el.style.top=centres[k][1]+'px';
     el.className='pawn '+teamKey(u[1])+(hit?' forecast':'')+(hit?.enemy?' foe':'')+(selected?' selected':'')+(target?' target':'')+(!u[5]?' tired':'');
     const hash=[u[0],u[1],u[3],u[4],u[5],u[7],u[8],u[10],u[11],u[12],kind,edition?.name,hit?.html].join();
     if(el.dataset.hash!==hash){
      el.dataset.hash=hash;
      const name=names[u[0]];
      // Reserve both stats first. Compress only the name if the hex is narrow.
      const caption='<svg class="pawnName" style="max-width:'+name.length*.54+'em" viewBox="0 0 100 20" preserveAspectRatio="none"><text fill="currentColor" x="0" y="16.4" font-size="18" textLength="100" lengthAdjust="spacingAndGlyphs">'+name+'</text></svg>';
      el.innerHTML='<div class="bust"><img alt="" draggable="false" src="'+Figures.src(u)+'"></div>'+
       '<div class="ribbon"><strong>'+glyph('Attack')+u[7]+'</strong>'+caption+'<strong>'+glyph('Vitality')+u[3]+'</strong>'+hpBar(u)+'</div>'+
       (hit?.html||'')+(!u[5]?'<b class="doneFlag">✓</b>':'')+(kind==='Seal'?'<b class="sealFlag">S</b>':'')
     }
   }
   for(const p of [...actors.children])if(!usedIds.has(p.id))p.remove();
   const line=$('aimLine');
   if(m&&m.dest>=0&&m.dest!==m.start){
    const [x1,y1]=centres[m.start],[x2,y2]=centres[m.dest];
    line.hidden=false;
    line.style.left=x1+'px';line.style.top=y1+'px';line.style.width=Math.hypot(x1-x2,y1-y2)+'px';
    line.style.transform='rotate('+Math.atan2(y2-y1,x2-x1)+'rad)';
   }else line.hidden=true;
   showSquads(f[14],pan.classList.contains('enlarged')?0:extra);
   if(transition)Motion.event(transition,f,board,centres);
   else if(previewChange)Motion.preview(oldPlan,m,centres)
 }
 function setupTurn(){
   const m=moveOptions;
   root.classList.toggle('previewing',!!m?.cell);
   root.classList.toggle('responding',!!$('response0'));
   choices.classList.toggle('movePhase',!!m);
   choices.classList.toggle('draftPhase',!!$('pickBody'));
   if($('pickBody')){
     const pair=document.createElement('div');pair.className='draftPicks';
     choices.prepend(pair);pair.append(...choices.querySelectorAll('.pick'));
     const more=choices.querySelector('details');
     if(more){
      more.querySelector('summary').textContent='Abilities & equipment';
      for(const el of [...choices.children])if(el.matches('.effectRow,.fitHelp,.power'))more.append(el);
      pair.after(more)
     }
     const entry=choices.querySelector('.entryChoice');if(entry)entry.classList.add('onField');
   }
   if(!m)return;
   const f=frames[pos],u=f[14][m.id],type=u[0];
   const header=document.createElement('div');header.className='actorHeader';
   header.innerHTML='<button class="actorInfo" title="View creature details">'+unitInfo(u,m.id)+'</button>'+
     (m.ready.length>1?'<button class="cycle" aria-label="Next ready creature">Next ›</button>':'');
   header.querySelector('.actorInfo').onclick=()=>{readTile=u[2];inspectId=m.id;openPage('units');draw()};
   if(m.ready.length>1)header.querySelector('.cycle').onclick=()=>moveMenu(m.ready[(m.ready.indexOf(m.id)+1)%m.ready.length]);
   choices.prepend(header);
   const actionBox=document.createElement('div');actionBox.className='legalMoves';
   header.after(actionBox);
   const {cell,selectedMove,route}=m;
   const progress=document.createElement('div');
   progress.className='turnProgress';
   progress.innerHTML='<span '+(!cell?'aria-current="step"':'')+'><i>'+(cell?'✓':'1')+'</i>Move or stay</span><span '+(cell?'aria-current="step"':'')+'><i>2</i>'+(route?'Use action':'Choose action')+'</span>';
   actionBox.append(progress);
   if(!cell){
     actionBox.insertAdjacentHTML('beforeend','<div class="tipLine">Tap a highlighted hex or stay. Then choose one action.</div>');
     actionBox.append(choices.querySelector('.moveControls'));
     if([...m.plan.values()].some(p=>p.route))actionBox.insertAdjacentHTML('beforeend','<div class="routeNote">ϟ Extra movement uses your action.</div>')
   }else{
     const where=m.dest===m.start?'Stay on '+hex(m.start):hex(m.start)+' → '+hex(m.dest);
     actionBox.insertAdjacentHTML('beforeend','<div class="pickLine"><b>'+names[type]+' · '+where+' · '+landAt(f[15],m.dest)+'</b><button>Change tile</button></div>');
     actionBox.querySelector('button').onclick=()=>moveMenu(m.id);
     if(route){
       actionBox.insertAdjacentHTML('beforeend','<div class="routeNote"><b>'+route.split(' · ')[0]+'</b> uses your action for extra movement. You can’t act again from '+hex(m.dest)+'.</div>')
     }else if(!selectedMove){
       const count=cell.actions.length;
       const hint=m.battles.size?'Battle is optional. Tap a marked enemy to preview a fight.':count?'Choose one action from '+hex(m.dest)+'.':'No other actions from '+hex(m.dest)+'. Skip your action or change tile.';
       actionBox.insertAdjacentHTML('beforeend','<div class="tipLine" id="actionHint" role="status">'+hint+'</div><div id="actionButtons" role="group" aria-label="Actions from '+hex(m.dest)+'"></div>');
       const icons=['Pass','Strike','Salvage','Heal','Heal','Hatch','Ready','Heal','Ride','Fit','Lock','Shift','Shift','Attack','Shift'];
       for(const o of [...cell.actions,...(cell.skip?[cell.skip]:[])]){
         const b=document.createElement('button'),word=icons[o.kind];
         b.dataset.command=o.index;
         b.className=o.kind?'actChoice':'skipChoice';
         b.innerHTML=Keywords.icon(Keywords.defs[word]?word:'Act')+'<span>'+m.label(o)+'</span>';
         if(o.kind===13){
           const v=m.battles.get(o.target);
           const ids=[o.target,m.id,...new Set([v.attackerGuard,v.defenderGuard].filter(j=>j>=0))];
           const summary=ids.map(j=>names[f[14][j][0]]+' takes '+v.damage[j]).join(' · ');
           b.querySelector('span').insertAdjacentHTML('beforeend','<small>'+summary+'</small>');
         }
         b.onclick=()=>moveMenu(m.id,m.dest,o.index);
         $('actionButtons').append(b)
       }
     }else{
       actionBox.insertAdjacentHTML('beforeend','<div class="pickLine actionSummary"><b>'+m.label(selectedMove)+'</b><button>Change action</button></div>');
       actionBox.querySelector('.actionSummary button').onclick=()=>moveMenu(m.id,m.dest)
     }
   }
   const more=document.createElement('details');more.className='moveDetail';
   more.innerHTML='<summary>Ability &amp; equipment</summary>';
   for(const el of [...choices.children])if(el.matches('.effectRow,.power,.meters,p,label'))more.append(el);
   choices.insertBefore(more,choices.querySelector('.aux'))
 }
 // Reuse the complete game controls for reviews, manual turns and reactions.
 const quick=document.createElement('div');quick.id='quickBar';
 quick.innerHTML='<button id="quickUndo">↶ Undo</button><button id="quickAI">Auto turn</button><button id="quickWatch">Timeline ›</button>';
 rail.append(quick);$('quickUndo').onclick=()=>$('undoTurn').click();$('quickAI').onclick=()=>$('hint')?.click();$('quickWatch').onclick=()=>openPage('timeline');
 const guideStrip=document.createElement('div');guideStrip.id='boardHint';arena.insertBefore(guideStrip,$('keyStrip'));
 const arrow=document.createElement('div');arrow.id='aimLine';arrow.hidden=true;actors.before(arrow);
 const refresh=()=>{
   const f=frames[pos],changed=lastFrame!==f,redraw=lastMenu!==choices.firstElementChild;
   if(changed){
    if((!f[0]||!lastFrame||lastFrame[15][0]!==f[15][0])&&pan.classList.contains('enlarged'))enlarge(false);
    lastFrame=f;readTile=inspectId=-1;
    if(mode==='units'||active()&&($('pickBody')||moveOptions||$('response0'))||f[13])focusTurn();
    if(!liveMatch&&mode!=='timeline')openPage('turn',false)
   }
   if(redraw&&liveMatch){
    setupTurn();lastMenu=choices.firstElementChild;
    if(mode==='turn')rail.scrollTop=0
   }else if(!liveMatch){lastMenu=null;root.classList.remove('previewing','responding')}
   $('quickUndo').disabled=$('undoTurn').disabled;$('quickAI').hidden=!$('hint')||!!moveOptions?.cell;
   panel.querySelector('[data-page=turn]').textContent=liveMatch?'Turn':'Match';
   const state=active()?liveMatch.state():null;
   const hint=state?.phase===0&&$('pickBody')?($('commit')?.disabled?'Tap an entry tile to deploy':'Entry selected · confirm deployment'):
    incomingBattle?'Incoming battle · Choose your response':moveOptions?.battles.size?'⚔ Optional battle · Red numbers show damage taken':moveOptions?(moveOptions.selectedMove?'Check the outcome before confirming':moveOptions.cell?'Pick one action or choose Skip action':'● Move then act     ○ Move then skip     ϟ Uses action'):
    $('response0')?'Choose your response':f[13]?$('who').textContent:liveMatch?$('turnLine').firstElementChild?.textContent||$('turnLine').textContent:'Tap a creature to inspect · ✓ Spent';
   if(guideStrip.textContent!==hint)guideStrip.textContent=hint
 };
 const originalChange=viewChange;
 viewChange=()=>{originalChange();refresh()};
 drawTactics=animate=>{refresh();drawFlat(animate)};
 function enlarge(on){
   pan.classList.toggle('enlarged',on);
   zoomButton.textContent=on?'Fit':'＋';
   zoomButton.title=on?'Fit whole board':'Enlarge board';
   zoomButton.setAttribute('aria-label',zoomButton.title);
   drawFlat();
   const target=moveOptions?.cell?.dest??moveOptions?.start??(readTile>=0?readTile:29);
   const [x,y]=centres[target]||[board.clientWidth/2,board.clientHeight/2];
   pan.scrollTo(on?x-pan.clientWidth/2:0,on?y-pan.clientHeight/2:0)
 }
 zoomButton.onclick=()=>enlarge(!pan.classList.contains('enlarged'));
 $('helpBoard').onclick=()=>$('openKey').click();
 // Playback controls stay within thumb reach while watching. In a match
 // they are grouped with the replay tools and undo history.
 const controlsPage=document.createElement('div');controlsPage.id='activity';
 panel.after(controlsPage);controlsPage.append(transport,$('command'),$('status'),$('library'));
 const settings=document.createElement('div');settings.id='recordTools';settings.append(document.querySelector('.trend'),document.querySelector('.keys'));
 rail.append(settings);
 const oldStatus=$('status');const liveLog=document.createElement('div');liveLog.id='latest';rail.append(liveLog);
 const syncLog=()=>{liveLog.innerHTML='<small>Last event</small><b>'+ $('who').textContent+'</b><p>'+$('story').textContent+'</p>'};
 new MutationObserver(syncLog).observe(oldStatus,{childList:true,subtree:true});syncLog();
 // Open the match on a populated turn unless the URL requests a specific event.
 if(!liveMatch&&!params.has('at')&&!params.has('agent')&&!params.has('pair')&&edition){
   const start=frames.findIndex(f=>f[14].filter(alive).length>=4&&f[1]!==22);
   if(start>0)seek(start);
 }
 openPage('turn');draw();
 new ResizeObserver(()=>drawFlat()).observe(board)
})();
