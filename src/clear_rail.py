"""Swept volume of the side coupling and all rotor angles vs every top tool."""
from style import *
from bodies import site
def load(folder,key):return cq.importers.importStep(str(next((BASE/'STEP'/folder).glob(key+'.step'))))
def top(s,y,z):return s.rotate((0,0,0),(1,0,0),90).translate((0,y+1.55,z))
def hits(s,q):return sum(x.Volume() for x in s.intersect(q).solids().vals())>.0001
def clearance():
    # Cylinder overestimates the solid at every twist. Upper/lower ranges enclose all
    # three fit variants and the retaining tabs while flexed. Pull path is 32 mm.
    def path(x,r,z0,z1,width):return block(x,-r-16,z0,width,32,z1-z0)
    tools=[path(0,7.82,-2.59,2.59,5.18),path(0,11.60,-5,5,10),
      path(0,7.82,-4.64,-2.79,11.02),disk(9.6,0,32).rotate((0,0,0),(1,0,0),90).translate((0,-13.70,0))]
    tops={j:load('Elements',f'{j:02d}-*') for j in range(1,25) if j not in side}
    adapter=load('Graft','Sleeve')
    cases=0;flags=[]
    for i,(az,z) in stations.items():
        h,ys=site(i)
        probes=[turn(q.translate((0,0,z)),az) for q in tools]
        for j,q in tops.items():
            fits=(needs[j-1]&~affinity[i-1])==0
            back=i in (2,12,13)
            for y in (ys if fits else [ys[-1 if back else 0]]):
                check=[top(q,y,h)] if fits else [turn(s,180 if back else 0).translate((0,y,h)) for s in [top(adapter,0,0),top(q,-1.85,16.4)]]
                cases+=1
                for k,p in enumerate(probes):
                    if any(hits(s,p) for s in check):
                        print('Envelope flag',i,j,y,'direct' if fits else 'graft',k,flush=True)
                        flags.append((i,j,y,k))
    print(cases,'top configurations checked on 14 hosts.',len(flags),'possible conflicts. 32 mm outward travel. Full rotor disk.')
    assert not flags
if __name__=='__main__':clearance()
