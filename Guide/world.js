const [rootNames,forceSets]=__FORCES__;
const affinityName=k=>rootNames.filter((n,i)=>k&(1<<i)).join(' + ')||'Common';
const [sideIds,railSites]=__RAILS__;
function matchUp(){
 const [a,b]=forceSets[4],i=+$('beast').value,j=+$('organ').value,missing=b[j-1]&~a[i-1],side=sideIds.includes(j),absent=side&&!railSites[i],one=!side&&missing&&!(missing&(missing-1));
 const reason=absent?'This creature has no rail.':one?'Use a free top socket. Recruits that can lend '+affinityName(missing)+' include '+a.map((v,k)=>k!==i-1&&(v&missing)?data[k][0].slice(4):null).filter(Boolean).slice(0,3).join(', ')+'.':missing?side?'The rail needs a natural match. A graft only works on top.':'Two forces are missing. One graft cannot supply both.':data[15+j][2];
 $('branchResult').innerHTML='<h4>'+(side?'Side · ':'Top · ')+(absent?'No rail':one?'Graft '+affinityName(missing):missing?'Incompatible':'Natural fit')+'</h4><p>'+data[i-1][0].slice(4)+' has '+b.filter((k,n)=>!(k&~a[i-1])&&(!sideIds.includes(n+1)||railSites[i])).length+' natural fits. '+reason+'</p>';
 $('seePair').hidden=!!(absent||(missing&&!one));
 $('seePair').href='Workshop.html?model='+i+'&part='+j+(one?'&evolve=3':'');
}
function loadForces(){
 const [a,b]=forceSets[4];
 for(let [key,values,offset,start] of [['beast',a,0,3],['organ',b,16,1]]){
  let el=$(key),prev=+el.value||start;el.replaceChildren();
  values.forEach((v,i)=>el.add(new Option(data[i+offset][0].slice(4)+' · '+affinityName(v),i+1)));el.value=prev;el.onchange=matchUp;
 }
 matchUp()
}
loadForces();
