// Run from the project root. Rules 3,4,5 differ only in pickup lifetime.
const fs=require('fs'),assert=require('assert/strict')
const {engine,context,prng}=require('./arena.cjs')
const slug=process.argv[2]||'mini',n=+(process.argv[3]||2048),m=engine(),v=KIT.editions.find(t=>t.name.toLowerCase()===slug),budget=slug==='mini'?1:2
const keys=['Salvage','Yarrow heal','Burr lock','Scree pull','Hooked Tail swap','Mending Sac','Iri ready','Save','Shield Fan','Mirror Scales','Twin Heads','Kite step','Cairn follow','Echo Bell','Dash','Burrow','Graft','Reserve','Water','Mountain','Spring','Map spark','Sola return','Strike','Battle']
const counted=Object.fromEntries(keys.map(k=>[k,{games:0,available:0,triggers:0}]))
const bits=[...v.upgrades].map(j=>1<<j)
const slot={4:'Mending Sac',6:'Iri ready',7:'Yarrow heal',10:'Burr lock',11:'Scree pull',12:'Hooked Tail swap',13:'Battle',1:'Strike',2:'Salvage'}
const reaction=['','Save','Shield Fan','Mirror Scales','Twin Heads','Kite step','Cairn follow','Echo Bell']
const seen={},equip={};const bump=(obj,k)=>obj[k]=(obj[k]||0)+1
function game(seed,board,version){
 const ctx=context(slug,board),detail=version===4
 m.liveRules(version)
 let f=m.start(seed,ctx.key),carry=[0,0],spent=[0,0],used=false,stored=false,redeem=false,spends=0,mid=0,turns=0
 const available=new Set(),actual=new Set(),worn=new Set(),types=new Set()
 function use(k){if(!k||!detail)return;actual.add(k);available.add(k);counted[k].triggers++}
 while(!f[13]){
   assert(f[0]<80)
   let st=m.state(),s=st.side,p=f
   if(st.phase===0){
     carry=[0,1].map(j=>m.api.carry(j))
     f=m.auto();spent=[0,0]
     for(let j of [0,1]){
       assert.equal(f[9+j],budget+carry[j])
       if(carry[j])stored=true
       if(f[11+j]>p[11+j])use('Reserve')
       if(detail&&!st.grafts[j]&&m.state().grafts[j])use('Graft')
     }
   }else{
     if(detail&&st.phase===2){
       for(let i=0;i<p[14].length;i++){
        let u=p[14][i];if(u[1]!==s||!u[5]||u[3]<=0)continue
        for(let a of m.actions(i)){
          if(slot[a.kind])available.add(slot[a.kind])
          if(!a.kind&&a.dest!==u[2]){
            if(ctx.terrain(a.dest)==='Water'||ctx.terrain(a.dest)==='Mountain')available.add(ctx.terrain(a.dest))
            if(p[9+s]&&((u[4]&8)||!available.has('Dash'))){
              let route=m.step([i,a.index],2).route
              if(route)available.add(route===1?'Dash':'Burrow')
            }
          }
        }
       }
     }
     const view=m.step(null,2,[],true)
     f=view.frame
     if(st.phase===2){
       turns++
       for(const r of view.prompts){
        if(detail)available.add(reaction[r.kind])
        if(r.choice!==-1)use(reaction[r.kind])
       }
       use(slot[f[1]===15?(p[14][f[2]][4]&16?12:p[14][f[2]][0]===7?10:11):f[1]])
       if(view.route)use(view.route===1?'Dash':'Burrow')
       const k=f[14][f[2]][2];if(k>=0&&k!==p[4]&&f[14][f[2]][3]>0&&['Water','Mountain'].includes(ctx.terrain(k)))use(ctx.terrain(k))
       let collected=(p[15][5]^f[15][5])
       if(collected&3)use('Map spark')
       if(collected&12)use('Spring')
       for(let j=0;j<2;j++){
         let cost=p[9+j]-f[9+j]+Number(!!(collected&3)&&s===j)
         assert(cost>=0&&f[9+j]>=0)
         if(carry[j]&&spent[j]<budget+carry[j]&&spent[j]+cost>budget)redeem=true
         spent[j]+=cost;spends+=cost
         if(spent[j]>budget)used=true
       }
     }else{
       if(f[0]===2)mid=Math.sign(f[5]-f[6])
       if(f[14].some((u,i)=>u[0]===9&&u[3]&&!p[14][i][3]))use('Sola return')
     }
   }
   if(detail)for(const u of f[14]){
     types.add(u[0]);for(let j of v.upgrades)if(u[4]&(1<<j))worn.add(j)
   }
 }
 if(detail){
   for(let k of actual)counted[k].games++
   for(let k of available)counted[k].available++
   for(let j of types)bump(seen,ctx.names[j])
   for(let j of worn)bump(equip,ctx.parts[j])
 }
 return {round:f[0],turns,used,stored,redeem,spends,mid,result:Math.sign(f[5]-f[6]),score:f.slice(5,7)}
}
const random=prng(688),cases=Array.from({length:n},(_,i)=>[5000+i,Math.floor(random()*Boards.spec(slug).total)])
let baseline
const rows=[]
const variant=process.argv[4]||'';for(let version of variant?[4]:[3,4,5]){
 const games=cases.map(([seed,b])=>game(seed,b,version));baseline??=games
 const sum=fn=>games.reduce((a,g,i)=>a+Number(fn(g,i)),0)
 const row={version,n,rounds:sum(g=>g.round)/n,turns:sum(g=>g.turns)/n,spent:sum(g=>g.spends)/n,used:sum(g=>g.used),stored:sum(g=>g.stored),redeem:sum(g=>g.redeem),lead:sum(g=>g.mid!==0),comeback:sum(g=>g.mid*g.result<0),north:sum(g=>g.result===1),draw:sum(g=>!g.result),changed:sum((g,i)=>g.result!==baseline[i].result)}
 const k=games.findIndex((g,i)=>g.redeem&&g.result!==baseline[i].result)
 if(k>=0)row.example=[...cases[k],baseline[k].score,games[k].score]
 rows.push(row);console.log(slug,row)
}
fs.writeFileSync('Checks/'+slug+'-sparks22'+variant+'.json',JSON.stringify({rows,counted,seen,equip},null,2))
