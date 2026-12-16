function setupEditor(root,slug,info){
 const get=s=>one(s,root),all=s=>many(s,root),spec=Boards.spec(slug);
 const tiles=all('[data-cell]'),read=get('#readout'),input=get('.board-id'),distance=get('.spacing');
 const edit=get('.edit'),caption=get('.board-caption'),watchLink=get('.watch-board');
 const replay=get('iframe'),original=replay.getAttribute('src');
 const playLinks=all('a[href*="play=1"]'),watchLinks=all('a[href^="replay.html?match="]');
 const baseLinks=new Map([...playLinks,...watchLinks].map(a=>[a,a.getAttribute('href')]));
 const markers={Water:['≈','#d4e5ee'],Mountain:['▲','#cbd1d8'],Seal:['S','#f8c267'],Spark:['ϟ','#f8c267'],Spring:['+','#f8c267'],Plain:['','#f4f5f6']};
 const pairs=t=>Math.min(+t.dataset.cell,58-Number(t.dataset.cell));
 let current=0,editing=false,selected=-1,moves=new Map(),view=0,src=original;
 const link=()=>{const u=new URL('index.html',location.href);u.searchParams.set('format',slug);u.searchParams.set('board',current);u.hash='setup';return u};
 const updateLocation=()=>{
   if(location.protocol!=='file:')history.replaceState(null,'',link());
 };
 function clear(){
   selected=-1;moves.clear();
   for(const tile of tiles){tile.classList.remove('selected','target','dim');tile.setAttribute('aria-pressed','false')}
 }
 function instructions(){
   read.textContent=editing?'Select a tile to swap. Both halves move together. The center seal, entry rows and Nexuses stay fixed.':'Select a hex to check its rules. Both sides have a route to all three seals without special movement.';
   edit.setAttribute('aria-pressed',String(editing));edit.textContent=editing?'Done editing':'Edit tiles';
 }
 function load(n,write=true){
   if(!Boards.valid(spec,n)){
     input.value=current;read.textContent='Choose a board number from 0 to '+(spec.total-1)+'. The current board is unchanged.';return
   }
   current=n;root.dataset.board=n;input.value=n;clear();
   const [seal,spark,spring,water,peak]=Boards.at(spec,n),gap=Boards.band(spec,n)[3];
   if(+distance.value!==gap)distance.value='0';
   for(const tile of tiles){
     const k=pairs(tile);
     if(!spec.half.includes(k))continue;
     const bit=1<<(k-13);
     const type=k===seal?'Seal':k===spark?'Spark':k===spring?'Spring':bit&water?'Water':bit&peak?'Mountain':'Plain';
     const [symbol,color]=markers[type];
     tile.dataset.tile=type;one('polygon',tile).setAttribute('fill',color);one('text',tile).textContent=symbol;
     tile.setAttribute('aria-label',tile.getAttribute('aria-label').replace(/, [A-Za-z]+,/,', '+type+','));
   }
   caption.textContent=spec.name+' · Board '+n+(n===0?' · Original':'')+' · Outer seals · '+gap+(gap===1?' hex':' hexes')+' from center';
   get('.reset-board').disabled=n===0;
   for(const el of [...playLinks,...watchLinks])el.href=baseLinks.get(el)+(baseLinks.get(el).includes('format=')?'':'&format='+slug)+'&board='+n;
   const feedback=get('a[href^="Playtest.html"]');
   if(feedback)feedback.href='Playtest.html?format='+slug+'&board='+n;
   src=watchLinks[0].getAttribute('href');
   get('.load-selected').hidden=view===n;
   get('.load-selected').textContent='Load board '+n+' in viewer';
   get('.board-copy').hidden=true;
   instructions();if(write)updateLocation();
 }
 function loadReplay(){
   if(view!==current){replay.src=src;view=current}
   get('.showing').textContent='Viewing '+spec.name+' · Board '+current;
   get('.load-selected').hidden=true;
 }
 get('.load-selected').onclick=loadReplay;
 watchLink.onclick=loadReplay;
 function shuffle(){load(Boards.shuffle(spec,current,+distance.value))}
 get('.new-board').onclick=shuffle;
 distance.onchange=shuffle;
 function enter(){editing=false;load(input.valueAsNumber)}
 input.onchange=enter;
 input.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();enter();input.blur()}};
 get('.reset-board').onclick=()=>{editing=false;distance.value='0';load(0)};
 get('.share-board').onclick=async()=>{
   const url=String(link());const copy=get('.board-copy');
   try{await navigator.clipboard.writeText(url);read.textContent='Link copied for '+spec.name+' board '+current+'. On another copy of the guide, select '+spec.name+' and enter '+current+'.'}
   catch{copy.value=url;copy.hidden=false;copy.select();read.textContent='Copy this link or share '+spec.name+' board '+current+'.'}
 };
 edit.onclick=()=>{editing=!editing;clear();instructions()};
 for(const tile of tiles){
   // Draw inside the face, so the focus indicator never covers another hex.
   const outline=one('polygon',tile).cloneNode(false);
   outline.setAttribute('class','rim');outline.setAttribute('aria-hidden','true');
   const x=+one('text',tile).getAttribute('x'),y=+one('text',tile).getAttribute('y')-5;
   outline.setAttribute('transform','translate('+x+' '+y+') scale(.872) translate('+(-x)+' '+(-y)+')');
   tile.append(outline);
   tile.onclick=()=>{
     const kind=tile.dataset.tile,q=pairs(tile);
     if(!editing){
       const again=tile.classList.contains('selected');clear();
       if(again){instructions();return}
       tile.classList.add('selected');tile.setAttribute('aria-pressed','true');
       read.textContent=kind+' · '+info[kind];return
     }
     if(q===selected){clear();instructions();return}
     if(selected!==-1){
       if(moves.has(q)){load(moves.get(q));read.textContent='Both halves updated. Select another tile or finish editing.'}
       else read.textContent='Choose an outlined destination, or select the original tile again to cancel.';
       return
     }
     if(!spec.half.includes(q)){read.textContent='This space is fixed. Choose a tile in rows 3–7 other than the center seal.';return}
     for(const dest of spec.half){
        const id=Boards.move(spec,current,q,dest);
        if(id>=0)moves.set(dest,id)
     }
     if(!moves.size){read.textContent='There is no legal swap for this pair. Try another tile.';return}
     selected=q;
     for(const el of tiles)el.classList.add(pairs(el)===q?'selected':moves.has(pairs(el))?'target':'dim');
     for(const el of tiles)el.setAttribute('aria-pressed',String(pairs(el)===selected));
     read.textContent=kind+' selected. Choose a blue outline to swap both pairs, or select the same tile to cancel.';
   };
   tile.onkeydown=e=>{if(e.key==='Escape'){clear();instructions();return}if(['Enter',' '].includes(e.key)){e.preventDefault();tile.onclick()}};
 }
 root.showBoardReplay=loadReplay;
 root.openBoard=n=>{if(n!==current||!input.value){editing=false;distance.value='0';load(n,false)}};
 load(0,false);
}
