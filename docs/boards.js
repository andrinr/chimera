// Board 0 is the original setup. The remaining IDs encode terrain and pickups.
const Boards=(()=>{
 const bit=k=>1<<(k-13);
 const swapZero=(s,n)=>n===0?s.swap:n===s.swap?0:n;
 const spec=slug=>layouts.find(s=>s.name.toLowerCase()===slug);
 const valid=(s,n)=>!!s&&Number.isInteger(n)&&n>=0&&n<s.total;
 const encoded=(s,n)=>{if(!valid(s,n))throw RangeError('Board number');return s.key+n*100};
 const decode=key=>{
   for(const s of layouts){
     const n=(key-s.key)/100;
     if(valid(s,n))return [s,n];
   }
   return [null,0]
 };
 const free=(s,o,w,m)=>s.half.filter(k=>k!==o&&!((w|m)&bit(k)));
 const band=(s,n)=>s.bands[Math.floor(swapZero(s,n)/s.span)];
 function at(s,n){
    if(!valid(s,n))throw RangeError('Board number');
    const p=swapZero(s,n)%s.span,[o,w,m]=band(s,n),cells=free(s,o,w,m);
    const spark=cells.splice(Math.floor(p/(cells.length-1)),1)[0];
    return [o,spark,cells[p%cells.length],w,m,0]
 }
 const index=new Map();
 function number(s,[o,spark,spring,w,m]){
    if(!index.has(s))index.set(s,new Map(s.bands.map(([a,b,c],i)=>[[a,b,c].join(),i])));
    const j=index.get(s).get([o,w,m].join());
    if(j==null)return -1;
    const cells=free(s,o,w,m),u=cells.indexOf(spark);
    if(u<0)return -1;
    cells.splice(u,1);
    const v=cells.indexOf(spring);
    return v<0?-1:swapZero(s,j*s.span+u*cells.length+v);
 }
 function move(s,n,a,b){
    if(!s.half.includes(a)||!s.half.includes(b))return -1;
    const val=at(s,n);
    for(let j=0;j<3;j++)val[j]=val[j]===a?b:val[j]===b?a:val[j];
    for(let j=3;j<=4;j++)if(!!(val[j]&bit(a))!==!!(val[j]&bit(b)))val[j]^=bit(a)|bit(b);
    const next=number(s,val);
    return next===n?-1:next
 }
 function shuffle(s,n,gap){
    const last=Math.floor(swapZero(s,n)/s.span),pool=[];
    for(const [i,b] of s.bands.entries())if(i!==last&&(!gap||b[3]===gap))pool.push(i);
    return swapZero(s,pool[Math.floor(Math.random()*pool.length)]*s.span+Math.floor(Math.random()*s.span))
 }
 return {spec,valid,encoded,decode,at,band,number,move,shuffle};
})();
