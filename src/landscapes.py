from itertools import combinations,permutations
from collections import Counter,defaultdict
cells=[(2*c+r%2,r) for r in range(9) for c in range(7-r%2)]
adj=[{j for j,(a,b) in enumerate(cells) if (a-x)**2+3*(b-y)**2==4} for x,y in cells]
N=set(range(13,29))
def flip(q):return {58-i for i in q}
def reach(q):
 a={7}
 while True:
  x=a|set.union(*(adj[k] for k in a))-q-{3,55}
  if x==a:return a
  a=x
paths=[]
for chain in combinations(N,3):
 s=set(chain)
 if sum(len(adj[x]&s) for x in s)!=4:continue
 if any(adj[x]&flip(s) for x in s):continue
 end=[x for x in s if len(adj[x]&s)==1]
 if adj[29]&s and (len(adj[29]&s)!=1 or not adj[29].intersection(end)):continue
 if not (s&{13,14,15,16,17,18,19,20,25,26}):continue
 paths.append(s)
# One row represents 9 x 8 ordered choices of pickup pairs. Numbering is stable.
from pathlib import Path
import json,random
def mask(s):return sum(1<<(x-13) for x in s)
def build():
 rows=[]
 for w,m in permutations(paths,2):
  if w&m:continue
  g=int(bool(w&adj[29]))+2*bool(m&adj[29])
  q=w|m
  if len(reach(q|flip(q)))!=45:continue
  for o in {20,21,24,25,26,27}-q:rows.append((g,o,mask(w),mask(m)))
 return sorted(rows)
rows=build()
def original(o,s,h,w,m):
 pool=sorted(N);n=0;radix=1
 for i,x in enumerate([o,s,h,w,m]):
  choices=pool if i else [20,21,24,25,26,27]
  n+=choices.index(x)*radix;radix*=len(choices);pool.remove(x)
 return n*102239%196560
def trials(seed=81017):
 groups=defaultdict(lambda:[[],[],[],[]])
 for i,(g,o,w,m) in enumerate(rows):
  spare=[x for x in sorted(N-{o}) if not ((w|m)&mask([x]))]
  for j,(s,h) in enumerate(permutations(spare,2)):
   groups[o,s,h][g].append(196560+i*72+j)
 rng=random.Random(seed)
 for (o,s,h),a in sorted(groups.items()):
  if not all(a):continue
  for style in range(16):
   w,m=rng.sample(sorted(N-{o,s,h}),2)
   yield [original(o,s,h,w,m)]+[rng.choice(ids) for ids in a]
if __name__=='__main__':
 Path('Simulation/bands.inc').write_text('static const unsigned short bands[][4]={\n'+''.join('{%d,%d,%d,%d},\n'%r for r in rows)+'};\n')
 Path('Guide/bands.js').write_text('const terrainBands='+json.dumps(rows,separators=(',',':'))+';\n')
 print('catalog',len(rows),196560+72*len(rows),Counter(r[0] for r in rows))
