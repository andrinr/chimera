"""Check table geometry on each side, connectedness and nominal side retention."""
from joints import *
from math import cos,sin,pi
from inlays import overlap
from pathlib import Path
import json
def load(key):return cq.importers.importStep('STEP/'+key+'.step')
plain=load('Map/Plain')
for name in ['Plain','Entry','Water','Mountain','Seal']:
    s=load('Map/'+name)
    box=s.val().BoundingBox()
    assert box.xlen<=40.001 and box.ylen<=80/sqrt(3)+.001 and abs(box.zlen-3)<1e-5
    print(name,'mm',*[round(v,3) for v in [box.xlen,box.ylen,box.zlen]],flush=True)
# Edge profile is shared by every tile. Use full-depth prismatic outer bounds.
bound=W().polyline(contour()).close().extrude(3)
for i in range(6):
    a=i*pi/3
    neighbor=lambda d:bound.translate((cos(a)*d,sin(a)*d,0))
    assert overlap(bound,neighbor(PITCH))<.00001
    if i%3:
        assert overlap(bound,neighbor(PITCH+.85))>.01
        print(i,'diagonal inserts vertically, blocks 0.85 mm separation at fixed height',flush=True)
    else:print(i,'straight side clear',flush=True)
for axis in [(1,0,0),(0,1,0),(0,0,1)]:
    assert abs(overlap(bound,bound.rotate((0,0,1.5),(axis[0],axis[1],axis[2]+1.5),180))-bound.val().Volume())<.0001
cells=[(2*c+r%2,r) for r in range(9) for c in range(7-r%2)]
edges=[(i,j) for i,(a,b) in enumerate(cells) for j,(x,y) in enumerate(cells) if b-y==1 and abs(a-x)==1]
seen={0}
for k in range(len(cells)):
    for i,j in edges:
        if i in seen or j in seen:seen.update((i,j))
assert len(seen)==59 and len(edges)==96
print(len(seen),'tiles linked by',len(edges),'diagonal seams, 192 dovetails. 180 degree rotations and flips preserve outline.',flush=True)
tray=load('Case/Field')
stack={}
for item in json.loads(Path('src/packing.json').read_text())['Forest']:
    name,_,x,y,z,rx,rz=item
    if name in ['Map/'+n for n in ['Plain','Entry','Water','Mountain','Seal']]:
        assert rx==0 and rz%180==0
        stack.setdefault((x,y),[]).append(z)
for (x,y),levels in stack.items():
    assert all(abs(a+3-b)<1e-5 for a,b in zip(sorted(levels),sorted(levels)[1:]))
    sweep=W().polyline(contour()).close().extrude(40).translate((x,y,min(levels)))
    assert overlap(sweep,tray)<.00001
    print((x,y),len(levels),'tiles. Vertical insertion envelope clear.',flush=True)
assert sum(map(len,stack.values()))==59
