const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
for(const file of ['layouts','boards','bands','terrain','kit','replay-data','engine','match'])
 vm.runInThisContext(fs.readFileSync(file==="engine"&&process.env.STUDY_ENGINE||__dirname+'/../Guide/dist/'+file+'.js','utf8'));
const coords=[],labels=[];
for(let y=0;y<9;y++)for(let x=0;x<7-y%2;x++){
 coords.push([2*x+y%2,y]);labels.push(String.fromCharCode(65+y)+(x+1))
}
const distances=coords.map(([x,y])=>coords.map(([a,b])=>Math.max(Math.abs(b-y),(Math.abs(b-y)+Math.abs(a-x))/2)))
function context(slug,n){
 const s=Boards.spec(slug),v=KIT.editions.find(q=>s.key===q.key),land=Boards.at(s,n);
 return {dist:(a,b)=>distances[a]?.[b]??99,seals:[land[0],29,58-land[0]],entries:[0,1].map(side=>v.cells.filter(k=>coords[k][1]===(side?7:1))),cells:v.cells,drafts:v.drafts,health:v.health,names:REPLAY[2],parts:REPLAY[3],terrain:k=>landAt(land,k),key:Boards.encoded(s,n),slug,n}
}
function options(m,frame,side){
 const snap=m.snapshot(),out=[];
 frame[14].forEach(([t,s,p,h,gear,r],id)=>{
   if(s!==side||p<0||h<=0||!r)return;
   for(const a of m.actions(id)){
     m.api.activate(id,a.index)
     const after=m.frame()
     out.push({id,...a,after})
     m.restore(snap)
   }
 })
 assert(out.length>0);return out
}
const victory=f=>!f[13]?null:f[13]===3||Math.max(f[5],f[6])<=0?0:Math.sign(f[5]-f[6])
const engine=()=>new ChimeraMatch()
const prng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
module.exports={context,options,engine,victory,labels,prng}
