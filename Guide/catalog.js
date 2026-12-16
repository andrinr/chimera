const families=['Movement','Defense','Offense','Support'],[af,req]=forceSets[4];
let type=0,match=-1,expanded=false;
const canFit=(i,j)=>(!sideIds.includes(j+1)||!!railSites[i+1])&&!(req[j]&~af[i]);
$('more').onclick=()=>{expanded=!expanded;listing();if(!expanded)$('browse').scrollIntoView()};
function listing(){
 let shown=0,query=$('query').value.trim().toLowerCase(),level=+$('level').value;
 $('cards').replaceChildren();
 data.forEach(([name,spec,text,tale=""],idx)=>{
  const unit=idx<16,id=unit?idx+1:idx-15,group=unit?-1:Math.floor((id-1)/6);
  const forces=(unit?af:req)[id-1];
  if((type===1&&!unit)||(type===2&&unit)||(type>=3&&type<=6&&type-3!==group)||(type===7&&(unit||!sideIds.includes(id)))||(type===8&&(unit||sideIds.includes(id)))||(level&&(level===5?!!forces:!(forces&(1<<(level-1))))))return;
  if(match!==-1&&(match<16?unit||!canFit(match,id-1):!unit||!canFit(id-1,match-16)))return;
  const mount=unit?(railSites[id]?'1 side rail':'Top only'):sideIds.includes(id)?'Side rotor':'Top clip';
  const label=(unit?'Creature':families[group])+' '+name.slice(0,2)+' · '+affinityName(forces);
  const sub=unit?spec+'<br>'+mount:mount+(spec.includes('Shared')?' · ★ Tessel shares':'');
  if(query&&!(name+' '+label+' '+sub+' '+text+' '+tale).toLowerCase().includes(query))return;
  const choices=unit?req.filter((_,j)=>canFit(id-1,j)).length:af.filter((_,i)=>canFit(i,id-1)).length;
  let item=document.createElement('article');
  item.className=unit?'unit':'part';
  const link='Workshop.html?model='+(unit?id:id+24);
  item.innerHTML='<a href="'+link+'"><img loading="lazy" width="440" style="height:auto" src="art/card'+(idx+1)+'.png" alt="Inspect '+name.slice(4)+' in 3D"></a><small>'+label+'</small><h4>'+name.slice(4)+'</h4><div class="spec">'+sub+'</div><p>'+text+'</p>'+(unit?'<details class="tale"><summary>Field notes on '+name.slice(4).split(' · ')[0]+'</summary><p>'+tale+'</p></details>':'')+'<div class="cardfoot"><button>'+choices+' compatible '+(unit?'upgrades':'creatures')+' →</button><a href="'+link+'">3D ↗</a></div>';
  item.querySelector('button').onclick=()=>{filter(unit?2:1,idx);$('browse').scrollIntoView()};
  $('cards').append(item);shown++;
 });
 const trim=type===0&&!query&&!level&&match<0;
 $('cards').className=trim&&!expanded?'compact':'';
 $('more').hidden=!trim;$('more').textContent=expanded?'Collapse index':'Show all 40 pieces';
 $('total').textContent=(trim&&!expanded?'Preview · 4 of 40':shown+' shown')+(match>=0?' · Fits '+data[match][0].slice(4):'')+(shown?'':' · Try clearing a filter.');
 mark('types',type);
}
function filter(t,m=-1){type=t;match=m;$('level').value=0;$('query').value='';listing()}
switcher('types',i=>filter(i,match>=0&&((match<16&&i>=2)||(match>=16&&i===1))?match:-1));
$('query').oninput=listing;$('level').onchange=listing;$('clear').onclick=()=>filter(0);filter(0);
