// Shared between both editions of the guide, the picker and the live table.
// Each row is [timing, effect, amount, target or restriction, spark cost].
const Keywords=(()=>{
 const defs={
  Heal:['M9 3h6v6h6v6h-6v6H9v-6H3V9h6z','Restore up to this much lost Vitality. Stop at the printed maximum.'],
  Shift:['M2 6h18l-4-4m4 4-4 4M22 18H4l4-4m-4 4 4 4','Move a creature as described. An Act costs your action. A free Shift costs no action.'],
  Attack:['M3 21l6-6m-5-4 9 9m-6-7L17 3h4v4L11 17','Change the Attack stat. Use it in battle and when striking a Nexus.'],
  Hit:['M12 1l2 7 7-4-4 7 6 2-7 2 3 7-7-4-6 4 2-7-7-2 6-2-4-7 7 4z','Resolve damage as shown. Hit first changes the order. It adds no damage.'],
  Save:['M12 2 3 6v6q0 6 9 10 9-4 9-10V6zM8 12l3 3 5-6','Sacrifice an unlocked part to survive at the shown Vitality. You may decline.'],
  Cross:['M2 15q3-3 6 0t6 0t7 0M2 20q3-3 6 0t6 0t7 0M3 11l6-9 5 7 3-4 5 6','Enter the listed terrain. Water needs Nature and mountains need Stone unless a part grants entry.'],
  Ready:['M3 11a9 9 0 1 1 3 8M3 4v7h7M9 13l3 3 5-6','Make a spent creature available again. The other player still gets the next turn if able.'],
  Block:['M12 2 3 6v6q0 6 9 10 9-4 9-10V6zM8 12h8','Prevent the stated damage or effect. Damage never drops below zero.'],
  Lock:['M5 10h14v11H5zM8 10V7a4 4 0 0 1 8 0v3M12 14v3','Disable a fitted upgrade through dusk. A locked part cannot be used or sacrificed.'],
  Move:['M3 6h13l-4-4m4 4-4 4M5 18h16m-4-4 4 4-4 4','Travel through connected legal tiles. A normal move still leaves one action.'],
  Share:['M5 9a3 3 0 1 0 0 6 3 3 0 1 0 0-6M18 2a3 3 0 1 0 0 6 3 3 0 1 0 0-6M18 16a3 3 0 1 0 0 6 3 3 0 1 0 0-6M8 11l7-5M8 13l7 5','Share ★ effects with adjacent allies. Check movement bonuses before moving.'],
  Return:['M3 12a9 9 0 1 1 4 7M3 4v8h8M14 9v7m-3-3 3 3 3-3','Re-enter spent at the indicated Vitality on a free friendly entry tile.'],
  Guard:['M3 5h10v7q0 5-5 7-5-2-5-7zM21 5h-5m5 0v8q0 4-6 7l-2-1','Take a combat hit for a neighboring ally. Use the guard’s defenses.'],
  Dash:['M4 5l7 7-7 7m9-14 7 7-7 7','Spend 1 spark and your action to move one additional hex.'],
  Salvage:['M4 13v7h16v-7M12 3v12M7 10l5 5 5-5','Use your action to fit a compatible dropped part on your tile.'],
  Pass:['M7 4v16M17 4v16','End this turn without using another action.'],
  Act:['M12 2 3 7v10l9 5 9-5V7zM10 8l6 4-6 4z','Spend 1 spark and your action on a triangle ability.'],
  Strike:['M12 2 3 7v10l9 5 9-5V7zM2 12h20M12 2v20','Hit an adjacent Nexus. Without a seal, damage is capped at one.']
 };
 const {units,parts}=__ABILITY_BOOK__;
 const common=['Heal','Shift','Attack','Hit','Save','Cross','Block','Move','Share','Return','Act','Dash','Salvage','Pass','Strike'];
 function icon(word){
  if(typeof printIcons!=='undefined'&&printIcons[word])return '<svg viewBox="0 0 24 24" class="effectIcon" style="fill:currentColor;stroke:none" aria-hidden="true"><path fill-rule="evenodd" d="'+printIcons[word]+'"/></svg>';
  return '<svg viewBox="0 0 24 24" class="effectIcon" aria-hidden="true"><path d="'+defs[word][0]+'"/></svg>'
 }
 function mark(word,n=''){
  return '<span class="effectName kw'+word+'" title="'+defs[word][1]+'">'+icon(word)+word+(n!==''?' '+n:'')+'</span>'
 }
 function row([when,word,amount,note,cost]){
  return '<span class="effectRow"><span class="when">'+(when.includes('Act')?icon('Act'):'')+when+(cost?'<span class="pay">ϟ '+cost+' spark</span>':'')+'</span><span class="effectLine">'+mark(word,amount)+'<span>'+note+'</span></span></span>'
 }
 const card=(i,isUnit=true,mini=false)=>((isUnit?units:parts)[i]||[]).map(row).join('').replace('an enemy lock, pull or swap',mini?'an enemy swap':'an enemy lock, pull or swap');
 function key(medium){
  return '<div class="effKey">'+[...common,...(medium?['Ready','Guard','Lock']:[])].map(word=>'<div>'+mark(word)+'<span>'+defs[word][1]+'</span></div>').join('')+'</div>'
 }
 function lesson(word,medium){
  const example=(name,[when,...args])=>[when+' · '+name,...args];
  const groups={
   Heal:[example('Yarrow',units[13][0]),example('Regrowth',parts[9][0]),['End of turn · Spring +','Heal','2','The active creature, if wounded. Remove the spring when used.']],
   Shift:[example('Kite',units[14][0]),example('Cairn',units[8][0]),medium?example('Burrow Plate',parts[3][0]):example('Hooked Tail',parts[4][0])],
   Attack:[example('Fangs',parts[13][0]),example('Tarn',units[16][0]),example('Keel',units[11][0])]
  };
  return '<div class="abilityExample">'+groups[word].map(r=>'<div>'+row(r)+'</div>').join('')+'</div>'
 }
 const actions=__ACTION_BOOK__;
 function turnKey(){
  return '<div class="turnKey">'+actions.map(([name,word,note])=>'<div><b>'+icon(word)+name+'</b>'+note+'</div>').join('')+'</div>'
 }
 return {mark,icon,card,key,lesson,defs,actions,turnKey}
})();
