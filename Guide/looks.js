(()=>{
 const params=new URLSearchParams(location.search);
 const preset={atlas:'sun',dusk:'night',plan:'clay'};
 let book=Object.hasOwn(preset,params.get('design'))?params.get('design'):'atlas';
 let look=Object.values(preset).includes(params.get('render'))?params.get('render'):preset[book];
 let raised=false;
 function paint(write){
  document.body.dataset.book=book;
  document.querySelectorAll('[data-layout]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.layout===book));
  document.querySelectorAll('[data-render]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.render===look));
  document.getElementById('coverArt').src='art/'+look+'-valley.png';
  document.querySelectorAll('.bodySet>img').forEach((el,i)=>el.src='art/'+look+'-row'+(i+1)+'.png');
  document.getElementById('joinArt').src='art/'+(raised?'joining':look+'-joined')+'.png';
  document.getElementById('jointToggle').textContent=raised?'Seat the tile ↓':'Lift the tile ↑';
  if(write&&location.protocol!=='file:'){
   const url=new URL(location.href);url.searchParams.set('design',book);url.searchParams.set('render',look);history.replaceState(null,'',url)
  }
 }
 document.querySelectorAll('[data-layout]').forEach(b=>b.onclick=()=>{book=b.dataset.layout;look=preset[book];paint(true)});
 document.querySelectorAll('[data-render]').forEach(b=>b.onclick=()=>{look=b.dataset.render;paint(true)});
 document.getElementById('jointToggle').onclick=()=>{raised=!raised;paint(false)};
 paint(false)
})();
