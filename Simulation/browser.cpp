// One checkpoint per draft, evolution, activation or round end.
#define WEB_GAME
#define PORT_TEST
#define NO_LIMIT
#include "game.cpp"
#define API(name) extern "C" __attribute__((export_name(#name))) int name
struct Match {Game g;int phase,side;};
alignas(Match) unsigned char storage[2][sizeof(Match)];
#define match (*reinterpret_cast<Match*>(storage[0]))
#define copyState (*reinterpret_cast<Match*>(storage[1]))
inline void* operator new(__SIZE_TYPE__,void *p){return p;}
int buf[16384];
API(buffer)(){return (int)buf;}
API(address)(){return (int)&match;}
API(bytes)(){return sizeof(match);}
API(reset)(int k,int valleyKey){
 init(); new (storage[0]) Match{};new (storage[1]) Match{}; Game& g=match.g;
 for(int i=1;i<=CREATURES;i++)for(int j=1;j<=UPGRADES;j++){
  int h=g.affinity[i]=buf[i-1],m=g.needs[j]=buf[j+CREATURES-1];
  if((h&m)==m)g.allowed[i]|=bit(j);
 }
 g.valley(valleyKey);g.seed=(k+50011)*0x9e3779b97f4a7c15ULL;g.style[0]=k%4;g.style[1]=(k/4)%4;
 eventId=19;actor=victim=origin=-1;return 1;
}
API(readImpact)(){
 const auto &g=match.g;
 buf[0]=g.actionCell;buf[1]=g.actionRoute;buf[2]=g.intercept[0];buf[3]=g.intercept[1];
 int n=4;
 for(int i=0;i<g.hitCount;i++){buf[n++]=g.hitId[i];buf[n++]=g.hitAmount[i];}
 return n;
}
API(readFrame)(){
 auto& g=match.g;int n=0;
 for(int k:{g.r,eventId,actor,victim,origin,g.hp[0],g.hp[1],g.count(0),g.count(1),g.spark[0],g.spark[1],g.summons[0],g.summons[1],g.finish,g.n})buf[n++]=k;
 for(int i=0;i<g.n;i++){
  auto& a=g.u[i];
  for(int k:{a.t,a.s,a.p,a.h,int(a.m),int(a.ready),int(a.poison),g.live(i)?g.power(i):0,int(a.m&g.evolved[a.t]),a.rider,int(a.lock),int(a.spent),int(a.oracle)})buf[n++]=k;
 }
 for(int x:g.landscape)buf[n++]=x;buf[n++]=g.claimed;return n;
}
bool can(Game& g,int s){
 for(int i=0;i<g.n;i++)if(g.live(i)&&g.u[i].s==s&&g.u[i].ready)return true;
 return false;
}
API(state)(){
 auto& g=match.g;
 buf[0]=match.phase;buf[1]=match.side;buf[2]=g.used;buf[3]=g.parts;
 for(int j=0;j<2;j++){buf[4+j]=g.stock[j];buf[6+j]=g.summons[j];}
 for(int j=0;j<59;j++)buf[8+j]=g.loot[j];
 buf[67]=g.chosen[0];buf[68]=g.chosen[1];return 69;
}
void advance(){
 Game& g=match.g;
 if(min(g.hp[0],g.hp[1])<=0){if(!g.finish)g.finish=1;match.phase=4;return;}
 if(!can(g,match.side))match.side=1-match.side;
 match.phase=can(g,match.side)?2:3;
}
void begin(Game& g){
 g.r++;g.refreshSparks();g.dealt[0]=g.dealt[1]=0;
 g.refresh();
 int lead=(g.r+1)%2;
 firstDraft=firstGear=0;
 if(g.r<=g.drafts)g.draft(lead);
 if(g.r>g.drafts)g.reinforcement(lead);
}
API(roundStart)(int side,int t,int m,int p,int host,int part,int preview){
 manual=side;creature=t;gear=m;cell=p;receiver=host;install=part;
 Game& g=match.g;assert(match.phase==0);
 if(preview){
  copyState=match;auto& q=copyState.g;begin(q);int n=0;
  for(int k:{firstDraft,firstGear,q.pick[side],int(q.stock[side])})buf[n++]=k;
  for(int i=g.n;i<q.n;i++)if(q.u[i].s==side){buf[n++]=i;buf[n++]=q.u[i].t;buf[n++]=q.u[i].p;}
  return n;
 }
 begin(g);eventId=20;actor=victim=origin=-1;match.side=g.r%2;
 advance();
 return 1;
}
API(activate)(int id,int option){
 assert(match.phase==2);auto& g=match.g;
 manual=id<0?-1:match.side;total=0;forceIndex=option;
 if(id>=0){
  assert(id<g.n&&g.live(id)&&g.u[id].ready&&g.u[id].s==manual);
  if(option<0){
   copyState=match;copyState.g.act(id);
   for(int i=0;i<total;i++){auto a=options[i];buf[i*4]=a.p;buf[i*4+1]=a.event;buf[i*4+2]=a.target;buf[i*4+3]=a.aux;}
   return total*4;
  }
 }else id=g.choose(match.side);
 g.act(id);match.side=1-match.side;advance();return 1;
}
API(endRound)(){
 assert(match.phase==3);auto& g=match.g;g.scoreRound();
 match.phase=g.finish?4:0;eventId=22;actor=victim=origin=-1;
 return 1;
}
// Replay a legal pair of preselected recruits and one part per side.
// Opening simulations use the same activation, reaction and end-of-round code as normal play.
API(planRound)(int n,int s,int a,int b,int northEntry,int southEntry){
 auto& g=match.g;
 if(match.phase!=0||g.r>=g.drafts||n==s||a==b)return 0;
 if(n<1||s<1||n>CREATURES||s>CREATURES||a<1||b<1||a>UPGRADES||b>UPGRADES)return 0;
 if((g.used&(bit(n)|bit(s)))||(g.parts&(bit(a)|bit(b))))return 0;
 manual=-1;g.r++;g.refreshSparks();g.dealt[0]=g.dealt[1]=0;
 g.refresh();
 int lead=(g.r+1)%2;
 for(int side:{lead,1-lead}){
    int t=side?s:n,j=side?b:a;
    g.pick[side]=t;g.used|=bit(t);g.taken[side]|=bit(t);if(g.r==1)g.first[side]=t;
    g.parts|=bit(j);g.stock[side]|=bit(j);
 }
 for(int side:{lead,1-lead}){
    int t=g.pick[side],j=side?b:a,cell=side?southEntry:northEntry;
    Mask free=entry[side]&~g.occupied;
    if(!free)free=board&~g.occupied&~(g.water|g.peaks);
    int dst=-1;EACH(x,free)if(dst<0||d[x][base[side]]<d[dst][base[side]])dst=x;
    if(cell>=0&&cell<59&&(free&entry[side]&bit(cell)))dst=cell;
    assert(dst>=0);int host=g.spawn(t,side,dst);
    if(g.draftOptions(g.u[host],bit(j)))g.draftFit(g.u[host],bit(j));
 }
 eventId=20;actor=victim=origin=-1;match.side=1-lead;advance();return 1;
}
#ifdef BRANCH_STUDY
// Test harness only. Change future bot replies without altering the position.
API(continuation)(int seed,int style){
 match.g.seed=(seed+50011)*0x9e3779b97f4a7c15ULL;
 match.g.style[0]=match.g.style[1]=style;
 return 1;
}
#endif

