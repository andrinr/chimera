// Hold the rules fixes constant. Compare both seats following suggested
// reactions with both seats making their own choices, using the same policies.
const fs=require('fs'),z=require('zlib'),assert=require('node:assert/strict')
const {match}=require('./referee.cjs')
const slug=process.argv[2]
const input=key=>JSON.parse(z.gunzipSync(fs.readFileSync('Checks/'+slug+'-'+key+'.json.gz')))
const rows=input('rematch'),old=input('trial')
const results={games:0,changed:0,opposite:0,fixOnly:0,defaultLate:0,chosenLate:0}
const runs=[]
for(const [i,r] of rows.entries()){
 const auto=match(slug,r.n,r.seed,r.seats,r.mode,false,(m,prev,cmd)=>m.step(cmd,2,[],true).frame)
 assert(auto.end&&!auto.swapCancelAlly&&!auto.revivedReady)
 results.games++
 results.changed+=+(r.result!==auto.result)
 results.opposite+=+(r.result*auto.result===-1)
 results.fixOnly+=+(old[i].result!==auto.result)
 results.defaultLate+=+(auto.late>0)
 results.chosenLate+=+(r.late>0)
 if(!r.reactions?.some(a=>a[2]!==a[3]))assert.deepEqual(auto.hp,r.hp)
 runs.push(auto)
}
console.log(slug,results)
fs.writeFileSync('Checks/'+slug+'-control.json.gz',z.gzipSync(JSON.stringify(runs)))
fs.writeFileSync('Checks/'+slug+'-control.json',JSON.stringify(results,null,2))
