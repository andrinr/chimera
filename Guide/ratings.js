const ratingKey='chimera07.games';
let results=[],persistent=true;
try{results=JSON.parse(localStorage.getItem(ratingKey)||'[]')}catch{persistent=false}
function updateResults(){
 try{localStorage.setItem(ratingKey,JSON.stringify(results))}catch{persistent=false}
 const rows=results.filter(r=>r[2]!==''&&r[3]!=='Unknown'),mean=a=>a.reduce((sum,n)=>sum+n,0)/a.length;
 function association(key){
  const x=rows.map(key),y=rows.map(r=>(+r[4]+ +r[5])/2),xc=x.map(n=>n-mean(x)),yc=y.map(n=>n-mean(y)),dot=(a,b)=>a.reduce((s,k,i)=>s+k*b[i],0);
  let corr=dot(xc,yc)/Math.sqrt(dot(xc,xc)*dot(yc,yc));return isFinite(corr)?corr.toFixed(2):'needs more variation'
 }
 $('ratingText').textContent=(persistent?'':'Session only. Export before leaving. ')+results.length+' games recorded. '+(rows.length<5?'Enter at least five games with a round-five gap and known lead history to see correlations.':'Across '+rows.length+' complete records, Pearson r with mean fun was '+association(r=>+(r[3]==='Yes'))+' for a late reversal, '+association(r=>+r[2])+' for the gap and '+association(r=>+r[1])+' for rounds played. Small samples and repeat players can distort these estimates.');
 const groups=new Map();
 for(let row of results){
  const group=row[0]+(row[6]?' · '+valleyTypes[familyOf(+row[6])]:'');if(!groups.has(group))groups.set(group,[]);
  groups.get(group).push((+row[4]+ +row[5])/2)
 }
 for(const [rule,vals] of groups){
  let item=document.createElement('p');item.textContent=rule+' · '+vals.length+' played · mean fun '+mean(vals).toFixed(2)+' / 5';$('ratingText').append(item)
 }
 $('undo').disabled=$('export').disabled=!results.length;
}
$('ratings').onsubmit=e=>{e.preventDefault();let r=[...new FormData(e.target).values()];if(+r[1]<6){r[2]='';r[3]='Unknown'}results.push(r);updateResults();e.target.reset();e.target.elements.rule.value=r[0];e.target.elements.valley.value=r[6]};
$('undo').onclick=()=>{results.pop();updateResults()};
$('export').onclick=()=>{let a=document.createElement('a');a.download='Chimera-ratings.csv';a.href='data:text/csv;charset=utf-8,'+encodeURIComponent('Rule,Rounds,Gap5,LaterSwitch,NorthFun,SouthFun,Valley\n'+results.map(r=>r.join(',')).join('\n'));a.click()};
updateResults();
