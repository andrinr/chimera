// Half-board cells C1 through E3. Pair each cell with its 180-degree reflection.
int landscape[5]={},claimed=0,visits[2]={};
Mask goals=0,water=0,peaks=0;
static Mask pairAt(int p){return bit(p)|bit(58-p);}
void valley(int key){
 #include "formats.inc"
 #include "bands.inc"
 if(key>=196560){
  int offset=key-196560;
  assert(offset/72<int(sizeof(bands)/sizeof(bands[0])));
  auto row=bands[offset/72];
  landscape[0]=row[1];landscape[3]=row[2];landscape[4]=row[3];
  int a=offset%72/8,b=offset%8;
  if(b>=a)b++;
  int n=0;
  for(int i=0;i<16;i++)if(i+13!=row[1]&&!((row[2]|row[3])&bit(i))){
   if(n==a)landscape[1]=13+i;
   if(n==b)landscape[2]=13+i;
   n++;
  }
  assert(n==9);
 }else{
 int v=(key%196560)*7919%196560;
 int outer[]={20,21,24,25,26,27};
 landscape[0]=outer[v%6];v/=6;
 Mask choices=(((1ULL<<29)-1)^((1ULL<<13)-1))^bit(landscape[0]);
 for(int i=1;i<5;i++){
   int n=16-i,j=v%n;v/=n;
   EACH(p,choices)if(!j--){landscape[i]=p;choices^=bit(p);break;}
 }
 for(int i=3;i<=4;i++)landscape[i]=1<<(landscape[i]-13);
 }
 goals=pairAt(landscape[0])|bit(29);
 water=peaks=0;
 EACH(i,landscape[3])water|=pairAt(i+13);
 EACH(j,landscape[4])peaks|=pairAt(j+13);
}
int pickup(int p)const{
 for(int i=1;i<=2;i++)if(bit(p)&pairAt(landscape[i])){
   int k=(i-1)*2+(p>29);return claimed&(1<<k)?-1:k;
 }
 return -1;
}
Mask access(int i)const{
 auto &a=u[i];int f=affinity[a.t];
 if(a.has(1))return board;
 return board&~(((f&2)||has(i,2)?0:water)|((f&4)||a.has(4)?0:peaks));
}
void capture(int i){
 auto &a=u[i];if(!live(i)||!a.t)return;
 int k=pickup(a.p);if(k<0)return;
 if(k<2){spark[a.s]++;if(priced())collected[a.s]++;}
 else if(a.h<maxhp[a.t])a.h=min(maxhp[a.t],a.h+2);else return;
 claimed|=1<<k;
}
