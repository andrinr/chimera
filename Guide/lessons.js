function damageDemo(i){
 mark('sealCount',i);
 $('gateExample').src='art/lock-'+(i?'high':'low')+'.png';
 $('gateCaption').textContent=i?'Raise the opposing crown for a full strike.':'Lower the opposing crown. It limits each direct hit to one.';
 $('damageExample').textContent=(i?5:1)+' from the strike + '+i+' at dusk = '+(i?5+i:1)+' damage.'
}
switcher('sealCount',damageDemo);damageDemo(1);
function parentDemo(i){
 const [a,b,title]=[[1,2,'Sola has a leaf-shaped breast between split wings. Find the same combination on Second Heart.'],[1,4,'Orun carries a furnace above four basalt feet. Spiked Shell and Siege Horn use both shapes.'],[1,8,'Split points meet pierced vanes. Look at the four open wings on Kite.'],[2,4,'Leaves rise between courses of armor. Compare Yarrow and the Beacon.'],[2,8,'Iri and Long Antennae share Nature and Wind.'],[4,8,'Scree and Shield Fan share Stone and Wind.']][i];
 mark('crosses',i);
 for(const [image,caption,key] of [['parentA','forceA',a],['parentB','forceB',b],['offspring','forceC',a+b]]){
  $(image).src='art/form-'+key+'.png';$(caption).textContent=affinityName(key);$(image).alt=affinityName(key)+' sculpt'
 }
 $('crossText').textContent=title
}
switcher('crosses',parentDemo);parentDemo(0);
switcher('donors',i=>$('donorAnswer').textContent=['Kite brings Fire and Wind. Orun still lacks Nature.','Yes. Yarrow brings Nature and Stone. Spend your normal fit and the sleeve to install Second Heart.','Tarn shares both forces with Orun. Neither has Nature.'][i]);
