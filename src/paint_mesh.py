"""Recover CAD feature ownership on exported triangles without modifying print geometry."""
from species import shape
from paint import patterns
from check import read
from pathlib import Path
import numpy as np,sys
root=Path(__file__).resolve().parents[1]
folder=root/'src/pigments';folder.mkdir(exist_ok=True)
def belongs(feature,mesh):
    # Match coplanar triangles, then test the centroid against the actual
    # feature boundary. A through-hole or a neighboring slab remains white.
    v,t=feature.val().tessellate(.01,.1)
    tri=np.array([a.toTuple() for a in v])[np.array(t)]
    found=np.zeros(len(mesh),bool)
    mid=mesh.mean(1)
    for a,b,c in tri:
        x=b-a;y=c-a
        n=np.cross(x,y);n2=n@n
        if n2<1e-15:continue
        js=np.flatnonzero((np.abs((mesh-a)@n).max(axis=1)<.003*np.sqrt(n2))&~found)
        if not len(js):continue
        p=mid[js]-a
        u=p@np.cross(y,n)/n2;w=p@np.cross(n,x)/n2
        found[js[(u>=-.0003)&(w>=-.0003)&(u+w<=1.0003)]]=True
    return found
for i in list(map(int,sys.argv[1:])) or range(1,17):
    mesh=read(next((root/'STL/ElementBodies').glob(f'{i:02}-*.stl')))['v'].astype(float)
    solids,cuts=shape(None,i,True)
    pigments=np.zeros(len(mesh),np.uint8)
    for index,(_,name,ids) in enumerate(patterns[i],1):
        for j in ids:
            ok=belongs(solids[j] if j>=0 else cuts[-j-1],mesh)
            assert ok.any(),(i,name,j)
            pigments[ok]=index
    print(i,np.bincount(pigments),flush=True)
    (folder/f'{i:02}.bin').write_bytes(pigments.tobytes())
