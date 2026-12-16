// Offline unit checks for the generated scripts using lightweight test doubles.
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
class Element{
 constructor(t=''){this.children=[];this.classList={toggle(){}};this.value='';this.clientWidth=180;this.clientHeight=230;this.selectedIndex=0;this.style={};this.textContent=t}
 get options(){return this.children}
 append(c){this.children.push(c)}
 add(c){this.append(c)}
 replaceChildren(){this.children=[]}
 setAttribute(){}
 scrollIntoView(){}
 querySelector(){return this.button??=new Element()}
 set innerHTML(s){this.html=s;this.children=Array.from(s.matchAll(/<button/g),()=>new Element())}
 get innerHTML(){return this.html}
 getContext(){return {createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData:img=>{this.ink=img.data.filter(n=>n>0).length}}}
}
for(let file of ['Collection','Workshop']){
 const dir='Guide/dist/',html=fs.readFileSync(dir+file+'.html','utf8')
 let elements={}
 for(let [,id] of html.matchAll(/ id="([^"]+)"/g))elements[id]=new Element()
 let el=id=>{assert(elements[id],id);return elements[id]}
 for(let id of ['bodyTabs','mapModes','donors','crosses','sealCount','wingTabs','types','caseTabs','device','system','sacrifice','jointsNav','dieTabs','moltTabs'])if(elements[id])el(id).innerHTML=html.split('id="'+id+'">')[1].split('</div>')[0]
 const ctx=vm.createContext({window:{},cancelAnimationFrame(){},requestAnimationFrame(fn){fn()},document:{getElementById:el,createElement:()=>new Element()},Option:class{constructor(t,v){this.value=v}},location:{search:''},URLSearchParams,atob,devicePixelRatio:1})
 let run=s=>vm.runInContext(s,ctx)
 run(html.split('<script>')[1].split('</script>')[0])
 if(file==='Collection'){
   assert.equal(run('mapButtons.length'),59)
   assert.equal(run('fieldKey'),342693)
   run('modeSwitch(2);pickHex(23);pickHex(30)')
   assert.match(el('readHex').textContent,/Water blocks entry/)
   el('boots').value=1;el('boots').onchange()
   assert.match(el('readHex').textContent,/1 step · D4 → E5/)
   for(let family=1;family<=4;family++){
    el('family').value=family;el('family').onchange()
    run('modeSwitch(1)')
    for(const brush of [3,4,2,1,0]){
     el('brush').value=brush
     run('for(let k=13;k<29;k++){const q=pairSwap(k);if(q&&valleyKey(q)!==fieldKey){pickHex(k);break}}')
     assert.equal(run('familyOf(fieldKey)'),family)
     assert.equal(run('valleyKey(land)===fieldKey'),true)
    }
   }
   console.log('All four chain editors and Confluence 342693 route passed')
   el('boots').value=0;el('brush').value=3;assert.equal(run('resetField(716);modeSwitch(1);pickHex(16);fieldKey'),122936)
   assert.equal(run('landAt(land,42)'),'Water')
   run('resetField(716);modeSwitch(2);pickHex(16);pickHex(17)')
   assert.match(el('readHex').textContent,/Water blocks entry/)
   el('boots').value=1;el('boots').onchange()
   assert.match(el('readHex').textContent,/1 step · C4 → C5/)
   console.log('Mirrored placement, layout number and terrain route with and without Wings passed')
   {

    for(let i=1;i<=16;i++)for(let j=1;j<=24;j++){
      el('beast').value=i;el('organ').value=j;el('organ').onchange()
      assert(!el('branchResult').html.includes('undefined'))
    }
   }
   {

   assert.equal(el('cards').children.length,40)
   for(let i=0;i<40;i++){
     let card=el('cards').children[i]
     assert(fs.existsSync(dir+card.html.match(/src="(.*?)"/)[1].split('?')[0]))
     let count=+card.html.match(/(\d+) compatible/)[1]
     card.button.onclick()
     assert.equal(count,el('cards').children.length)
     el('clear').onclick()
   }
   }
   for(let i of [7,8]){el('types').children[i].onclick();assert.equal(el('cards').children.length,i===7?4:20)}
   for(let i=3;i<7;i++){el('types').children[i].onclick();assert.equal(el('cards').children.length,6)}
   el('clear').onclick();el('query').value='tessel';el('query').oninput();assert(el('cards').children.length>0&&el('cards').children.length<40)
   for(let i=0;i<4;i++){el('bodyTabs').children[i].onclick();for(let j=0;j<4;j++)assert.equal(el('set'+j).hidden,i!==j)}
   assert.equal((html.match(/class="bed"/g)||[]).length,16)
   for(let [nav,pic] of [['wingTabs','wingPhoto'],['caseTabs','packImg'],['device','motionImg'],['rail','shot']]){
    for(let button of el(nav).children){button.onclick();assert(fs.existsSync(dir+el(pic).src.split('?')[0]),el(pic).src)}
   }
   console.log('384 force combinations, 40 portraits and fit links, 4 families, search, assembly, case and motion tabs passed')
 }else{
   for(let i=1;i<=48;i++){
     el('body').value=i;el('body').onchange()
     assert(el('scene').ink>150,'Empty frame at '+i)
     if(i===3){for(let k of ['Plain','Entry','Water','Mountain','Seal']){el('hexSeat').value=k;el('hexSeat').onchange();for(let f=0;f<5;f++){el('facing').selectedIndex=f;el('facing').onchange();assert(el('scene').ink>100)}}el('hexSeat').value='';el('facing').selectedIndex=0}
     if(i===20)for(let k of [0,1,2,3]){el('lift').selectedIndex=k;el('lift').onchange()}
   }

   for(let i=1;i<=16;i++){
     el('body').value=i;el('body').onchange()
     for(const o of el('tool').options)if(+o.value){el('tool').value=o.value;el('tool').onchange();el('toolSpent').onclick();assert(run('twist===-pi/2'));el('toolReady').onclick();assert(run('twist===0'));assert(el('scene').ink>100)}
     for(let level of [0,3]){
      el('tier').value=level;el('tier').onchange()
      const sel=el('slots').children[run('chosenSlot()')]
      for(let opt of sel.options)if(opt.value){
       let bits=run('needs['+(opt.value-1)+']&~affinity[num-1]')
       assert.equal(opt.disabled,run('side.includes('+opt.value+')')|| (level?!(bits&&!(bits&(bits-1))):bits!==0))
       if(!opt.disabled){sel.value=opt.value;sel.onchange();assert(el('scene').ink>100)}
      }
     }
   }
   console.log('Side tool turns and resets, 16 element bodies and graft selectors, 48 workshop models, all top selectors, all eligible evolutions and 4 Nexus states passed')
 }
}
