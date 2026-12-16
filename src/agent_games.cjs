const {context,engine,options,victory,labels}=require('./arena.cjs')
const assert=require('node:assert/strict'),fs=require('node:fs'),zlib=require('node:zlib')
const {play}=require('./league.cjs')
const m=engine()
function verify(g){
 for(let i=0;i<g[2].length;i++)m.replay(g,i)
}
const games=[]
const examples={}
for(const slug of ['mini','medium']){
 if(process.argv.includes('sample')&&slug==='medium')break
 const rows=JSON.parse(zlib.gunzipSync(fs.readFileSync(__dirname+'/../Checks/'+slug+'-league.json.gz')))
 outer:for(const row of rows)for(const leg of row.legs)for(const [s,test] of leg.tests.entries()){
    const q=test.runner
    if(!q?.pivot||leg.base.result!==(s?-1:1)||q.result!==-leg.base.result)continue
    const ctx=context(slug,row.board)
    const base=play(ctx,row.seed,leg.seats,'clean',-1,0,true),alt=play(ctx,row.seed,leg.seats,'runner',s,test.noiseSeed,true)
    const at=q.pivot.at,f=base.frames[at]
    if(Math.abs(f[5]-f[6])>1||Math.min(f[5],f[6])<=1)continue
    assert.deepEqual(base.frames.slice(0,at+1),alt.frames.slice(0,at+1))
    if(base.frames[at+1][2]===alt.frames[at+1][2]&&base.frames[at+1][14][base.frames[at+1][2]][2]===alt.frames[at+1][14][alt.frames[at+1][2]][2])continue
    const first=games.length
    if(base.frames[at+1][14][base.frames[at+1][2]][2]<0||alt.frames[at+1][14][alt.frames[at+1][2]][2]<0)continue
    const lines=[]
    for(const [k,x] of [base,alt].entries()){
       const a=x.frames[at+1],id=a[2],u=a[14][id]
       const note=ctx.names[u[0]]+' from '+labels[f[14][id][2]]+' to '+(labels[u[2]]||'battle')+' · '+['move or hold','direct strike','salvage','repair','mend','hatch','ready ally','heal','ride','equip','lock','pull','swap','combat','carry','cancel'][a[1]]
       lines.push(note)
       const title=ctx.slug+' '+ctx.n+' · '+(k?'Second choice':'First choice')
       const notes=[];notes[at]=leg.seats[s]+' plays '+(s?'South':'North')+' next. Compare the two choices from this position.';notes[at+1]=note
       games.push([title,row.seed,x.frames,ctx.key,x.cmds,notes])
    }
    examples[slug]={board:row.board,first,at,side:s,who:leg.seats[s],round:f[0],lines}
    break outer
 }
}
games.forEach(verify)
fs.writeFileSync(__dirname+'/../Guide/dist/agent-games.js','const AGENT_GAMES='+JSON.stringify(games)+';\n')
fs.writeFileSync(__dirname+'/../Checks/examples.json',JSON.stringify(examples,null,2))
console.log(games.length,'games verified at every takeover point',examples)
