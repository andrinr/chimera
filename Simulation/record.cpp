#define NO_LIMIT
#define REPLAY
#define PORT_TEST
#include "game.cpp"
int main(int argc,char**argv){
 init();assert(argc==CREATURES+UPGRADES+3);
 int k=atoi(argv[argc-2]);
 Game g{};
 for(int i=1;i<=CREATURES;i++)for(int j=1;j<=UPGRADES;j++){
  int h=g.affinity[i]=atoi(argv[i]),m=g.needs[j]=atoi(argv[CREATURES+j]);
  if((h&m)==m)g.allowed[i]|=bit(j);}
 g.valley(atoi(argv[argc-1]));g.seed=(k+50011)*0x9e3779b97f4a7c15ULL;g.style[0]=k%4;g.style[1]=(k/4)%4;
 g.log(-1,19);g.play(5);assert(!g.finish);g.play(64);assert(g.finish);
}
