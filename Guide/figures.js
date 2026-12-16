// Orthographic miniatures. Render the equipped CAD once per configuration,
// including in the offline guide and on devices without hardware acceleration.
const Figures=(()=>{
 const meshes=new Map(),images=new Map(),pi=Math.PI;
 const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
 function mesh(key){
   if(!meshes.has(key)){
     const [xyz,faces]=FIGURES.items[key],paint=key.startsWith('b')&&key!=='base'?FIGURES.paint[+key.slice(1)-1]:null;
     meshes.set(key,{xyz:new Int16Array(bytes(xyz).buffer),faces:new Uint16Array(bytes(faces).buffer),
       colors:paint&&[bytes(paint[0]),paint[1],paint[2]]})
   }
   return meshes.get(key)
 }
 // Local coordinates relative to the foot of the body. Rotation order matches
 // the assembly viewer: Z turn, X stand-up, then Z around the station.
 function assemble(u,full){
   const [t,team,,life,mask,,,attack,graft,,locked,spent,closed]=u;
   const parts=[],white=0xfff9ed,clip=0xd2dfe9,trim=0x879eb4,base=team?0xd15d32:0x158e84;
   const part=(key,color=white,x=0,y=0,z=0,rx=0,rz=0,az=0)=>parts.push({key,color,x,y,z,rx,rz,az});
   if(!t){part('egg');return parts}
   if(full){
     part('base',base,0,0,-15.6);
     part('dial',base,0,0,-13.2,0,-life*pi/5);
     part('dial',base,0,0,-6.8,0,-attack*pi/5)
   }
   part('b'+t);
   if(t===12){part('lid',clip,0,-13.55,28,pi/2,closed?pi:0);part('pivot',trim,0,-17.25,28,-pi/2)}
   const [height,slots]=FIGURES.sites[t],rear=[2,12,13].includes(t),reserved=rear?slots.length-1:0;
   let next=0;
   for(let n=1;n<=24;n++){
     if(!(mask&(1<<n)))continue;
     const color=(locked&(1<<n))?trim:clip;
     if(KIT.side.includes(n)){
       const [angle,z]=KIT.stations[t],a=angle*pi/180;
       const rail=(key,c,r,rx,turn=0)=>part(key,c,r*Math.sin(a),-r*Math.cos(a),z,rx,turn,a);
       rail('shoe',trim,13.4,-pi/2);
       rail('p'+n,color,13.7,pi/2,spent?-pi/2:0);
       rail('pin',trim,17.2,-pi/2)
     }else{
       const special=!!(graft&(1<<n)),dir=special&&rear?-1:1,az=dir===1?0:pi;
       if((mask&graft)&&next===reserved)next++;
       const y=slots[special?reserved:next++];
       if(special)part('sleeve',trim,0,y+dir*1.55,height,pi/2,0,az);
       part('p'+n,color,0,y+dir*(special?-.30:1.55),height+(special?16.4:0),pi/2,0,az)
     }
   }
   return parts
 }
 function project(parts,yaw,tilt){
   let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
   const ct=Math.cos(tilt),st=Math.sin(tilt),c=Math.cos(yaw),s=Math.sin(yaw);
   const models=parts.map(({key,color,x,y,z,rx,rz,az})=>{
     const {xyz,faces,colors}=mesh(key),points=new Float32Array(xyz.length);
     const a=Math.cos(rx),b=Math.sin(rx),d=Math.cos(rz),e=Math.sin(rz),g=Math.cos(az+yaw),h=Math.sin(az+yaw);
     for(let i=0;i<xyz.length;i+=3){
       const X=xyz[i]/500,Y=xyz[i+1]/500,Z=xyz[i+2]/500;
       const u=X*d-Y*e,v=X*e+Y*d,w=v*a-Z*b;
       const across=u*g-w*h+x*c-y*s,lateral=u*h+w*g+x*s+y*c,up=v*b+Z*a+z;
       const down=-up*ct-lateral*st;
       points[i]=across;points[i+1]=down;points[i+2]=up*st-lateral*ct;
       left=Math.min(left,across);right=Math.max(right,across);
       top=Math.min(top,down);bottom=Math.max(bottom,down)
     }
     return {points,faces,color,colors}
   });
   return {left,right,top,bottom,models}
 }
 function raster(scene,size){
   const {models,left,right,top,bottom}=scene,scale=(size-6)/Math.max(right-left,bottom-top);
   const w=Math.ceil((right-left)*scale)+6,h=Math.ceil((bottom-top)*scale)+6;
   const zbuf=new Float32Array(w*h).fill(-Infinity),rgba=new Uint8ClampedArray(w*h*4);
   for(const {points:p,faces:f,color,colors} of models){
     for(let k=0;k<p.length;k+=3){p[k]=(p[k]-left)*scale+3;p[k+1]=(p[k+1]-top)*scale+3;p[k+2]*=scale}
     for(let j=0;j<f.length;j+=3){
       const A=f[j]*3,B=f[j+1]*3,C=f[j+2]*3;
       const x=p[A],y=p[A+1],z=p[A+2],X=p[B],Y=p[B+1],U=p[C],V=p[C+1];
       const dx=X-x,dy=Y-y,dz=p[B+2]-z,ex=U-x,ey=V-y,ez=p[C+2]-z;
       const nz=dx*ey-dy*ex;
       if(nz>=-1e-6)continue;
       const nx=dy*ez-dz*ey,ny=dz*ex-dx*ez,len=Math.hypot(nx,ny,nz);
       const key=(.5*nx+.73*ny-.47*nz)/len,fill=(-.82*nx+.33*ny-.46*nz)/len;
       const shade=.475+.505*Math.max(0,key)+.175*Math.max(0,fill)+.10*(1+nz/len)**3;
       const spec=38*Math.max(0,(.29*nx+.43*ny-.85*nz)/len)**16;
       const mark=colors?.[0][j/3],ink=mark?colors[mark]:color;
       const r=(ink>>16)*shade+spec,g=(ink>>8&255)*shade+spec,b=(ink&255)*shade+spec+6;
       const x0=Math.ceil(Math.min(x,X,U)),x1=Math.floor(Math.max(x,X,U));
       const y0=Math.ceil(Math.min(y,Y,V)),y1=Math.floor(Math.max(y,Y,V));
       for(let yy=y0;yy<=y1;yy++){
         let a=((x0-x)*ey-(yy-y)*ex)/nz,beta=((yy-y)*dx-(x0-x)*dy)/nz;
         for(let xx=x0;xx<=x1;xx++,a+=ey/nz,beta-=dy/nz){
           if(a<-.00001||beta<-.00001||a+beta>1.00001)continue;
           const i=yy*w+xx,depth=z+a*dz+beta*ez;
           if(depth<=zbuf[i])continue;
           zbuf[i]=depth;rgba[4*i]=r;rgba[4*i+1]=g;rgba[4*i+2]=b;rgba[4*i+3]=255
         }
       }
     }
   }
   // Contact shadows at sockets and between stacked parts, in screen space.
   const near=Math.max(1,Math.round(scale*.47)),far=near*3;
   for(let i=0;i<zbuf.length;i++){
     const z=zbuf[i];if(!isFinite(z))continue;
     let occlusion=0;
     for(const r of [near,far]){
       for(const di of [-r,r,-w*r,w*r,-w*r-r,-w*r+r,w*r-r,w*r+r]){
         const gap=zbuf[i+di]-z;
         if(gap>r*.45&&gap<scale*10)occlusion+=.032
       }
     }
     for(let c=0;c<3;c++)rgba[4*i+c]*=1-occlusion
   }
   return {w,h,rgba}
 }
 function render(u,full=false,turn=0){
   const rail=KIT.side.some(k=>u[4]&(1<<k)),station=rail?KIT.stations[u[0]][0]:0;
   // Keep the working side toward the viewer. A rear tool reads in profile.
   const yaw=(station===180?-1.05:station===90?-.60:station===-90?.60:.39)+turn*pi/2;
   return raster(project(assemble(u,full),yaw,full ? .31 : .37),full?500:232)
 }
 function src(u,full=false,turn=0){
   const key=[u[0],u[4],u[8]&u[4],u[10],u[11],u[12],full,turn,...(full?[u[1],u[3],u[7]]:[])].join();
   if(images.has(key))return images.get(key);
   const {w,h,rgba}=render(u,full,turn);
   const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
   canvas.getContext('2d').putImageData(new ImageData(rgba,w,h),0,0);
   const result=canvas.toDataURL();
   if(images.size>=48)images.delete(images.keys().next().value);
   images.set(key,result);return result
 }
 return {src,render,assemble}
})();
