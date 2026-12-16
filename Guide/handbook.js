const one=(s,scope=document)=>scope.querySelector(s);
const many=(s,scope=document)=>Array.from(scope.querySelectorAll(s));
function press(buttons,active){
 for(const btn of buttons)btn.setAttribute('aria-pressed',String(btn===active));
}
function bind(root,slug){
 const get=s=>one(s,root),all=s=>many(s,root);
 const topics=['Heal','Shift','Attack'];
 const compare=get('.lessonTabs');
 compare.innerHTML=topics.map(word=>'<button type="button" data-effect="'+word+'">'+Keywords.mark(word)+'</button>').join('');
 const demos=all('[data-effect]');
 function teach(btn){
   press(demos,btn);
   get('.lessonExamples').innerHTML=Keywords.lesson(btn.dataset.effect,slug==='medium')
 }
 for(const btn of demos)btn.onclick=()=>teach(btn);
 teach(demos[0]);
 get('.effectGuide').innerHTML=Keywords.key(slug==='medium');
 for(const item of all('.cards article')){
   one('.effectSlot',item).innerHTML=Keywords.card(+item.dataset.key,item.dataset.kind==='creature',slug==='mini');
 }
 for(const target of all('[data-word]'))target.innerHTML=Keywords.mark(target.dataset.word,target.dataset.amount||'');
 for(const link of all('a[href^="#"]'))link.addEventListener('click',()=>{
   const target=get(link.hash);
   reveal(target);
   if(location.hash===link.hash)target?.scrollIntoView();
 });
 const rounds=all('[data-round]'),drafts=+get('.orderDemo').dataset.drafts;
 function example(btn){
   const r=+btn.dataset.round,late=r>drafts,a=r%2?'North':'South',b=r%2?'South':'North';
   const team=t=>'<b class="seat'+t+'">'+t+'</b>';
   press(rounds,btn);
   const opening=r===1;
   const portrait=(side,n)=>'art/glaze/'+(side==='South'?'south/':'')+'card'+n+'.png?v=23';
   get('[data-example-piece]').src=portrait(a,13);
   get('[data-other-piece]').src=portrait(b,14);
   const turns=opening?[
     ['Kite','Move two hexes, then spend 1 spark to Dash one more.'],
     ['Yarrow','Move toward the center and pass.']
   ]:[
     ['Kite','Move onto a seal and pass.'],
     ['Sola','Move one hex and battle. Sola takes 1 damage.'],
     ['Orun','Move one hex and battle a neighbor.'],
     ['Yarrow','Stay beside Sola and use '+Keywords.mark('Heal','2')+' to restore her lost point.']
   ];
   get('[data-turn-label]').textContent='Example · Round '+r+' · '+(opening?'One ready creature each':'Two ready creatures each');
   get('[data-turn-heading]').textContent=opening?'Example · Two turns in round 1':'Example · Four turns in round '+r;
   get('.moveRun').innerHTML=turns.map(([name,text],i)=>{
     const side=i%2?a:b;
     return '<div class="move'+side+'"><small>Turn '+(i+1)+' · '+side+'</small><b>'+name+'</b>'+text+'</div>';
   }).join('');
   get('[data-turn-end]').textContent=(opening?'Both creatures':'All four creatures')+' are spent. Score the seals now.';
   if(late){
     get('[data-count]').textContent=r;get('[data-prev]').disabled=r===drafts+1;
     for(const [cmd,delta] of [['[data-prev]',-1],['[data-next]',1]])get(cmd).onclick=()=>{btn.dataset.round=r+delta;example(btn)};
   }
   all('[data-lead]').forEach(e=>e.textContent=a);
   all('[data-other]').forEach(e=>e.textContent=b);
   all('[data-early]').forEach(e=>e.hidden=late);
   all('[data-late]').forEach(e=>e.hidden=!late);
   get('[data-example]').textContent=late?'Round '+r+' · Reserve example':'Round '+r+' · Example draft';
   get('.pickSequence').innerHTML=[[a,'Yarrow'],[b,'Kite'],[b,'Wings'],[a,'Armor']].map(([t,item],i)=>'<div><span>0'+(i+1)+'</span> '+team(t)+' takes '+item+'</div>').join('');
   get('.roundRail').innerHTML=[['draft',late?'Reserves':'Draft',team(a)+' leads'],['deploy','Deploy',team(a)+' first'],['actions','Take turns',team(b)+' first'],['dusk','Dusk','Score seals']].map(([section,title,who],i)=>'<a href="#'+section+'"><small>0'+(i+1)+' / '+title+'</small><span>'+who+'</span></a>').join('');
 }
 rounds.forEach(btn=>btn.onclick=()=>example(btn));const requestedRound=Number(new URL(location.href).searchParams.get('round'));
 if(Number.isSafeInteger(requestedRound)&&requestedRound>drafts){rounds.at(-1).dataset.round=requestedRound}
 example(rounds[Math.min(drafts,requestedRound-1)]||rounds[0]);
 const tabs=all('[data-type]'),input=get('.filters input'),force=get('.filters select');
 const records=all('.cards article').map(card=>{
   const title=one('h3',card).textContent,thumb=one('.portrait img',card);
   const button=document.createElement('button');
   button.type='button';
   button.innerHTML='<img loading="lazy" alt="" src="'+thumb.getAttribute('src')+'"><span>'+title+'</span>';
   button.onclick=()=>choose(card);
   get('.pickerGrid').append(button);
   return {card,button,search:card.textContent.toLowerCase()};
 });
 let picked;
 function choose(card){
   picked=card;
   for(const row of records){
      row.card.hidden=row.card!==picked;
      row.button.setAttribute('aria-pressed',String(row.card===picked));
   }
 }
 function filter(t){
   press(tabs,t);get('.pickerGrid').scrollLeft=0;
   const type=t.dataset.type,q=input.value.trim().toLowerCase();
   const found=[];
   for(const {card,button,search} of records){
     const kind=card.dataset.kind;
     button.hidden=!(type==='everything'||(type==='all'?kind!=='creature':type===kind))||(force.value!==''&&!(+card.dataset.force & +force.value))||!search.includes(q);
     if(!button.hidden)found.push(card);
   }
   get('#empty').hidden=!!found.length;
   get('.browse').hidden=!found.length;
   choose(found.includes(picked)?picked:found[0]);
 }
 tabs.forEach(t=>t.onclick=()=>filter(t));
 input.oninput=force.onchange=()=>filter(get('[data-type][aria-pressed=true]'));
 get('#empty button').onclick=()=>{force.value=input.value='';filter(tabs[1])};
 filter(tabs[1]);
 const data={
   Plain:'An open hex. Move here if it is empty.',
   Entry:'Deploy a recruit on an empty IN space of your color.',
   Nexus:'No creature can enter. Its health starts at '+get('#seals').dataset.health+'.',
   Seal:'Occupy this space at dusk to deal one damage. A seal also unlocks full direct strikes.',
   Water:'Enter with Nature, Swift Limbs or Wings.',
   Mountain:'Enter with Stone, Hooked Tail or Wings.',
   Spark:'Take 1 spark at the end of your turn. Use it through the end of next round.',
   Spring:'The active creature heals up to 2 at the end of its turn. Leave the spring if healthy.'
 };
 setupEditor(root,slug,data);
 const seals=all('#seals button'),demo=get('#seals').dataset;
 seals.forEach((btn,k)=>btn.onclick=()=>{
    press(seals,btn);
    const hit=k?+demo.atk:1;
    get('#damage').textContent=hit+' direct + '+k+' at dusk = '+(hit+k)+' damage. The Nexus has '+(+demo.health-hit-k)+' health left.';
    all('.demo img').forEach((img,i)=>img.hidden=!!i!==!!k);
 });
 seals[0].onclick();
 const steps=get('.steps'),frames=all('.frame');
 let current=0;
 function stage(k){
    current=k;steps.selectedIndex=k;frames.forEach((f,i)=>f.hidden=i!==k);
    get('#prev').disabled=k===0;get('#next').disabled=k===frames.length-1;
 }
 steps.onchange=()=>stage(steps.selectedIndex);
 get('#prev').onclick=()=>stage(current-1);get('#next').onclick=()=>stage(current+1);
 const part=new URL(location.href).searchParams.get('assembly');
 const initial=frames.findIndex(f=>new URL(one('img',f).src).pathname.endsWith('/'+part+'.png'));
 stage(Math.max(0,initial));
 const sheets=all('[data-sheet]');
 sheets.forEach(b=>b.onclick=()=>{
    press(sheets,b);
    all('[data-stock]').forEach(q=>q.hidden=q.dataset.stock!==b.dataset.sheet);
 });
 const lift=get('#jigsaw button');
 function joint(up){
   lift.textContent=up?'Seat the tile ↓':'Lift the tile ↑';lift.setAttribute('aria-pressed',String(up));
   all('#jigsaw img').forEach((img,i)=>img.hidden=!!i!==up);
 }
 lift.onclick=()=>joint(lift.getAttribute('aria-pressed')!=='true');joint(false);
}
const switchers=many('[data-size]'),main=one('main'),views=new Map();
let active;
function reveal(node){
 for(let el=node;el;el=el.parentElement)if(el.tagName==='DETAILS')el.open=true;
}
const guideDialog=one('#quickDialog');
one('#quick').onclick=()=>{
 const root=views.get(active);
 one('#refBody').replaceChildren(one('.quickSource',root).content.cloneNode(true));
 one('#paper').href=(active==='mini'?'Mini':'Medium')+'-rules.html';
 guideDialog.showModal();guideDialog.scrollTop=0;
};
one('#dismissRef').onclick=()=>guideDialog.close();
guideDialog.onclick=e=>{if(e.target===guideDialog)guideDialog.close()};
for(const link of many('header nav a'))link.onclick=()=>reveal(document.getElementById(link.hash.slice(1)));
const chapters=many('header nav a');
let pending=false;
function track(){
 if(pending)return;pending=true;
 requestAnimationFrame(()=>{
   pending=false;
   const reached=chapters.filter(a=>document.getElementById(a.hash.slice(1))?.getBoundingClientRect().top<Math.min(240,innerHeight*.32));
   const current=scrollY+innerHeight>=document.documentElement.scrollHeight-2?chapters.at(-1):reached.at(-1);
   for(const link of chapters){
     if(link===current)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current');
   }
 });
}
window.addEventListener('scroll',track,{passive:true});
window.addEventListener('resize',track);
function show(size,fromClick=false){
 if(active===size)return;
 let anchor=null;
 if(fromClick){
    const chapters=many('section,#draft-study,#pairs,#colors,#exploded,#abilityLesson,#printedMarks,#actions,#combat,#timing,#evolution,#base,#jigsaw,#skill,#depth,#board-study,#audit,#draft,#deploy,#dusk',views.get(active)).filter(s=>s.getClientRects().length);
    const linked=chapters.find(s=>s.id===location.hash.slice(1));
    // Keep a linked heading in view even when focusing a control has scrolled the window.
    anchor=linked&&linked.getBoundingClientRect().top>=0&&linked.getBoundingClientRect().top<innerHeight*.65
       ?linked.id:chapters.filter(s=>s.getBoundingClientRect().top<=Math.max(110,innerHeight*.18)).pop()?.id;
 }
 if(!views.has(size)){
    const view=document.createElement('div');
    view.append(one('#'+size).content.cloneNode(true));bind(view,size);views.set(size,view);
 }
 // A hidden view keeps its own replay, tool selections and assembly step.
 if(active)views.get(active).hidden=true;
 const view=views.get(size);
 if(!view.isConnected)main.append(view);
 view.hidden=false;
 // Keep fragment navigation unique even while a second game is paused.
 for(const [key,node] of views){
    for(const item of many('[id],[data-id]',node)){
      if(key===size&&item.dataset.id){item.id=item.dataset.id;delete item.dataset.id}
      if(key!==size&&item.id){item.dataset.id=item.id;item.removeAttribute('id')}
    }
 }
 active=size;track();
 const chosen=switchers.find(b=>b.dataset.size===size);
 press(switchers,chosen);
 document.title='Chimera · '+chosen.textContent+' field guide';
 if(fromClick){
    const url=new URL(location.href);
    url.searchParams.delete('design');url.searchParams.delete('render');url.searchParams.set('format',size);url.searchParams.set('board',view.dataset.board);
    url.hash=anchor&&anchor!=='cover'?anchor:'';
    if(location.protocol!=='file:')history.replaceState(null,'',url);
    const dest=document.getElementById(anchor);
    reveal(dest);if(dest)dest.scrollIntoView();else window.scrollTo(0,0);
 }
}
function navigate(initial=false){
 const url=new URL(location.href);
 if(url.searchParams.has('valley')||url.hash==='#valley'){location.replace('Collection.html'+url.search+url.hash);return}
 show(url.searchParams.get('format')==='medium'?'medium':'mini');
 const view=views.get(active);
 if(url.searchParams.has('board'))view.openBoard(Number(url.searchParams.get('board')));
 if(initial===true&&url.searchParams.has('board'))view.showBoardReplay();
 const target=document.getElementById(url.hash.slice(1));
 reveal(target);
 if(target)target.scrollIntoView();
}
for(const b of switchers)b.onclick=()=>show(b.dataset.size,true);
window.addEventListener('popstate',navigate);
navigate(true);
if(location.hash)window.addEventListener('pageshow',e=>{
 if(!e.persisted)document.getElementById(location.hash.slice(1))?.scrollIntoView();
},{once:true});
