// CHIMERA 0.8. Shared rules for design.cpp, browser.cpp and record.cpp.
#ifdef WEB_GAME
#include "web.hpp"
#else
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#endif
using namespace std;
using Mask=uint64_t;
Mask bit(int x){return 1ULL<<x;}
#define EACH(j,mask) for(Mask bits_##j=(mask),j=0;bits_##j && ((j=__builtin_ctzll(bits_##j)),true);bits_##j&=bits_##j-1)
#include "catalog.inc"
int d[59][59],base[2]={3,55};
Mask around[59],entry[2],all=(1ULL<<59)-1,board;
int originalA[CREATURES+1],originalH[CREATURES+1];bool savedStats=false;
void init(){
 for(int i=0;i<=CREATURES;i++){
  if(!savedStats){originalA[i]=atk[i];originalH[i]=maxhp[i];}
  else{atk[i]=originalA[i];maxhp[i]=originalH[i];}
 }
 savedStats=true;
 all=(1ULL<<59)-1;entry[0]=entry[1]=0;for(auto &x:around)x=0;
 int x[59],y[59],n=0;
 for(int r=0;r<9;r++)for(int c=0;c<7-r%2;c++,n++){
  x[n]=2*c+r%2;y[n]=r;if(r==1||r==7)entry[r==7]|=bit(n);}
 assert(n==59);
 for(int i=0;i<n;i++)for(int j=0;j<n;j++){
 int dy=abs(y[i]-y[j]);d[i][j]=max(dy,(abs(x[i]-x[j])+dy)/2);
 if(d[i][j]==1)around[i]|=bit(j);}

 board=all^bit(3)^bit(55);
}
Mask flood(Mask a,int steps,Mask free){
 while(steps--){Mask b=0;EACH(j,a)b|=around[j]; a|=b&free;}return a;}

