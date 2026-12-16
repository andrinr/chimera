#define NO_LIMIT
#define PORT_TEST
#define SUPPORT_TEST
#include "game.cpp"
#include <random>
int main(int argc,char**argv){
 int key=atoi(argv[1]),total=atoi(argv[2]),N=atoi(argv[3]);init();
 puts("subject,round,variant,n,score,baseline,used,self,distance,flips,draws,open,controlSame,acted");
 for(int t:{12,13})if(t!=12||key==400002)for(int round:{1,key==400001?3:5}){
    std::mt19937 gen(82716+round*31+t);
    struct Counts{int n=0,w=0,base=0,used=0,self=0,far=0,flips=0,draws=0,open=0,same=0,acted=0;};
    Counts groups[7]={};
    for(int l=0;l<N;l++){
      int boardId=gen()%total;
      uint64_t seed=uint64_t(gen())<<32;seed|=gen();
      for(int side=0;side<2;side++){
        int control=0,same=0;
        for(int j=-1;j<7;j++){
          Game g{};
          for(int i=1;i<=CREATURES;i++)for(int k=1;k<=UPGRADES;k++){
            int a=g.affinity[i]=atoi(argv[3+i]),b=g.needs[k]=atoi(argv[3+CREATURES+k]);
            if((a&b)==b)g.allowed[i]|=bit(k);
          }
          g.valley(key+100*boardId);maxhp[12]=5;g.seed=seed;g.style[0]=g.style[1]=l%4;
          g.subject=t;g.seat=side;g.prefer=j>=0;g.pickRound=round;
          iriMode=t==12?max(0,j):0;yarrowMode=t==13?max(0,j):0;
          if(j>=4){
            if(t==12)iriMode=j==4?1:j==5?2:7;
            if(t==13)yarrowMode=j==4?1:j==5?2:3;
            maxhp[t]=6;
          }
          int result=g.play(64)*(side?-1:1);
          if(j<0){if(!g.available||!g.finish)break;control=result;same=g.got;continue;}
          assert(g.got);
          auto &m=groups[j];
          if(!g.finish){m.open++;continue;}
          m.n++;m.w+=result+1;m.base+=control+1;m.used+=g.casts>0;m.self+=g.self>0;m.far+=g.distant>0;m.flips+=g.changesLate>0;m.draws+=!result;m.same+=same;m.acted+=g.acted>0;
        }
      }
    }
    for(int k=0;k<7;k++){
      auto a=groups[k];double f=100./a.n;
      printf("%d,%d,%d,%d,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,%d,%d\n",t,round,k,a.n,a.w*f/2,a.base*f/2,a.used*f,a.self*f,a.far*f,a.flips*f,a.draws*f,a.open,a.same,a.acted);
    }
    fflush(stdout);
 }
}
