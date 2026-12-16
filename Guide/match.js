// The same C++ AI and combat routines run inside the browser. Saving the byte
// image also saves the random stream, inventory, floor loot and reaction flags.
// Visual metadata stays out of the serialized replay format.
const impacts=new WeakMap(),floorParts=new WeakMap();
class ChimeraMatch{
 constructor(){
  this.api=new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob(GAME_BINARY),s=>s.charCodeAt(0)))).exports;
  this.out=new Int32Array(this.api.memory.buffer,this.api.buffer(),16384);
  this.mem=new Uint8Array(this.api.memory.buffer,this.api.address(),this.api.bytes());
 }
 start(seed,valley=seed){

  this.seed=seed;
  this.out.set([...REPLAY[5],...REPLAY[6]]);
  this.api.reset(seed,valley);
  return this.frame();
 }
 liveRules(on=true){this.api.liveRules(on===true?4:+on)}
 // cmd is [creature, action] or null for a CPU activation or dusk. No
 // checkpoint, visible event, or RNG change survives an uncommitted preview.
 step(cmd,seat,answers=[],commit=false){
  const st=this.state();
  if(st.phase!==2&&st.phase!==3)throw Error('Expected an activation or dusk');
  const snapshot=this.snapshot();
  this.out.set(answers);this.api.beginChoice(seat,answers.length);
  let frame,raw,loot,used,done=false;
  try{
   if(cmd)this.api.activate(...cmd);else if(st.phase===3)this.api.endRound();else this.api.activate(-1,-1);
   frame=this.frame();loot=this.state().loot;used=this.api.usedParts();done=true;
  }finally{
   const rollback=!done||!commit;
   raw=this.data(this.api.endChoice(+rollback));
   if(rollback)this.restore(snapshot);
  }
  const prompts=[];
  for(let j=1;j<raw.length;){
   const [kind,owner,unit,other,amount,choice,count]=raw.slice(j,j+7);j+=7;
   prompts.push({kind,owner,unit,other,amount,choice,options:[...raw.slice(j,j+count),-1]});j+=count;
  }
  return {frame,prompts,route:raw[0],loot,used};
 }
 snapshot(){return this.mem.slice()}
 restore(bytes){this.mem.set(bytes)}
 data(n){return Array.from(this.out.subarray(0,n))}
 state(){
  let [phase,side,used,taken,n,s,a,b,...loot]=this.data(this.api.state());
  return {phase,side,used,taken,stock:[n,s],reserves:[a,b],grafts:loot.slice(59),loot:loot.slice(0,59)}
 }
 frame(){
  const data=this.data(this.api.readFrame()),frame=data.slice(0,14),units=[];
  for(let j=0;j<data[14];j++)units.push(data.slice(15+13*j,28+13*j));
  const result=[...frame,units,data.slice(15+13*units.length)];
  floorParts.set(result,this.state().loot);
  if(frame[2]>=0&&this.api.readImpact){
    const [cell,route,attackerGuard,defenderGuard,...hits]=this.data(this.api.readImpact());
    const damage=units.map(()=>0);
    for(let k=0;k<hits.length;k+=2)damage[hits[k]]+=hits[k+1];
    impacts.set(result,{cell,route,attackerGuard,defenderGuard,damage})
  }
  return result
 }
 auto(){
  switch(this.state().phase){
   case 0:this.api.roundStart(-1,0,0,-1,-1,0,0);break;
   case 2:this.api.activate(-1,-1);break;
   case 3:this.api.endRound();break;
   default:throw Error('Already finished')
  }
  return this.frame()
 }
 actions(i){
  const raw=this.data(this.api.activate(i,-1)),opts=[];
  for(let j=0;j<raw.length;j+=4)opts.push({index:j/4,dest:raw[j],kind:raw[j+1],target:raw[j+2],aux:raw[j+3]});
  return opts
 }
 // Keep the engine's command indices intact. Every ordinary destination has
 // an explicit pass. Only an extended route consumes the action by moving.
 turnPlan(id,seat){
  const byCell=new Map();
  for(const o of this.actions(id)){
   if(!byCell.has(o.dest))byCell.set(o.dest,{dest:o.dest,actions:[],skip:null,route:0});
   const cell=byCell.get(o.dest);
   if(o.kind)cell.actions.push(o);
   else{
    cell.route=this.step([id,o.index],seat).route;
    if(cell.route)cell.travel=o;
    else cell.skip=o
   }
  }
  return byCell
 }
 draft(s,t=0,m=0,p=-1){return this.data(this.api.roundStart(s,t,m,p,-1,0,1))}
 replay(game,at){
  let [,seed,record]=game;
  // Recorded 0.17 games retain their original resolution until takeover.
  this.liveRules(game[7]??(game[6]?1:0));
  let f=this.start(seed,game[3]??seed);
  for(let j=0;j<=at;j++){
   if(j){
     const decision=game[4]?.[j-1];
     if(game[6]&&this.state().phase!==0)f=this.step(decision,2,game[6][j-1],true).frame;
     else if(decision?.length===6){if(!this.api.planRound(...decision))throw Error('Invalid recorded draft');f=this.frame()}
     else if(decision){this.api.activate(...decision);f=this.frame()}
     else do{f=this.auto()}while(!f);
   }
   if(JSON.stringify(f)!==JSON.stringify(record[j]))throw Error('Replay state diverged at '+j+' ('+JSON.stringify(f.slice(0,14))+')')
   if(impacts.has(f))impacts.set(record[j],impacts.get(f));
   floorParts.set(record[j],floorParts.get(f))
  }
  return f
 }
 // Each candidate starts at the exact same checkpoint. Keep damage separate
 // from final health because guards, sacrifices, spikes and healing can apply.
 battles(id,seat,cell,selected,preview){
  const options=new Map();
  if(!cell||selected&&selected.kind!==13)return options;
  for(const o of selected?[selected]:cell.actions){
   if(o.kind!==13)continue;
   const frame=(selected?preview:this.step([id,o.index],seat)).frame;
   options.set(o.target,{...impacts.get(frame),frame,command:o})
  }
  return options
 }
}
