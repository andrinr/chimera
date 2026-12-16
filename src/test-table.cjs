const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {engine}=require('./arena.cjs');
for(const name of ['figures-data','figures'])vm.runInThisContext(fs.readFileSync('Guide/dist/'+name+'.js','utf8'));
const unit=(id,mask=0,graft=0,spent=0)=>[id,0,29,4,mask,1,0,2,graft,-1,0,spent,0];
const checkRender=(u,full=false,turn=0)=>{
 const {rgba,w,h}=Figures.render(u,full,turn);
 assert(w>18&&h>18&&w<=502&&h<=502);
 let visible=0;
 for(let i=3;i<rgba.length;i+=4)if(rgba[i])visible++;
 assert(visible>w*h*.08&&visible<w*h);
};
for(let i=0;i<=16;i++)checkRender(unit(i));
for(let j=1;j<=24;j++){
 const t=REPLAY[5].findIndex((f,i)=>(!KIT.side.includes(j)||KIT.stations[i+1])&&!(REPLAY[6][j-1]&~f))+1;
 assert(t);const u=unit(t,1<<j);
 const parts=Figures.assemble(u,false);
 assert(parts.some(p=>p.key==='p'+j));assert.equal(parts.some(p=>p.key==='shoe'),KIT.side.includes(j));
 checkRender(u);
 if(KIT.side.includes(j)){
   u[11]=1;
   assert.equal(Figures.assemble(u,false).find(p=>p.key==='p'+j).rz,-Math.PI/2);
   checkRender(u,true,1)
 }
}
console.log('All 16 creatures, hatchling and 24 upgrades rendered, including four turned side tools.');
const m=engine();m.liveRules();
let positions=0,cells=0,commands=0,choices=0,waitOnly=0,dash=0,burrow=0,both=0,grafts=0,dupes=0;
for(const edition of KIT.editions){
 for(let seed=0;seed<24;seed++){
   let f=m.start(seed,edition.key);
   for(let step=0;step<120&&!f[13];step++){
     const {phase,side}=m.state();
     if(phase===2)f[14].forEach((u,id)=>{
       if(u[1]!==side||!u[5]||u[2]<0||!u[3])return;
       const before=m.snapshot(),all=m.actions(id),plan=m.turnPlan(id,side),seen=[];
       assert(plan.has(u[2]));assert.deepEqual(before,m.snapshot());
       positions++;
       for(const [dest,cell] of plan){
         assert.equal(dest,cell.dest);cells++;
         if(cell.route){
           assert(!cell.skip&&cell.travel&&cell.actions.length===0);
           if(cell.route===1)dash++;else burrow++;
         }else{
           assert(cell.skip&&!cell.travel);
           if(cell.actions.length)choices++;else waitOnly++;
         }
         for(const a of [cell.skip||cell.travel,...cell.actions]){
           assert.equal(a.dest,dest);seen.push(a.index);commands++
         }
         dupes+=cell.actions.length-new Set(cell.actions.map(x=>[x.kind,x.target,x.aux].join())).size;
       }
       assert.deepEqual(seen.sort((a,b)=>a-b),all.map(o=>o.index));
       const models=Figures.assemble(u,true);
       for(const p of models)assert(Number.isFinite(p.y)&&Number.isFinite(p.z));
       const fitted=models.filter(p=>/^p\d+$/.test(p.key));
       assert.equal(fitted.reduce((a,p)=>a|(1<<Number(p.key.slice(1))),0),u[4]);
       if(fitted.length>1&&models.some(p=>p.key==='shoe')&&!both++)checkRender(u,true);
       if(u[8]&&u[4]&u[8]&&!grafts++){assert(models.some(p=>p.key==='sleeve'));checkRender(u,true)}
     });
     f=m.auto()
   }
 }
}
console.log({positions,cells,commands,choices,waitOnly,dash,burrow,both,grafts,dupes});
assert(choices&&waitOnly&&dash&&burrow&&both&&grafts)

let battles=0,groups=0,distinct=0,stays=0;
for(const g of REPLAY[0].slice(5)){
 m.liveRules();let f=m.start(g[1],g[3]);
 for(let step=0;step<120&&!f[13];step++){
  const {phase,side}=m.state();
  if(phase===2)for(const [id,u] of f[14].entries()){
   if(!u[5]||!u[3]||u[2]<0||u[1]!==side)continue;
   for(const cell of m.turnPlan(id,side).values()){
    const before=m.snapshot(),results=m.battles(id,side,cell);
    assert.deepEqual(m.snapshot(),before);
    assert.deepEqual([...results.keys()],cell.actions.filter(o=>o.kind===13).map(o=>o.target));
    if(results.size>1)groups++;
    if(new Set([...results.values()].map(v=>v.damage[id])).size>1)distinct++;
    for(const [target,report] of results){
     const actual=m.step([id,report.command.index],side,[],true);
     assert.deepEqual(report.frame,actual.frame);
     assert.deepEqual(report.damage,impacts.get(actual.frame).damage);
     assert.equal(report.cell,cell.dest);assert.equal(report.frame[3],target);
     if(report.cell===u[2])stays++;
     m.restore(before);battles++;
    }
   }
  }
  f=m.auto()
 }
}
assert(groups&&distinct&&stays);
console.log({battles,groups,distinct,stays})