struct Unit{
 int t=0,s=0,p=0,h=0,kills=0,rider=-1;Mask m=0,lock=0;
 bool spent=false,ready=true,poison=false,oracle=false,react=false,revived=false;
 bool has(int a)const{return (m&~lock)&bit(a);}
 int space()const{return slots[t]-__builtin_popcountll(m&~SIDE);}
};
struct Record{int hp=0,pieces=0,mat=0,threat=0,seals=0;};
constexpr int CAPACITY=320;
#include "support.inc"
struct Game{
#ifdef WEB_GAME
 // Visual events are checkpointed with the match. A duel has two blows,
 // at most one spike and one bonus hit. Capture hits before saves/healing.
 int actionCell=-1,actionRoute=0,hitCount=0,hitId[4]={},hitAmount[4]={};
 int intercept[2]={-1,-1};
#endif
 // Keep the old recordings deterministic until the player takes over.
 bool currentRules()const{
#ifdef WEB_GAME
   return drafts<6 && modern>=2;
#elif defined(REPLAY)
   return false;
#else
   return drafts<6;
#endif
 }
 // Modes 0–2 preserve the recordings. 3 expires pickups, 4 carries once,
 // 5 banks unused pickups. All three new modes share activation prices.
 bool priced()const{
#ifdef WEB_GAME
   return drafts<6&&modern>=3;
#elif defined(REPLAY)
   return false;
#else
   return drafts<6;
#endif
 }
 int collected[2]={};
 int carry(int side)const{
#ifdef WEB_GAME
   if(modern==3)return 0;
#endif
   return priced()?min(spark[side],collected[side]):0;
 }
 void refreshSparks(){
   for(int s:{0,1}){
     int keep=carry(s);
     spark[s]=(priced()&&drafts==3?1:2)+keep;
     collected[s]=0;
#ifdef WEB_GAME
     if(modern==5)collected[s]=keep;
#endif
   }
 }
 // A rotor and a guard ring belong to their physical part, even on the ground.
 Mask usedThisRound=0;
 void refresh(){
   usedThisRound=0;
   for(int i=0;i<n;i++){auto &a=u[i];a.ready=true;a.react=a.oracle=a.spent=false;}
 }
 void guard(Unit &a){a.react=true;usedThisRound|=bit(12);}
#ifdef SUPPORT_TEST
 int subject,seat,pickRound,prefer,available=0,got=0,casts=0,self=0,distant=0,acted=0;
#endif
 int drafts=6,cap=15;
 int summons[2]={},previous=0,changes=0,changesLate=0,closeRounds=0,firstLeader=0;
#ifdef REPLAY
 #include "record.inc"
#endif
 int misses=0,fits=0;
 Mask allowed[CREATURES+1]={};
 Mask legal(int t,Mask m)const{return m&allowed[t]&((t==4||t==12)?~SIDE:~Mask(0));}
 Mask availableFor(const Unit &a,Mask m)const{
   return legal(a.t,m)&((a.space()?~SIDE:0)|((a.m&SIDE)?0:SIDE));
 }
 int installs=0,triggers=0;
 void fire(Unit &a){a.spent=true;usedThisRound|=a.m&SIDE;triggers++;}
 void attach(Unit &a,Mask m){assert(availableFor(a,m)==m&&m);a.m|=m;installs+=bool(m&SIDE);
   if(currentRules()){
    if(m&SIDE)a.spent=bool(usedThisRound&m);
    if(m&bit(12))a.react=bool(usedThisRound&m);
    // A locked part stays locked through dusk, even after salvage.
    for(int k=0;k<n;k++)if(!live(k))a.lock|=u[k].lock&m;
   }}
 uint64_t seed; int style[2],r=0,n=0,hp[2]={15,15},spark[2],first[2]={},finish=0;
 int taken[2]={},pick[2]; Mask occupied=0,used=LOCKED_UNITS,parts=LOCKED_PARTS,stock[2]={},loot[59]={};Unit u[CAPACITY];
  int dealt[2]={}; int bouts=0,acts=0,strikes=0,sealDmg=0,direct=0;
 double rand01(){seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;return (seed>>11)*0x1p-53;}
 int who(int p)const{for(int i=0;i<n;i++)if(u[i].h>0&&u[i].p==p)return i;return -1;}
 int spawn(int t,int s,int p){
  assert((board&bit(p))&&!(occupied&bit(p))&&n<CAPACITY);
  occupied|=bit(p);u[n]={t,s,p,maxhp[t]};return n++;}
 bool live(int i)const{return u[i].h>0&&u[i].p>=0;}
 bool near(int i,int j)const{return i!=j&&live(j)&&d[u[i].p][u[j].p]==1;}
 bool has(int i,int a)const{
  if(u[i].has(a))return true;
  if(!(bit(a)&(bit(2)|bit(5)|bit(7)|bit(9)|bit(13)|bit(18))))return false;
  for(int j=0;j<n;j++)if(u[j].t==3&&u[i].s==u[j].s&&near(i,j)&&u[j].has(a))return true;
  return false;}
 int power(int i)const{
  auto &a=u[i];int v=atk[a.t]+has(i,13)+a.kills+(a.rider>=0)+(a.t==11?a.space():0)+2*(a.t==16&&bool(bit(a.p)&goals));
  if(has(i,18))for(int j=0;j<n;j++)if(near(i,j)&&u[j].s==a.s){v++;break;}
  return v;}
 int count(int s)const{int c=0;for(int i=0;i<n;i++)if(live(i)&&u[i].s==s&&u[i].t>0&&(goals&bit(u[i].p)))c++;return c;}
 void move(int i,int p){
  assert((board&bit(p))&&(p==u[i].p||!(occupied&bit(p))));
  occupied=(occupied^bit(u[i].p))|bit(p);u[i].p=p;}
 int cheap(Mask m){
  for(int j:{19,20,22,6,5,1,4,24,21,3,2,11,12,23,15,16,9,14,18,17,13,8,7,10})if(m&bit(j))return j;
  return m?__builtin_ctzll(m):0;}
 void hurt(int i,int damage){
  auto &a=u[i];if(!live(i)||!damage)return;
#ifdef WEB_GAME
  if(eventId==13&&hitCount<4){
    hitId[hitCount]=i;hitAmount[hitCount++]=damage;
  }
#endif
  a.h-=damage;if(a.h>0)return;
  int pay=a.has(10)?10:a.h>=-1?cheap(a.m&~a.lock):0;
#ifdef WEB_GAME
  if(pay&&reactionSeat>=0){
   int items[32],size=0;
   EACH(m,a.m&~a.lock)if(a.h>=-1||m==10)items[size++]=m;
   pay=ask(Save,a.s,i,-1,a.h,pay,items,size);
   if(pay<0)pay=0;
  }
#endif
  if(pay){
    if(currentRules()){
     evolved[a.t]&=~bit(pay);
     if(bit(pay)&SIDE)a.spent=false;
    }
    a.m^=bit(pay);a.h=pay==10?2:1;return;}
  if(currentRules())evolved[a.t]=0;
  loot[a.p]|=a.m;a.m=0;a.h=0;occupied^=bit(a.p);
  for(int j=0;j<n;j++)if(live(j)&&u[j].t==2)u[j].kills=min(3,u[j].kills+1);
  if(a.rider>=0){auto &b=u[a.rider];Mask free=around[a.p]&access(a.rider)&~occupied;
   if(free){b.p=__builtin_ctzll(free);occupied|=bit(b.p);b.ready=false;}else {b.h=0;loot[a.p]|=b.m;b.m=0;}
   a.rider=-1;}
 }
 void duel(int i,int j){
  bouts++;bool spike=u[j].has(15),hit[CAPACITY]={};
  struct Blow{int to,amount;bool venom;};
  auto aim=[&](int a,int b){
   int target=b;
#ifdef WEB_GAME
   if(reactionSeat>=0){
    int guards[CAPACITY],num=0,def=-1;
    for(int k=0;k<n;k++)if(near(b,k)&&u[k].s==u[b].s&&u[k].has(12)&&!u[k].react){
     guards[num++]=k;
     if(def<0&&u[b].h<=power(a)&&u[k].h>u[b].h)def=k;
    }
    int g=ask(Guard,u[b].s,b,a,power(a),def,guards,num);
    if(g>=0){target=g;guard(u[g]);}
   }else
#endif
   for(int k=0;k<n;k++)if(near(b,k)&&u[k].s==u[b].s&&u[k].has(12)&&!u[k].react&&u[b].h<=power(a)&&u[k].h>u[b].h){
    target=k;guard(u[k]);break;}
#ifdef WEB_GAME
   if(target!=b)intercept[b==i?0:1]=target;
#endif
   return Blow{target,max(0,power(a)-has(target,7)),u[a].has(14)};};
  auto land=[&](int a,Blow b){if(b.amount){hurt(b.to,b.amount);hit[a]=true;if(b.venom)u[b.to].poison=true;}};
  if(u[i].has(8)==u[j].has(8)){auto x=aim(i,j),y=aim(j,i);land(i,x);land(j,y);}
  else {int a=u[i].has(8)?i:j,b=a==i?j:i;land(a,aim(a,b));if(live(b))land(b,aim(b,a));}
  if(spike)hurt(i,1);
  for(int k:{i,j})if(live(k)&&hit[k]&&u[k].has(16))u[k].h=min(maxhp[u[k].t],u[k].h+1);
 }
#include "evolve.inc"
#include "valley.inc"
#ifdef OPENING_TEST
 void opening(int lead);
#endif
 void draft(int lead){
#ifdef OPENING_TEST
  extern int openingRounds();
  if(r<=openingRounds()){opening(lead);return;}
#endif
  // Snake draft with stochastic valuations. Both sides pick a species first.
  const double val[]={0,3.0,4.2,3.8,2.6,2.7,5,2.4,3.2,4,3.3,4.5,3.5,3.3,3.1,3.8,3.8};
  const double part[]={0,2.9,4,3.6,2.5,2,2,5,4.4,3.8,4.7,2,2.6,4.3,3.5,3.2,3.3,3,3.5,2,2,2.2,1.5,3,2.2};
  for(int s:{lead,1-lead}){
   double best=-1;
   for(int t=1;t<=CREATURES;t++)if(!(used&bit(t))){
    double q=(t<=16?val[t]:3.5)+5.5*rand01()+.45*(style[s]==0)*(atk[t]>=3)+.85*(style[s]==1&&t==16);
    if(q>best){best=q;pick[s]=t;}}
#ifdef WEB_GAME
   if(s==manual&&creature&&!(used&bit(creature)))pick[s]=creature;
   if(s==lead)firstDraft=pick[s];
#endif
#ifdef SUPPORT_TEST
   if(s==seat&&r==pickRound&&!(used&bit(subject))){
     available=1;
     if(prefer)pick[s]=subject;
     got=pick[s]==subject;
   }
#endif
   used|=bit(pick[s]);taken[s]|=bit(pick[s]);if(r==1)first[s]=pick[s];}
  for(int s:{1-lead,lead}){
   double best=-100;int a=0;
   for(int m=1;m<=UPGRADES;m++)if(!(parts&bit(m))){
    double q=(m<=24?part[m]:3.)+6*rand01()+1.4*(m==17&&style[s]==0)+.8*(m==2&&pick[s]==6);
    {
     bool ok=legal(pick[s],bit(m));
     for(int j=0;j<n&&!ok;j++)if(live(j)&&u[j].s==s&&draftOptions(u[j],bit(m)))ok=true;
     if(!ok)q-=20;
    }
    if(q>best){best=q;a=m;}}
#ifdef WEB_GAME
   if(s==manual&&gear&&!(parts&bit(gear)))a=gear;
   if(s!=lead)firstGear=a;
#endif
   parts|=bit(a);stock[s]|=bit(a);}
  for(int s:{lead,1-lead}){
   int p=-1;double best=-1e6;auto free=entry[s]&~occupied;if(!free)free=board&~occupied&~(water|peaks);
   EACH(x,free){double q=-10*d[x][base[s]]*int(!(entry[s]&~occupied))-.4*d[x][base[1-s]]+rand01()*2;
    if(q>best){best=q;p=x;}}
#ifdef WEB_GAME
   if(s==manual&&cell>=0&&(bit(cell)&free)&&((entry[s]&free)||d[cell][base[s]]==d[p][base[s]]))p=cell;
#endif
   int newest=spawn(pick[s],s,p),target=-1;best=-1e5;
   for(int j=0;j<n;j++)if(live(j)&&u[j].s==s&&draftOptions(u[j],stock[s])){
    double q=rand01()*3+(j==newest)*2+(u[j].m==0)*1.5+.3*power(j)-(u[j].t==11);
    if(q>best){target=j;best=q;}}
#ifdef WEB_GAME
   if(s==manual){
     if(install&&receiver>=0&&receiver<n&&u[receiver].s==s&&live(receiver)&&(stock[s]&draftOptions(u[receiver],bit(install)))){
       draftFit(u[receiver],bit(install));
     }else misses++;
     continue;
   }
#endif
   if(target>=0&&stock[s]){Mask opts=draftOptions(u[target],stock[s]);Mask m=opts&-opts;draftFit(u[target],m);}else misses++;}
 }
 int loss(int amount,int owner,bool ownsSeal)const{return ownsSeal?amount:min(1,amount);}
 int choose(int s){
  int a=-1;double best=-1;
  for(int i=0;i<n;i++)if(live(i)&&u[i].s==s&&u[i].ready){
   double q=3*rand01()+2*(d[u[i].p][base[1-s]]<=3)+.5*power(i);
   for(int j=0;j<n;j++)if(near(i,j)&&u[j].s!=s)q+=1;
   if(q>best){a=i;best=q;}}
  return a;}
 void act(int i){
   int p=u[i].p;resolve(i);
#ifdef WEB_GAME
   if(manual==u[i].s&&forceIndex<0)return;
#endif
   if(live(i)&&u[i].p!=p){
    visits[0]+=bool(water&bit(u[i].p));visits[1]+=bool(peaks&bit(u[i].p));
   }
   if(!currentRules()||min(hp[0],hp[1])>0)capture(i);
 }
 void resolve(int i){
  auto &a=u[i];int s=a.s,e=1-s,pol=style[s],start=a.p,attack=power(i);a.ready=false;
  Mask free=board&~occupied,path=access(i)&free, normal=flood(bit(start),(a.t==6?1:2)+has(i,2),a.has(1)&&!a.spent?(currentRules()?board:all):path)&(free|bit(start));
  Mask reach=a.t!=6?flood(normal,1,path):normal;
  if(a.has(3)&&spark[s]){EACH(x,normal)for(int y=0;y<59;y++)if(d[x][y]<=3&&(path&bit(y)))reach|=bit(y);}
  int dest=start,type=0,target=-1,aux=-1;
  double best=-1e5;
  const double rush[]={1.7,.54,.69,1},hold[]={1.0,4.1,1.8,2.6},hunt[]={.62,.91,1.64,1};
  EACH(x,reach){
   bool seal=a.t&&(goals&bit(x));int dist=d[x][base[e]];
   int ds=min({d[x][landscape[0]],d[x][29],d[x][58-landscape[0]]});
   double score=(seal?(hold[pol]+(a.t==16)):0)-rush[pol]*dist*.63-(pol==1?.6:.22)*ds;
   int bonusTile=pickup(x);
   if(a.t&&bonusTile>=0)score+=bonusTile<2?.74:1.12*min(2,maxhp[a.t]-a.h);
   if(!a.t)score=-.4*d[x][base[s]];
   if(pol==2)score-=.4*d[x][base[s]];
   auto offer=[&](double bonus,int k,int j=-1,int l=-1){
    // Non-normal destinations are Dash or Burrow. Neither leaves an action.
    if(priced()&&!spark[s]&&(!(normal&bit(x))||(k>=3&&k<=12))){rand01();return;}
#ifdef WEB_GAME
    if(manual==s){
     if(k==2||k==9||k==10){
      Mask available=k==2?availableFor(a,loot[j]):k==9?availableFor(u[j],stock[s]):u[j].m&~u[j].lock;
      EACH(m,available)addOption(x,k,j,m);
     }else if(k==5){
      EACH(y,around[x]&(free|bit(start))&~(water|peaks))addOption(x,k,y,-1);
     }else if(k==11){
      EACH(y,around[x]&around[u[j].p]&access(j)&(free|bit(start)))addOption(x,k,j,y);
     }else addOption(x,k,j,l);
    }
#endif
    double val=score+bonus+rand01()*1.35;
    if(val>best){best=val;type=k;dest=x;target=j;aux=l;}};
   offer(0,0);
   if(!(normal&bit(x)))continue;
   int hit=attack+(a.t==16?2*(int(seal)-int(bool(goals&bit(start)))):0);
   if(dist==1&&hit+a.has(17)>0){
    int damage=loss(hit+2*a.has(17),s,count(s)-int(a.t&&bool(bit(start)&goals))+int(seal)>0);
    if(damage)offer(damage*(1.15+.7*rush[pol])+(damage>=hp[e]?100:0),1);}
   if(availableFor(a,loot[x]))offer(2.7,2,x);
   int ability=a.t;
   if(a.t==4){
    for(int q=0;q<n;q++)if(live(q)&&u[q].s==e&&d[x][u[q].p]<=1+a.has(20)){
     int t=u[q].t;
     if(t==1||t==5||t==7||t==10||t==12||t==13||t==15){ability=t;break;}
    }}
   if(drafts<6&&a.t==12&&(iriMode&2)&&(!(iriMode&4)||seal)&&!a.oracle&&spark[s])
      offer(1.95+int(d[x][base[e]]<=3),6,i);
   if(drafts<6&&a.t==13&&(yarrowMode&2)&&spark[s]&&a.h<maxhp[a.t])
      offer(1.65*min(2,maxhp[a.t]-a.h),7,i);
   if(ability==10)for(int y=0;y<59;y++)if(availableFor(a,loot[y]))offer(2.65,2,y);
   if(a.has(21)&&hp[s]<cap&&d[x][base[s]]==1)offer(2,3);
   if(a.has(23)&&a.h<maxhp[a.t])offer(1.65,4,i);
   if(ability==1){
    int k=0;for(int j=0;j<n;j++)k+=live(j)&&u[j].t==0&&u[j].s==s;
    Mask empty=around[x]&(free|bit(start))&~(water|peaks);
    if(k<2&&empty)offer(2.85,5,__builtin_ctzll(empty));}
   for(int j=0;j<n;j++)if(j!=i&&live(j)){
    auto &b=u[j];int gap=d[x][b.p];if(gap>2)continue;
    bool close=gap==1,in=close||a.has(20);
#ifdef WEB_GAME
    if(manual==s&&close){
     if((!priced()||spark[s])&&a.has(4)&&(access(i)&bit(b.p))&&(access(j)&bit(x))&&!(b.s!=s&&has(j,5))&&!(b.s!=s&&(bit(b.p)&goals)&&!seal))addOption(x,12,j,-1);
     if(b.s==s&&a.has(6)){
       EACH(y,(free|bit(start))&access(j))if(y!=x&&d[x][y]<=2&&(!b.t||has(j,5)||(goals&bit(b.p))||!(goals&bit(y))))addOption(x,14,j,y);
     }
     if(b.s!=s&&max(0,hit-has(j,7))==0&&b.t)addOption(x,13,j,-1);
    }
#endif
    if(b.s==s){
     if((in||(drafts<6&&(iriMode&1)))&&ability==12&&b.t!=12&&!b.ready&&spark[s]&&!a.oracle)offer(2.5+power(j),6,j);
     if((in||(drafts<6&&(yarrowMode&1)))&&ability==13&&b.h<maxhp[b.t])offer(1.8*min(2,maxhp[b.t]-b.h),7,j);
     if(close&&a.has(23)&&(b.poison||b.h<maxhp[b.t]))offer(1.7,4,j);
     if(in&&ability==5&&b.rider<0&&a.rider<0&&b.t)offer(2.15,8,j);
     if(close&&a.has(6)&&b.t&&!has(j,5)&&!(goals&bit(b.p))){
      EACH(z,goals)if(z!=x&&d[x][z]<=2&&((free|bit(start))&bit(z)))offer(3.4,14,j,z);}
     if(close&&a.has(22)&&availableFor(b,stock[s]))offer(2,9,j);
     continue;}
    if(in&&ability==7&&(b.m&~b.lock))offer(2.45,10,j);
    if(ability==15&&gap==2&&!has(j,5)){
     Mask pull=around[x]&around[b.p]&access(j)&(free|bit(start));
     if(pull)offer(1+3*bool(goals&bit(b.p)),11,j,__builtin_ctzll(pull));}
    if(!close)continue;
    if((!priced()||spark[s])&&a.has(4)&&(access(i)&bit(b.p))&&(access(j)&bit(x))&&!has(j,5)&&(bit(b.p)&goals)&&!seal)offer(3.7,12,j);
    int damage=max(0,hit-has(j,7)),ret=max(0,power(j)-has(i,7));
    bool kill=damage>=b.h&&!(b.has(10)||((b.m&~b.lock)&&damage-b.h<=1));
    double gain=.8*min(damage,b.h)+kill*(2.8+2*bool(goals&bit(b.p)))+1.45*(damage>=b.h&&!kill)+
     1.7*(d[b.p][base[s]]<=2)+.6*(a.has(14)&&damage>0)-.43*ret-1.8*(ret>=a.h&&!a.m);
    if(damage||b.t==0)offer(gain*hunt[pol],13,j);
   }
  }
#ifdef WEB_GAME
  if(s==manual){
   if(forceIndex<0)return;
   assert(forceIndex<total);
   Choice pick=options[forceIndex];dest=pick.p;type=pick.event;target=pick.target;aux=pick.aux;
  }
  actor=i;eventId=type;victim=target;origin=start;
#endif
#ifdef WEB_GAME
  route=(normal&bit(dest))?0:(a.t!=6&&(around[dest]&normal))?1:2;
  actionCell=dest;actionRoute=route;hitCount=0;intercept[0]=intercept[1]=-1;
#endif
  // Pay before responses or pickup, including an Act cancelled by Mirror.
  if(priced()){
   if(!(normal&bit(dest))||(type>=3&&type<=12)){assert(spark[s]>0);spark[s]--;}
  }else if(!(normal&bit(dest))&&!(a.t!=6&&(around[dest]&normal))){assert(a.has(3)&&spark[s]>0);spark[s]--;}
  if(dest!=start&&a.has(1)&&!a.spent)fire(a);
  move(i,dest);
#ifdef WEB_GAME
  // Pick before the Nexus strike so the vacated seal counts. After other
  // actions, re-check the destination and never displace an action target.
  int candidates[CAPACITY],nc=0;
  if(a.t==8&&start!=dest&&reactionSeat>=0)
   for(int j=0;j<n;j++)if(live(j)&&i!=j&&u[j].s==s&&d[start][u[j].p]==1)candidates[nc++]=j;
  auto follow=[&](){
   if(!live(i)||(occupied&bit(start)))return;
   int opts[CAPACITY],size=0,pick=-1;
   for(int k=0;k<nc;k++){
    int j=candidates[k];
    if(!live(j)||!(access(j)&bit(start)))continue;
    if(currentRules()&&type==12&&j==target&&u[j].p==dest)continue;
    opts[size++]=j;
    if(pick<0&&type<=1&&(normal&bit(dest))&&!(goals&bit(u[j].p))&&
       ((goals&bit(start))||d[start][base[e]]<d[u[j].p][base[e]]))pick=j;
   }
   int j=ask(Follow,s,i,-1,start,pick,opts,size);
   if(j>=0)move(j,start);
  };
  if(reactionSeat>=0){
   if(type<=1&&nc)follow();
   if(start!=dest&&(normal&bit(dest))&&type<=1&&a.has(24)&&!a.spent){
    int steps[36],size=0;
    for(int j=0;j<n;j++)if(near(i,j)&&u[j].s==s&&u[j].t&&!(goals&bit(u[j].p))){
     EACH(x,around[u[j].p]&board&~occupied&goals)steps[size++]=j*64+x;
    }
    if(size){int step=ask(Bell,s,i,-1,0,steps[0],steps,size);
     if(step>=0){fire(a);move(step/64,step%64);}}
   }
  }else
#endif
  // Original automatic policy for unattended matches and saved replays.
  if(start!=dest&&(normal&bit(dest))&&type<=1){
   if(a.t==8)for(int j=0;j<n;j++)if(live(j)&&j!=i&&u[j].s==s&&(access(j)&bit(start))&&d[start][u[j].p]==1&&!(goals&bit(u[j].p))&&
       ((goals&bit(start))||d[start][base[e]]<d[u[j].p][base[e]])){move(j,start);break;}
   if(a.has(24)&&!a.spent){
    // Ring only when an ally can use the free step.
    for(int j=0;j<n;j++)if(near(i,j)&&u[j].s==s&&u[j].t&&!(goals&bit(u[j].p))){
     Mask step=around[u[j].p]&board&~occupied&goals;
     if(step){fire(a);move(j,__builtin_ctzll(step));break;}}}
  }
#ifdef REPLAY
  action=type;victim=target;origin=start;
#endif
#ifdef SUPPORT_TEST
  if(s==seat&&a.t==subject){
    acted++;
    if(type==6||type==7){casts++;self+=target==i;distant+=d[dest][u[target].p]==2;}
  }
#endif
  if(type>=2&&type<=12)acts++;
  if(type==10||type==11||type==12){auto &b=u[target];if(b.has(11)&&!b.spent&&spark[e]&&(!currentRules()||b.s==e)
#ifdef WEB_GAME
    &&(!modern||b.s==e)&&togglePart(Reflect,e,target,i,11)>0
#endif
   ){spark[e]--;fire(b);
#ifdef WEB_GAME
    if(nc)follow();
#endif
#ifdef WEB_GAME
    eventId=15;
#endif
#ifdef REPLAY
    action=15;
#endif
    return;}}
  switch(type){
   case 1:{int v=loss(power(i)+2*a.has(17),s,count(s)>0);dealt[s]+=v;hp[e]-=v;direct+=v;strikes++;break;}
   case 2:{Mask opts=availableFor(a,loot[target]);Mask m=aux>0?bit(aux):opts&-opts;loot[target]^=m;attach(a,m);break;}
   case 3:hp[s]++;break;
   case 4:u[target].poison=false;u[target].h=min(maxhp[u[target].t],u[target].h+1);break;
   case 5:spawn(0,s,target);break;
   case 6:if(!priced())spark[s]--;u[target].ready=true;a.oracle=true;break;
   case 7:if(!priced()&&target==i)spark[s]--;u[target].h=min(maxhp[u[target].t],u[target].h+2);break;
   case 8:occupied^=bit(a.p);a.p=-1;u[target].rider=i;break;
   case 9:{Mask opts=availableFor(u[target],stock[s]);Mask m=aux>0?bit(aux):opts&-opts;stock[s]^=m;attach(u[target],m);break;}
   case 10:u[target].lock|=bit(aux>0?aux:cheap(u[target].m&~u[target].lock));break;
   case 11:move(target,aux);break;
   case 12:swap(a.p,u[target].p);break;
   case 13:duel(i,target);break;
   case 14:move(target,aux);break;
  }
  if(type==13&&live(i)&&live(target)&&a.has(19)&&spark[s]&&!a.spent){
#ifdef WEB_GAME
   if(togglePart(ExtraHit,s,i,target,19)>0)
#endif
   {fire(a);spark[s]--;hurt(target,1);}
  }
  // A lethal strike ends play before optional steps or pickups.
  if(currentRules()&&hp[e]<=0)return;
  if((type==1||type==13)&&a.t==14&&live(i)){
   Mask steps=around[a.p]&board&~occupied;
#ifdef WEB_GAME
   if(reactionSeat>=0){
    steps&=access(i);
    int opts[6],size=0;
    EACH(x,steps)opts[size++]=x;
    int step=ask(Glide,s,i,-1,0,(steps&goals)?__builtin_ctzll(steps&goals):-1,opts,size);
    if(step>=0)move(i,step);
   }else
#endif
   if(steps&goals)move(i,__builtin_ctzll(steps&goals));}
#ifdef WEB_GAME
  if(nc&&type>=2)follow();
#endif
 }
 void reinforcement(int lead){
  for(int side:{lead,1-lead}){
   bool hasAdult=false;
   for(int i=0;i<n;i++)if(live(i)&&u[i].s==side&&u[i].t)hasAdult=true;
   if(hasAdult||summons[side]>=1)continue;
   Mask free=entry[side]&~occupied;if(!free)free=board&~occupied&~(water|peaks);
   int t=0;for(int j=1;j<=CREATURES;j++)if(!(used&bit(j))&&(!t||atk[j]*2+maxhp[j]>atk[t]*2+maxhp[t]))t=j;
   if(!t||!free)continue;
   int dst=-1;EACH(x,free)if(dst<0||d[x][base[side]]<d[dst][base[side]]||(d[x][base[side]]==d[dst][base[side]]&&d[x][base[1-side]]<d[dst][base[1-side]]))dst=x;
#ifdef WEB_GAME
   if(side==manual){
    if(creature&&!(used&bit(creature)))t=creature;
    if(cell>=0&&(free&bit(cell))&&((entry[side]&free)||d[cell][base[side]]==d[dst][base[side]]))dst=cell;
   }
#endif
   used|=bit(t);summons[side]++;spawn(t,side,dst);
  }
 }
 void snapshot(){
  int margin=hp[0]-hp[1],sign=(margin>0)-(margin<0);
  if(sign&&previous&&sign!=previous){changes++;if(r>=drafts)changesLate++;}
  if(sign)previous=sign;
  if(!firstLeader&&sign)firstLeader=sign;
  if(r>=5&&abs(margin)<=2)closeRounds++;

 }
 void scoreRound(){
    for(int i=0;i<n;i++)if(live(i)&&u[i].poison){hurt(i,1);u[i].poison=false;}
    for(int i=0;i<n;i++)if(live(i)&&has(i,9))u[i].h=min(maxhp[u[i].t],u[i].h+1);
    for(int i=0;i<n;i++){
     auto &a=u[i];a.lock=0;
     if(a.t==9&&a.h==0&&!a.revived&&(entry[a.s]&~occupied)){
      a.p=__builtin_ctzll(entry[a.s]&~occupied);a.h=2;a.revived=true;
#ifdef WEB_GAME
      if(modern)a.ready=false;
#endif
      occupied|=bit(a.p);}}
    for(int t=0;t<2;t++){int v=count(t);hp[1-t]-=v;sealDmg+=v;}
    if(min(hp[0],hp[1])<=0)finish=2;
    else if(drafts<6 && !occupied && summons[0] && summons[1])finish=3;
 }
 int startGap=0;
 int play(int stop){
  for(;r<stop;){
   startGap=abs(hp[0]-hp[1]);r++;dealt[0]=dealt[1]=0;
   int lead=(r+1)%2;refreshSparks();
   refresh();
   if(r<=drafts)draft(lead);
   if(r>drafts)reinforcement(lead);
#ifdef REPLAY
   log(-1,20);
#endif
    int s=1-lead;
   while(true){
    int i=choose(s);if(i<0){s=1-s;i=choose(s);if(i<0)break;}
    act(i);
#ifdef REPLAY
    log(i,action);
#endif
    if(min(hp[0],hp[1])<=0){finish=1;break;}s=1-s;}
   if(!finish){
    scoreRound();
   }
#ifdef REPLAY
   if(finish!=1)log(-1,22);
#endif
   snapshot();Mask seen=0,inventory=stock[0]|stock[1];
   for(int i=0;i<n;i++)if(u[i].h){
    assert(__builtin_popcountll(u[i].m&SIDE)<=1);assert(!(u[i].m&~(legal(u[i].t,u[i].m)|evolved[u[i].t])));assert(u[i].h<=maxhp[u[i].t]&&u[i].space()>=0&&!(u[i].m&inventory));inventory|=u[i].m;
    if(live(i)){assert(!(seen&bit(u[i].p)));seen|=bit(u[i].p);}}
   assert(seen==occupied&&!(seen&~board)&&spark[0]>=0&&spark[1]>=0);
   if(finish)break;
  }
  // Observation stops never decide the winner.
  if(!finish||finish==3||max(hp[0],hp[1])<=0)return 0;
  return hp[0]>hp[1]?1:-1;
 }
};
