from mini_case import *
from itertools import combinations
from functools import lru_cache
@lru_cache(None)
def readstep(k):
 return cq.importers.importStep(str((OUT/k if k.startswith('0') else BASE/'STEP'/k).with_suffix('.step'))).val()
def pose(k,c,x,y,z,rx,rz,layer):
 b=readstep(k)
 if rx:b=b.rotate((0,0,0),(1,0,0),rx)
 if rz:b=b.rotate((0,0,0),(0,0,1),rz)
 return b.translate((x,y,z))
def box(b):
 a=b.BoundingBox();return np.array([[a.xmin,a.ymin,a.zmin],[a.xmax,a.ymax,a.zmax]])
def check(i,j,A,B,da,db):
 if min(np.minimum(da[1],db[1])-np.maximum(da[0],db[0]))<1e-5:return
 v=sum(s.Volume() for s in A.intersect(B).Solids())
 if v>1e-4:print('CLASH',i,j,v,flush=True);errors.append((i,j,v))
 return 1
R=json.load(open(OUT/'Packing.json'))+[['01-Base','',0,0,0,0,0,0],['02-Insert','',0,39.1,39.4,0,0,1],['03-Lid','',0,0,64.4,180,0,2]]
S=[pose(*r) for r in R];D=[box(s) for s in S];errors=[]
print('Loaded',len(S),flush=True)
for ix in range(93):
 x,y,z=D[ix][0];X,Y,Z=D[ix][1]
 assert x>=-76.8 and y>=-63.8 and z>1.99 and X<=76.8 and Y<=63.8 and Z<=62.01,R[ix]
count=0
for i,j in combinations(range(len(R)),2):
 count+=bool(check((i,R[i][0]),(j,R[j][0]),S[i],S[j],D[i],D[j]))
print('4560 pairs checked',count,'bounding overlaps tested as solids',flush=True)
for z in (1.5,3.8,7,12,20,29):
 new=S[-1].translate((0,0,z));bb=box(new)
 for i,r in enumerate(R[:-1]):check(i,'lid lift '+str(z),S[i],new,D[i],bb)
 print('Lift',z,flush=True)
print('Overlaps',len(errors));assert not errors
