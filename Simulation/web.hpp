// The browser build is freestanding. Only the tiny subset used by the game is needed.
using uint64_t=unsigned long long;
namespace std{
 template<class T>class initializer_list{
  const T* p;__SIZE_TYPE__ n;
 public:const T* begin()const{return p;}const T* end()const{return p+n;}
 };
 template<class T>T min(T a,T b){return a<b?a:b;}
 template<class T>T max(T a,T b){return a>b?a:b;}
 template<class T>T min(initializer_list<T> l){T m=*l.begin();for(T k:l)m=min(m,k);return m;}
 template<class T>void swap(T& a,T& b){T c=a;a=b;b=c;}
 int abs(int a){return a<0?-a:a;}
}
#define assert(x) do{if(!(x))__builtin_trap();}while(0)
struct Choice{int p,event,target,aux;};
Choice options[4096];
int total,forceIndex=-1,manual=-1,creature,gear,cell,receiver,install;
int actor,eventId,origin,victim,firstDraft,firstGear;
void addOption(int x,int k,int j,int l){
 assert(total<4096);options[total++]={x,k,j,l};
}

// A preview replays the same activation from a checkpoint. Each answer is a
// legal value, not an array offset. Only the controlled seat can override it.
enum Reaction {Save=1,Guard,Reflect,ExtraHit,Glide,Follow,Bell};
int reactionSeat=-1,answerCount,answers[512],cursor,traceSize,trace[16384],route;
int modern=0; // 0 and 1 reproduce archived records, 2 is 0.21, 4 is live play.
int ask(int kind,int side,int unit,int other,int amount,int fallback,const int *values,int size){
 if(!size||(side!=reactionSeat&&reactionSeat!=2))return fallback;
 int pick=cursor<answerCount?answers[cursor]:fallback;
 bool legal=pick==-1;
 for(int i=0;i<size;i++)legal|=pick==values[i];
 assert(legal&&traceSize+8+size<16384);
 for(int v:{kind,side,unit,other,amount,pick,size})trace[traceSize++]=v;
 for(int i=0;i<size;i++)trace[traceSize++]=values[i];
 cursor++;return pick;
}
int togglePart(int kind,int side,int unit,int other,int part){
 return ask(kind,side,unit,other,1,part,&part,1);
}
