import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {gunzipSync} from 'node:zlib'
for(let f of ['bands','terrain'])vm.runInThisContext(fs.readFileSync('Guide/dist/'+f+'.js','utf8'))
const rows=gunzipSync(fs.readFileSync('Simulation/Matches.csv.gz')).toString().trim().split('\n')
const head=rows.shift().split(','),key=head.indexOf('valley'),family=head.indexOf('family')
const counts=new Set()
let marks
for(let [i,line] of rows.entries()){
 const a=line.split(','),n=+a[key],v=valleyAt(n),signature=v.slice(0,3).join(',')
 assert.equal(+a[0],Math.floor(i/5))
 assert.equal(i%5,+a[family])
 assert.equal(familyOf(n),i%5)
 if(!(i%5))marks=signature
 assert.equal(marks,signature)
 counts.add(marks)
}
assert.equal(rows.length,291840);assert.equal(counts.size,1216)
console.log(rows.length/5,'matched sets, identical seeds, seals, springs and spark positions,',counts.size,'objective arrangements')
