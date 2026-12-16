// Native laboratory for first picks and two-piece builds. No changes to production rules.
#define NO_LIMIT
#define PORT_TEST
#define OPENING_TEST
#include "game.cpp"
#include <random>
struct Plan {
 int side,host,first,second,donor,control,swap,installed,paired;
 uint64_t rng;
 int pick(Mask choices){
   assert(choices);
   rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;
   auto n=rng%__builtin_popcountll(choices);
   EACH(t,choices)if(!n--)return t;
   return 0;
 }
};
static Plan p;
int openingRounds(){return p.second?2:1;}
void Game::opening(int lead){
 int s=p.side,o=1-s;
 auto free=(((1ULL<<(CREATURES+1))-2)&~used);
 int forced=r==1?p.host:p.donor;
 pick[s]=forced?forced:p.pick(free);
 pick[o]=p.pick(free&~(bit(pick[s])|(r==1?bit(p.donor):0)));
 int target=-1;
 for(int i=0;i<n;i++)if(live(i)&&u[i].t==p.host)target=i;
 for(int a:{lead,1-lead}){
   assert(!(used&bit(pick[a])));used|=bit(pick[a]);taken[a]|=bit(pick[a]);if(r==1)first[a]=pick[a];
 }
 Mask avail=(((1ULL<<(UPGRADES+1))-2)&~parts);
 int desired=r==1?p.first:p.second;
 // Schedule only legal, non-overlapping picks. The other team cannot take a reserved second item.
 int mine=desired?desired:p.pick(legal(pick[s],avail));
 int avoid=r==1?p.second:0;
 Mask theirs=avail&~(bit(mine)|bit(avoid));
 int other=p.pick(legal(pick[o],theirs)?legal(pick[o],theirs):theirs);
 if(p.swap&&r==2&&target>=0){
    Mask legalOther=draftOptions(u[target],avail&~(bit(other)|bit(mine)));
    if(legalOther){mine=p.pick(legalOther);p.control=mine;}
 }
 assert((avail&bit(mine))&&(avail&bit(other))&&mine!=other);
 stock[s]|=bit(mine);stock[o]|=bit(other);parts|=bit(mine)|bit(other);
 for(int a:{lead,1-lead}){
   Mask cells=entry[a]&~occupied;
   if(!cells)cells=board&~occupied&~(water|peaks);
   int square=-1;
   double best=-1e5;
   EACH(x,cells){double q=-10*d[x][base[a]]*int(!(entry[a]&~occupied))-.4*d[x][base[1-a]]+rand01()*2;
    if(q>best){best=q;square=x;}}
   int id=spawn(pick[a],a,square),j=a==s?mine:other;
   if(a==s&&r==2&&target>=0)id=target;
   if(draftOptions(u[id],bit(j))){
     draftFit(u[id],bit(j));
     if(a==s&&r==2&&id==target){p.installed=1;p.paired=!!(u[id].m&bit(p.first));}
   }
 }
}
int main(int argc,char**argv){
 assert(argc==CREATURES+UPGRADES+3);
 const int code=atoi(argv[1]),total=atoi(argv[2]);
 int host,a,b,order,donorMask,count,validation,seed;
 init();
 while(scanf("%d%d%d%d%d%d%d%d",&host,&a,&b,&order,&donorMask,&count,&validation,&seed)==8){
   std::mt19937 gen(seed);
   int games=0,wins=0,draws=0,open=0,installed=0,pairs=0,ctlN=0,better=0,worse=0;
   double lift=0,ss=0,ctlScore=0;
   for(int i=0;i<count;i++){
     int board=gen()%total,style=i%4;
     uint64_t rng=((uint64_t)gen()<<32)|gen(),model=((uint64_t)gen()<<32)|gen();
     double block=0;
     for(int side=0;side<2;side++){
       int first=a,second=b;
       if(order==2&&(i/4)%2)swap(first,second);
       int trials=validation&&second?2:1;
       double test=-1;
       for(int alt=0;alt<trials;alt++){
         Game g{};
         for(int t=1;t<=CREATURES;t++)for(int j=1;j<=UPGRADES;j++){
           int x=g.affinity[t]=atoi(argv[t+2]),y=g.needs[j]=atoi(argv[CREATURES+j+2]);
           if((x&y)==y)g.allowed[t]|=bit(j);
         }
         g.valley(code+board*100);
         g.seed=model;g.style[0]=g.style[1]=style;
         p={side,host,first,second,0,0,alt,0,0,rng};
         if(donorMask)p.donor=p.pick(donorMask);
         int result=g.play(64)*(side?-1:1);
         double score=.5+.5*result;
         if(!alt){
           games++;installed+=p.installed;pairs+=p.paired;
           if(!g.finish){open++;continue;}
           wins+=result>0;draws+=!result;test=score;
         }else if(g.finish&&test>=0&&p.control){
           double delta=test-score;
           ctlN++;ctlScore+=score;lift+=delta;block+=delta;better+=delta>0;worse+=delta<0;
         }
       }
     }
     ss+=block*block;
   }
   printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.1f,%.1f,%.2f,%d,%d\n",host,a,b,order,donorMask,seed,games,wins,draws,open,installed,pairs,ctlN,ctlScore,lift,ss,better,worse);fflush(stdout);
 }
}
