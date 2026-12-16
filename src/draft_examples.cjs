const fs=require('fs'),{example}=require('./draft_duels.cjs')
const games=[],rows=[],start=JSON.parse(fs.readFileSync('Guide/dist/agent-games.js','utf8').split('=').slice(1).join('=').trim().replace(/;$/,'')).length
for(const slug of ['mini','medium']){
 const x=example(slug,'weak',true)||example(slug,'first',true)
 rows.push({...x.info,index:start+games.length})
 games.push(...x.games)
}
fs.writeFileSync('Checks/draft-examples.json',JSON.stringify(rows))
fs.writeFileSync('Guide/dist/draft-games.js','const DRAFT_GAMES='+JSON.stringify(games)+';\n')
console.log(rows)
