#define NO_LIMIT
#define PORT_TEST
#include "game.cpp"
int main(int argc,char**argv){
 assert(argc==CREATURES+UPGRADES+4);
 int N=atoi(argv[1]),start=atoi(argv[2]),key=atoi(argv[3]);
 init();
 for(int z=start;z<start+N;z++){
  Game g{};
  for(int i=1;i<=CREATURES;i++)for(int j=1;j<=UPGRADES;j++){
    int a=g.affinity[i]=atoi(argv[i+3]),b=g.needs[j]=atoi(argv[j+CREATURES+3]);
    if((a&b)==b)g.allowed[i]|=bit(j);
  }
  #ifdef BOARD_SWEEP
  g.valley(key+100*(z-start));
  #else
  g.valley(key);
  #endif
  g.seed=(z+50011)*0x9e3779b97f4a7c15ULL;g.style[0]=z%4;g.style[1]=(z/4)%4;
  int winner=g.play(64);
  printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",z,winner,g.r,g.finish,g.changesLate,g.firstLeader,g.first[0],g.first[1],g.taken[0],g.taken[1],g.fits,g.triggers,g.startGap,g.hp[0],g.hp[1],int(g.occupied!=0));
 }
}