int beforeEvent[4];
API(liveRules)(int on){modern=on;return on;}
API(carry)(int side){return match.g.carry(side);}
API(usedParts)(){return int(match.g.usedThisRound);}
#ifdef CASE_TEST
// Fixtures are only compiled into the test binary.
API(position)(int t,int side,int p,int hp,int parts,int ready){
 auto &g=match.g;int i=g.spawn(t,side,p);
 auto &a=g.u[i];a.h=hp;a.ready=ready;
 EACH(m,parts)g.attach(a,bit(m));
 return i;
}
API(turn)(int s,int energy,int hp){
 match.phase=2;match.side=s;match.g.r=2;
 match.g.spark[s]=energy;match.g.hp[1-s]=hp;return 1;
}
API(drop)(int i,int damage){match.g.hurt(i,damage);return 1;}
API(scrap)(int p){return match.g.loot[p];}
API(lockPart)(int i,int m){match.g.u[i].lock|=bit(m);return 1;}
API(income)(){match.g.refreshSparks();return 1;}
API(resetRound)(){match.g.refresh();return 1;}
API(dusk)(){match.g.scoreRound();return 1;}
#endif
API(beginChoice)(int seat,int count){
 assert(count>=0&&count<=512);
 for(int i=0;i<count;i++)answers[i]=buf[i];
 answerCount=count;cursor=traceSize=route=0;reactionSeat=seat;
 beforeEvent[0]=eventId;beforeEvent[1]=actor;beforeEvent[2]=origin;beforeEvent[3]=victim;
 return 1;
}
API(endChoice)(int restore){
 reactionSeat=-1;
 if(restore){eventId=beforeEvent[0];actor=beforeEvent[1];origin=beforeEvent[2];victim=beforeEvent[3];}
 buf[0]=route;
 for(int i=0;i<traceSize;i++)buf[i+1]=trace[i];
 return traceSize+1;
}
