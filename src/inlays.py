"""Nested seats on the 40 mm field. Flat bottoms keep the original stack pitch."""
from joints import linked_hex,relieve_tray,CLEARANCE
from style import *
def seat(fit=CLEARANCE):
    s=linked_hex(fit)
    # 0.45 radial play, then a small lead-in chamfer. 4 stations for the arrow.
    recess=disk(16.45,2.1,1.7).union(cq.Workplane().workplane(offset=2.72).circle(16.45).workplane(offset=.65).circle(17.10).loft())
    s=s.cut(recess)
    for a in range(0,360,90):
        s=s.cut(turn(poly([(-3.32,-14.8),(0,-18.82),(3.32,-14.8)],1.8,2.1),a))
    return s.cut(disk(9.48,1.5,1.85))
def terrain(name,fit=CLEARANCE):
    s=seat(fit)
    # Relief stays below the bearing faces. Leave the outer annulus readable under a figure.
    if name=='Water':
        for y in [-5,0,5]:
            q=[(-11,y-.7),(-6,y+.6),(0,y-1.1),(6,y+.6),(11,y-.7)]
            s=s.cut(poly(q+[(x,z+1.43)for x,z in q[::-1]],2.4,1.02))
    if name=='Mountain':
        s=s.cut(poly([(-12,-6),(-2.5,9.4),(2,1.8),(5,5.6),(12,-6),(9,-6),(5,1.5),(2,-2.3),(-2.5,5),(-9,-6)],2.4,1.05))
    if name=='Seal':
        for r,z in [(13.51,1.49),(7.2,.88),(3.81,.88)]:s=s.cut(cq.Workplane().workplane(offset=z).circle(r).circle(r-1.14).extrude(2))
    if name=='Entry':
        for j in [-1,1]:
            s=s.cut(poly([(j*x,y) for x,y in [(-.3,0),(7,5.9),(7,3),(-.3,-3)]],2.6,1.03))
    for a in [30,150,210,330]:
        if name=='Seal':c=disk(1.44,2.2,2).translate((0,19.33,0))
        elif name=='Mountain':c=poly([(-2.25,17.56),(0,20.96),(2.25,17.56)],1.5,2.3)
        elif name=='Water':c=poly([(-2.6,18.85),(0,17.57),(2.6,18.85),(2.6,20.25),(0,19.16),(-2.6,20.25)],1.5,2.3)
        else:continue
        s=s.cut(turn(c,a))
    return s
def overlap(a,b):return sum(v.Volume() for v in a.intersect(b).solids().vals())
if __name__=='__main__':
 axle=cq.importers.importStep('STEP/Base/Axle.step')
 chick=cq.importers.importStep('STEP/Map/Hatchling.step')
 for name in ['Plain','Entry','Water','Mountain','Seal']:
    s=terrain(name)
    for a in range(0,360,90):assert overlap(s,turn(axle,a).translate((0,0,2.1)))<.0001
    assert overlap(s,turn(axle,45).translate((0,0,2.1)))>.01
    assert overlap(s,chick.translate((0,0,1.5)))<.0001
    save(s,'Map/'+name)
    print(name,'4 seated, off-index rejected, hatchling seated',flush=True)
 relieve_tray()
