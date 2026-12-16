const boardNames=[],centers=[],touches=[],mapButtons=[];
for(let r=0;r<9;r++)for(let c=0;c<7-r%2;c++){
 boardNames.push('ABCDEFGHI'[r]+(c+1));centers.push([c+.5*(r%2),r*.8660254])
}
centers.forEach(([x,y])=>touches.push(centers.map(([a,b],k)=>Math.abs(Math.hypot(x-a,y-b)-1)<.01?k:-1).filter(k=>k>=0)));
const pairNames=['Seal','Spark','Spring','Water','Mountain'];
const icon={Seal:'◎',Nexus:'♜',Plain:'',Entry:'⌃',Spark:'ϟ',Spring:'✚',Water:'≈',Mountain:'▲'};
let fieldKey=Math.min(valleyLimit-1,Math.max(0,Math.floor(+new URLSearchParams(location.search).get('valley')||0)));
if(!new URLSearchParams(location.search).has('valley'))fieldKey=342693;
let land=valleyAt(fieldKey),mode=0,selected=29,origin=-1,path=[];
function canWalk(k){
 const id=+$('walker').value||2,m=+$('boots').value,bits=forceSets[4][0][id-1],type=landAt(land,k);
 if(type==='Nexus')return false;
 if(type==='Water')return !!(bits&2)||m===2||m===1;
 if(type==='Mountain')return !!(bits&4)||m===4||m===1;
 return true
}
function findWay(a,b){
 const q=[[a]],seen=new Set([a]);
 while(q.length){
  const chain=q.shift(),end=chain.at(-1);if(end===b)return chain;
  for(const t of touches[end])if(canWalk(t)&&!seen.has(t)){seen.add(t);q.push([...chain,t])}
 }
 return []
}
const valleyExamples=[15336,202799,254974,300749,342693];
const shapeText=[
 'Two water hexes and two mountains. Use this layout to learn the movement rules or replay a 0.7 setup.',
 'Two short rivers and two ridges leave the approaches to E4 open.',
 'The Rill runs through E4. Cross at the central seal without wading, or skirt a ridge to reach the outer seals.',
 'The mountain range meets at E4. Every creature can use that pass. Water guards the flanks.',
 'The Rill crosses the ridge at E4. Any creature may stand on the seal. Check the terrain again as you leave it.'
];
const opposite=k=>Math.min(k,58-k);
const countBits=n=>n.toString(2).split('1').length-1;
function pairSwap(k){
 const p=opposite(k),j=+$('brush').value,q=land.slice(),family=familyOf(fieldKey);
 if(p<13||p>=29)return null;
 if(!family){
  let v=[...q.slice(0,3),13+Math.log2(q[3]),13+Math.log2(q[4])],old=v.indexOf(p);
  if(old>=0)v[old]=v[j];v[j]=p;
  const t=[...v.slice(0,3),bitOf(v[3]),bitOf(v[4]),0];
  return valleyKey(t)<0?null:t
 }
 if(j<3){
  const old=q.slice(0,3).indexOf(p);
  if(old>=0)q[old]=q[j];q[j]=p;
  return valleyKey(q)<0?null:q
 }
 // Keep objectives fixed, then prefer the smallest edit to the other feature.
 let best=null,loss=Infinity;
 for(const [g,o,w,m] of terrainBands){
  if(g+1!==family||o!==q[0]||!((j===3?w:m)&bitOf(p))||((w|m)&(bitOf(q[1])|bitOf(q[2]))))continue;
  let cost=countBits(q[3]^w)*(j===3?1:8)+countBits(q[4]^m)*(j===4?1:8);
  if(cost<loss){best=[o,q[1],q[2],w,m,0];loss=cost}
 }
 return best
}
function terrainArt(k,type){
 if(!familyOf(fieldKey)||!['Water','Mountain','Seal'].includes(type))return '';
 const [x,y]=centers[k];let lines='';
 for(const name of ['Mountain','Water']){
  if(type!==name&&k!==29)continue;
  const links=touches[k].filter(i=>landAt(land,i)===name||(i===29&&type===name));
  for(let i of links){
   const a=50+(centers[i][0]-x)*53,b=57.735+(centers[i][1]-y)*53;
   for(const [col,width] of (name==='Water'?[['#056596',32],['#95ecf8',14],['#32bade',7]]:[['#3b4357',35],['#a3a9bd',20],['#eef0ed',5]])){
    lines+='<path d="M50 57.735 L'+a+' '+b+'" stroke="'+col+'" stroke-width="'+width+'" stroke-linecap="round"/>'
   }
  }
 }
 return lines?'<svg viewBox="0 0 100 115.47" aria-hidden="true">'+lines+'</svg>':''
}
function resetField(k){
 fieldKey=k;land=valleyAt(k);origin=-1;path=[];selected=29;paintValley()
}
function paintValley(){
 $('keyInput').value=fieldKey;
 const family=familyOf(fieldKey);
 $('family').value=family;$('shapeInfo').textContent=shapeText[family];
 if($('boardRating').value===''||$('boardRating').value===$('boardRating').defaultValue)$('boardRating').value=String(fieldKey);
 $('boardRating').defaultValue=String(fieldKey);
 $('familyStats').href='#terrainStudy';
 $('placeNote').textContent=family?'Click a lit hex to route a chain through it. The opposite chain follows. Objective pairs move on open ground. Dimmed hexes cannot take this feature.':'Choose a lit hex. If another pair is there they swap places.';
 $('startValley').href='replay.html?play=1&valley='+fieldKey;
 $('shareMap').textContent='Copy setup link';
 mapButtons.forEach((b,k)=>{
  const type=landAt(land,k),ok=mode===1?!!pairSwap(k):mode!==2||canWalk(k);
  b.className='hex '+type+(k>45?' south':'')+(k===selected?' selected':'')+(path.includes(k)||k===origin?' trail':'')+(!ok?' mutedTile':'');
  b.innerHTML=terrainArt(k,type)+'<b>'+icon[type]+'</b><span>'+boardNames[k]+'</span>';
  b.setAttribute('aria-label',boardNames[k]+' '+type);
  b.title=boardNames[k]+' · '+type
 });
 const kind=landAt(land,selected);
 let info=boardNames[selected]+' · '+kind+' — '+tileText[kind];
 if(mode===1)info=pairSwap(selected)?'Move '+pairNames[+$('brush').value]+' by clicking another highlighted tile.':'Choose a highlighted tile. The central seal, starting rows and bases stay fixed.';
 if(mode===2){
  if(!canWalk(selected))info=kind+' blocks entry. '+tileText[kind];
  else if(origin<0)info='Choose a starting tile.';
  else if(!path.length)info='From '+boardNames[origin]+' · select a destination.';
  else info=(path.length-1)+(path.length===2?' step · ':' steps · ')+path.map(t=>boardNames[t]).join(' → ')
 }
 $('readHex').textContent=info;
 $('coordinates').innerHTML=pairNames.map((n,j)=>'<div><b>'+icon[n]+' '+n+'</b><span>'+mapButtons.flatMap((_,k)=>landAt(land,k)===n?[boardNames[k]]:[]).join(' · ')+'</span></div>').join('')
}
function pickHex(k){
 selected=k;
 if(mode===1){const moved=pairSwap(k);if(moved){land=moved;fieldKey=valleyKey(moved)}}
 if(mode===2&&canWalk(k)){
  if(origin<0||path.length){origin=k;path=[]}else path=findWay(origin,k)
 }
 paintValley()
}
centers.forEach(([x,y],k)=>{
 let b=document.createElement('button');b.style.left=(x*100/7)+'%';b.style.top=(y*100/8.083)+'%';b.onclick=()=>pickHex(k);$('mapBoard').append(b);mapButtons.push(b)
});
function routeOptions(){
 const b=$('boots');b.replaceChildren();b.add(new Option('No upgrade',0));
 for(const m of [1,2,4])if(canFit(+$('walker').value-1,m-1))b.add(new Option(data[m+15][0].slice(4),m));
 b.value=0;origin=-1;path=[];paintValley()
}
data.slice(0,16).forEach(([name],i)=>$('walker').add(new Option(name.slice(4)+' · '+affinityName(af[i]),i+1)));
$('walker').value=2;$('walker').onchange=routeOptions;
$('boots').onchange=()=>{if(origin>=0&&!canWalk(origin))origin=-1;path=origin>=0&&origin!==selected&&canWalk(selected)?findWay(origin,selected):[];paintValley()};
$('brush').value=3;$('brush').onchange=paintValley;
function modeSwitch(i){
 mode=i;origin=-1;path=[];mark('mapModes',i);
 ['inspector','editor','route'].forEach((id,j)=>$(id).hidden=j!==i);paintValley()
}
switcher('mapModes',modeSwitch);routeOptions();modeSwitch(0);
$('family').onchange=()=>resetField(valleyExamples[+$('family').value]);
$('shuffle').onclick=()=>{let k=fieldKey;while(k===fieldKey)k=pickValley(familyOf(fieldKey));resetField(k)};
$('keyInput').onchange=e=>resetField(Math.min(valleyLimit-1,Math.max(0,Math.floor(+e.target.value||0))));
$('shareMap').onclick=async()=>{
 const url=location.href.split(/[?#]/)[0]+'?valley='+fieldKey+'#valley';
 try{await navigator.clipboard.writeText(url);$('shareMap').textContent='Link copied'}catch{$('readHex').textContent=url}
};
