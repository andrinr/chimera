int action=0,victim=-1,origin=-1;
void log(int actor,int event) const{
 printf("[%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,[",r,event,actor,actor<0?-1:victim,actor<0?-1:origin,hp[0],hp[1],count(0),count(1),spark[0],spark[1],summons[0],summons[1],finish?finish:int(min(hp[0],hp[1])<=0));
 for(int i=0;i<n;i++){
  auto a=u[i];
  printf("%s[%d,%d,%d,%d,%lld,%d,%d,%d,%lld,%d,%lld,%d,%d]",i?",":"",a.t,a.s,a.p,a.h,(long long)a.m,a.ready,a.poison,live(i)?power(i):0,(long long)(a.m&evolved[a.t]),a.rider,(long long)a.lock,a.spent,a.oracle);
 }
 printf("],[%d,%d,%d,%d,%d,%d]]\n",landscape[0],landscape[1],landscape[2],landscape[3],landscape[4],claimed);
}
