// A mask uses bits 0..15 for C1..E3. Both halves share the same terrain.
const valleyTypes=['Open plain','Twin valleys','River ford','High pass','Confluence'];
const oldLimit=196560,valleyLimit=oldLimit+terrainBands.length*72;
const flanksOfValley=[20,21,24,25,26,27];
const bitOf=k=>1<<(k-13);
const halfCells=Array.from({length:16},(_,i)=>13+i);
const bandIndex=new Map(terrainBands.map(([,o,w,m],i)=>[[o,w,m].join(),i]));
const spare=(o,w,m)=>halfCells.filter(x=>x!==o&&!((w|m)&bitOf(x)));
function valleyAt(key){
 if(key>=oldLimit){
  const d=key-oldLimit,[,o,w,m]=terrainBands[Math.floor(d/72)],cells=spare(o,w,m);
  const s=cells.splice(Math.floor(d%72/8),1)[0];
  return [o,s,cells[d%8],w,m,0]
 }
 let v=key*7919%oldLimit;
 const list=halfCells.slice(),out=[];
 for(let i=0;i<5;i++){
  const pool=i?list:flanksOfValley;
  const p=pool[v%pool.length];v=Math.floor(v/pool.length);
  list.splice(list.indexOf(p),1);out.push(p)
 }
 return [...out.slice(0,3),bitOf(out[3]),bitOf(out[4]),0]
}
function valleyKey([o,s,h,w,m]){
 if(w&(w-1)){
  const band=bandIndex.get([o,w,m].join());
  if(band==null)return -1;
  const cells=spare(o,w,m),i=cells.indexOf(s);
  if(i<0)return -1;cells.splice(i,1);
  return cells.includes(h)?oldLimit+band*72+i*8+cells.indexOf(h):-1
 }
 const list=halfCells.slice();let v=0,f=1;
 for(const [i,x] of [o,s,h,13+Math.log2(w),13+Math.log2(m)].entries()){
  const pool=i?list:flanksOfValley;
  if(!pool.includes(x))return -1;
  v+=f*pool.indexOf(x);f*=pool.length;list.splice(list.indexOf(x),1)
 }
 return v*102239%oldLimit
}
function familyOf(key){return key<oldLimit?0:1+terrainBands[Math.floor((key-oldLimit)/72)][0]}
function pickValley(family){
 if(!family)return Math.floor(Math.random()*oldLimit);
 const start=terrainBands.findIndex(b=>b[0]===family-1),stop=terrainBands.findIndex(b=>b[0]===family);
 return oldLimit+start*72+Math.floor(Math.random()*72*((stop<0?terrainBands.length:stop)-start))
}
function landAt(v,k){
 if(k===3||k===55)return 'Nexus';
 if(k>=7&&k<=12||k>=46&&k<=51)return 'Entry';
 const q=Math.min(k,58-k);
 if(q===v[0]||k===29)return 'Seal';
 if(q>=13&&(v[3]&bitOf(q)))return 'Water';
 if(q>=13&&(v[4]&bitOf(q)))return 'Mountain';
 for(let j=1;j<=2;j++)if(v[j]===q)return v[5]&(1<<((j-1)*2+(k>29)))?'Spent':j===1?'Spark':'Spring';
 return 'Plain'
}
const tileText={Water:'Nature, Swift Limbs or Wings can enter.',Mountain:'Stone, Hooked Tail or Wings can enter.',Spark:'The active creature collects 1 spark at turn end. In Mini and Medium you can keep it through the next round.',Spring:'Heal up to 2 when a wounded creature ends its turn here. Remove the spring when used.',Seal:'A creature here enables full Nexus strikes and scores one damage at dusk.',Plain:'Open ground. Any creature can enter.',Entry:'Deploy on an empty space in your own entry row.',Nexus:'Attack from an adjacent hex. A Nexus blocks entry.',Spent:'This pickup has been taken. The ground is now plain.'};
