// The recruit lends one force to an earlier adult. This consumes the normal fit.
int affinity[CREATURES+1]={},needs[UPGRADES+1]={},chosen[2]={};
Mask evolved[CREATURES+1]={};
Mask draftOptions(const Unit& a, Mask supply)const{
 Mask fits=availableFor(a,supply);
 int donor=pick[a.s];
 if(!a.t||a.t==donor||chosen[a.s]||!a.space())return fits;
 EACH(m,supply&~SIDE){
    int missing=needs[m]&~affinity[a.t];
    if(__builtin_popcount(missing)==1&&(missing&affinity[donor]))fits|=bit(m);
 }
 return fits;
}
void draftFit(Unit& a,Mask m){
 assert(m&&(draftOptions(a,stock[a.s])&m)==m);
 if(availableFor(a,m))attach(a,m);
 else{
    assert(!chosen[a.s]&&!(m&SIDE)&&a.space());
    a.m|=m;evolved[a.t]=m;chosen[a.s]=__builtin_ctzll(m);
 }
 stock[a.s]^=m;fits++;
}
