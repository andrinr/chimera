from board import tile
from model import block,disk,poly
from style import save
import json
from pathlib import Path
s=tile()
for y in [-6,0,6]:
 line=[(-14,y-1),(-8,y+1.4),(0,y-1.4),(8,y+1.4),(14,y-1)]
 s=s.cut(poly(line+[(x,z+2.4) for x,z in line[::-1]],1.5,2.05))
save(s,'Map/Water')
s=tile().cut(poly([(-15,-8),(-3,12),(3,2),(7,7),(16,-8),(12,-8),(7,1),(3,-4),(-3,6),(-11,-8)],2,2.04))
s=s.cut(poly([(-6,-8),(-3,-2),(1,-8)],2,2.04))
save(s,'Map/Mountain')
# Flat tabs rest in the four rack channels freed by the rotating tools.
for key in ['Spring']:
 s=block(0,-4,0,8.25,11,2.95,.84).union(disk(8.4,0,2.95).translate((0,7.36,0)))
 if key=='Spark':s=s.cut(poly([(-.5,13.8),(-4.4,6.4),(-.7,6.4),(-2,1),(4.5,8.7),(.7,8.7),(2.2,13.8)],5,-1))
 else:s=s.cut(block(0,7.35,-1,3.6,11,5).union(block(0,7.35,-1,11,3.6,5)))
 save(s,'Map/'+key)
p=Path('src/packing.json')
data=json.loads(p.read_text())
v=data['Forest']
if not any(x[0]=='Map/Spring' for x in v):
 for x in [a for a in v if a[0]=='Map/Plain' and a[4]==32.0]:
    x[:2]=['Map/Water','jade'] if x[3]>10 and x[2]<0 else ['Map/Mountain','rock']
 for j in (18,23):
    v.append(['Map/'+('Spark' if j<11 else 'Spring'),'coral' if j<11 else 'jade',(j%3-1)*28.5,-24.45-6.55*(j//3),18,90,0])
for x in v:
 if x[0]=='Map/Plain' and x[4] in (26,29):
    top=next(a for a in v if a[2:4]==x[2:4] and a[4]==32)
    if top[0] in ('Map/Water','Map/Mountain'):x[:2]=top[:2]
p.write_text(json.dumps(data,indent=1))
