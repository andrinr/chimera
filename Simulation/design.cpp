#define NO_LIMIT
#define PORT_TEST
#include "game.cpp"
int main(int argc,char**argv){
 init();assert(argc==42);
 Game proto{};
 for(int i=1;i<=16;i++)for(int j=1;j<=24;j++){
   int h=proto.affinity[i]=atoi(argv[i]),m=proto.needs[j]=atoi(argv[16+j]);
   if((h&m)==m)proto.allowed[i]|=bit(j);}
 puts("seed,r,winner,unresolved,gap5,live,lead_changes,late_changes,close_rounds,rescues,grafts,duels,acts,seals,strikes,first,finish,adults,north,south,installs,triggers,graft_north,graft_south,claimed,water,peaks,valley,family,final_gap");
 for(int k=0;k<atoi(argv[41]);k++){
   for(int family=0;family<5;family++){
   int key;int read=scanf("%d",&key);assert(read==1);
   Game g=proto;g.valley(key);g.seed=(k+50011)*0x9e3779b97f4a7c15ULL;g.style[0]=k%4;g.style[1]=(k/4)%4;
   g.play(5);int gap=g.hp[0]-g.hp[1],live=!g.finish;
   int w=g.finish?(max(g.hp[0],g.hp[1])<=0?0:g.hp[0]>g.hp[1]?1:-1):g.play(64);
   int adults=0;for(int i=0;i<g.n;i++)if(g.u[i].t&&g.live(i))adults++;
   printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",k,g.r,w,!g.finish,gap,live,g.changes,g.changesLate,g.closeRounds,g.summons[0]+g.summons[1],!!g.chosen[0]+!!g.chosen[1],g.bouts,g.acts,g.sealDmg,g.strikes,g.firstLeader,g.finish,adults,g.hp[0],g.hp[1],g.installs,g.triggers,g.chosen[0],g.chosen[1],g.claimed,g.visits[0],g.visits[1],key,family,g.startGap);
   }
 }
}
