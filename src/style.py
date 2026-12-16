"""Apply force relief to the keyed STEP masters, keeping stem and rail envelopes intact."""
from model import *
from sculpt import *
from verify import verify
from roster import mods
from anatomy import crown
from species import shape
BASE=Path(__file__).resolve().parents[1]
def turn(s,a):return s.rotate((0,0,0),(0,0,1),a)
def save(s,name):
    solid=s.solids().vals()
    assert len(solid)==1 and s.val().isValid(),(name,len(solid),'invalid body')
    for ext in ['step','stl']:
        p=BASE/ext.upper()/(name+'.'+ext)
        p.parent.mkdir(parents=True,exist_ok=True)
        if ext=='step':
            cq.exporters.export(s,str(p))
            back=cq.importers.importStep(str(p))
            # Kite has a shallow curved wing intersection. Enforce solid validity,
            # measure the exchange deviation and tessellate the delivered STEP.
            if name.endswith("14-Kite"):
                print("Exchange volume delta mm3",abs(back.val().Volume(1e-7)-s.val().Volume(1e-7)))
                assert abs(back.val().Volume(1e-7)-s.val().Volume(1e-7))<.5
            assert len(back.solids().vals())==1 and back.val().isValid() and abs(back.val().Volume(1e-7)-s.val().Volume(1e-7))<max(.005,s.val().Volume()*(.00006 if name.endswith("14-Kite") else 1e-6)),(name,back.val().Volume(1e-7),s.val().Volume(1e-7))
        else:
            if name.endswith("14-Kite"):s=back
            cq.exporters.export(s,str(p),tolerance=.025,angularTolerance=.13)
            clean(p)
            verify(p)
from snap import carrier,sample
def coupons():
    for key,depth in [('Light',.14),('Standard',.23),('Firm',.31)]:
        save(carrier(depth),'SideTest/'+key)
    save(sample(),'SideTest/Socket')
def peg():
    return disk(2.85,0,1.4).union(disk(1.5,1.2,7.55).edges('>Z').chamfer(.25))
def rotor(j,bore=1.85):
    s=disk(4.6,0,1.8)
    if j==1: # Three separated vanes sweep to the right.
        s=s.union(poly([(-4.32,.1),(-5,5),(-2.1,9.12),(-1.46,5.9),(2.14,9.17),(1.48,5.88),(5.83,7.11),(3.95,1.25),(1,-4.61),(-2,-4.2)],1.8))
        for a in (-1,1):s=s.cut(poly([(a*2.35,3),(a*3.6,5.1),(a*3.45,3.4),(a*2.65,2.38)],3))
    if j==11:
        for a in (0,120,240):
            q=[(-2.9,2),(-4.1,5.2),(-2.48,8.81),(2.48,8.81),(4.1,5.2),(2.9,2)]
            s=s.union(turn(poly(q,1.8).edges('>Z').chamfer(.37),a))
            if a:s=s.cut(turn(block(0,5.7,1.12,5.6,1.28,1,.35),a))
    if j==19:
        for sign in (-1,1):
            q=[(0,0),(3,-4.6),(7.8,-2.9),(9,1.2),(7.04,2.53),(7.39,5.34),(5.26,4.02),(3.3,8.48),(1.92,4.36)]
            s=s.union(poly([(x*sign,y) for x,y in q],1.8))
            s=s.cut(disk(1.02,-1,4).translate((sign*5.75,.6,0)))
    if j==24:
        for k in (-1,1):
            leaf=cq.Workplane('XY').moveTo(0,2.4).threePointArc((k*4.7,0),(k*6.45,-6.55)).threePointArc((k*1.6,-5.15),(0,2.4)).close().extrude(1.8)
            s=s.union(leaf.edges('>Z').fillet(.45))
        s=s.union(disk(2.3,0,1.8).translate((0,-6.6,0)))
        s=s.union(disk(2.85,0,1.8).translate((0,4.8,0))).cut(disk(1.2,-1,4).translate((0,4.8,0)))
    return s.cut(disk(bore,-1,4))
def sculpt(hardware=False,group=None,ids=[]):
 for p in [] if hardware else sorted((BASE/'src/blanks').glob('*/*.step')):
    if group and group!=p.parent.name:continue
    if ids and int(p.name[:2]) not in ids:continue
    s=cq.importers.importStep(str(p));i=int(p.name[:2]);name=p.parent.name+'/'+p.stem
    print(name,flush=True)
    if p.parent.name=='ElementBodies':
        s=shape(s,i)
    else:
        mask=needs[i-1]
        s=crown(s,i)
        if mask:
            # Flat printing face and engraved crest above the spring.
            s=s.union(block(0,4.21,0,9.8,4.36,4.24,.48))
            for points in marks(mask,4.21,1.82,4.45):s=s.cut(poly(points,1.6,3.46))
    assert len(s.solids().vals())==1,(name,len(s.solids().vals()))
    if p.parent.name=='Elements':assert abs(s.val().BoundingBox().ymin+11.9)<.001
    if len(s.shells().vals())>1:s=cq.Workplane().newObject([cq.Solid.makeSolid(max(s.shells().vals(),key=lambda a:a.Area()))])
    save(s,name)
 if group:return
 sleeve=cq.importers.importStep(str(BASE/'src/masters/Adapter.step')).cut(block(5.7,-2.42,-1,2.78,4.84,6))
 save(sleeve,'Graft/Sleeve')
 coupons()
 save(carrier(),'Rail/Shoe');save(peg(),'Rail/Pin')
 for i in side:
    s=rotor(i)
    x,y,r={1:(0,5.45,1.86),11:(0,5.42,1.9),19:(3.85,-1,1.55),24:(0,-4.44,1.7)}[i]
    # Recast the decorated panel before cutting the mark.
    s=s.union(block(x,y,0,2*r+.15,2*r+.15,1.8,.28))
    for points in marks(needs[i-1],y,r,4.4):
        s=s.cut(poly(points,1,1.1).translate((x,0,0)))
    save(s,'Rail/%02d-'%i+mods[i-1][0].replace(' ','-'))
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]!='--rail':sculpt(False,sys.argv[1],list(map(int,sys.argv[2:])))
 else:sculpt('--rail' in sys.argv)
