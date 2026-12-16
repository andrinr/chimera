#!/bin/bash
# Temporary single-rule probes. Do not replace the released game engine.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
for mode in ${PROBES:-bell mirror step}; do
 cp Simulation/*.{cpp,hpp,inc} "$tmp/"
 python3 - "$tmp/game.cpp" "$mode" <<'PY'
import sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text()
if sys.argv[2]=='bell':
 a=s.index('if(start!=dest&&(normal&bit(dest))&&type<=1&&a.has(24)')
 b=s.index('if(size){int step=ask(Bell',a)
 s=s[:a]+s[a:b].replace('start!=dest&&','').replace('near(i,j)','i!=j&&live(j)&&d[u[i].p][u[j].p]<=2')+s[b:]
elif sys.argv[2]=='step':
 a=s.index('int steps[36],size=0;')
 b=s.index('if(step>=0)',a)
 s=s[:a]+"""int steps[6*CAPACITY],size=0,best=-1,score=0;
    for(int j=0;j<n;j++)if(near(i,j)&&u[j].s==s&&u[j].t&&!(goals&bit(u[j].p))){
     EACH(x,around[u[j].p]&access(j)&~occupied){
      steps[size++]=j*64+x;
      int rank=(goals&bit(x))?10:d[u[j].p][base[e]]-d[x][base[e]];
      if(rank>score){best=j*64+x;score=rank;}
     }
    }
    if(size){int step=ask(Bell,s,i,-1,0,best,steps,size);
     """+s[b:]
else:
 a='if(b.amount){hurt(b.to,b.amount);'
 assert a in s
 s=s.replace(a,'''if(b.amount){
  auto& def=u[b.to];
  if(b.to==j&&def.has(11)&&!def.spent&&spark[def.s]&&togglePart(Reflect,def.s,b.to,i,11)>0){
   fire(def);--spark[def.s];--b.amount;
  }
  if(!b.amount)return;
  hurt(b.to,b.amount);''')
p.write_text(s)
PY
 sed -e "s@Simulation/browser.cpp@$tmp/browser.cpp@" -e "s@out=Guide/dist/engine.js@out=$tmp/engine.js@" -e 's|^cd .*||' src/wasm.sh | bash
 for slug in mini medium;do STUDY_ENGINE="$tmp/engine.js" node src/spark-study.cjs "$slug" "${1:-2048}" "-$mode";done
done
