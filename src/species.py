"""Anatomy in local millimetres. Front is -Y. Keep all connectors in the original datum."""
from model import *
from bodies import site
from snap import receiver
from forces import stations,affinity
from sculpt import marks
from math import radians
def rot(q,a):return q.rotate((0,0,0),(0,0,1),a)
def rise(*stops,n=10):
    # Elliptical rather than circular sections let the hips, shoulders and skull taper separately.
    wires=[]
    for z,x,y,rx,ry in stops:
        pts=[(x+rx*cos(2*pi*j/n),y+ry*sin(2*pi*j/n)) for j in range(n)]
        wires.append(W().workplane(offset=z).polyline(pts).close().val())
    return W().newObject([cq.Solid.makeLoft(wires,ruled=True)])
def orb(x,y,z,w,d,h,n=12):
    return rise(*[(z+h*sin(t),x,y,w*cos(t),d*cos(t)) for t in [-1.34,-.94,-.48,0,.48,.94,1.34]],n=n)
def badge(x,z,r,y,depth,n=10):
    return W('XZ').polygon(n,2*r).extrude(depth).translate((x,y,z))
def relief(points,y,d,edge=.32):
    a=front(points,y,d)
    return a.edges('<Y').chamfer(edge) if edge else a
def shape(master,i,features=False):
    h,ys=site(i)
    parts=[];cutters=[]
    add=parts.append;cut=cutters.append
    def leaf(x,y,z,dx,dy,dz,r,wide=1):
        return rise(*[(z+dz*t,x+dx*t,y+dy*t,r*w,r*w*wide) for t,w in [(0,.48),(.36,1),(.67,.8),(1,.12)]],n=8)
    def pair(points,y,d,e=.32):
        for k in (-1,1):add(relief([(k*x,z) for x,z in points],y,d,e))
    def eyes(x,z,y,r,depth=2):
        for k in (-1,1):
            add(badge(k*x,z,r,y,depth,12).edges('<Y').chamfer(min(.32,r*.21)))
            cut(badge(k*x,z,r*.52,y-depth+.85,3,10))
    def slits(x,z,y,w=3.5,tilt=1.3):
        for k in (-1,1):
            cut(front([(k*a,b) for a,b in [(x,z+.2),(x+w,z+tilt+.9),(x+w-.6,z+tilt-1.1),(x+.2,z-1.1)]],y,5))
    # Continuous keyed saddle. The surrounding body can narrow below its floor.
    length=ys[-1]-ys[0]+6.6;cy=(ys[0]+ys[-1])/2
    add(block(0,cy,h-14.4,15,length,14.4,1.0))
    if i in stations:
        az,z=stations[i]
        add(rot(block(0,-7.7,4.65,13.8,7,z+5.15-4.65,.30),az))
    # The plinth and lower socket follow the shared base. Engravings are kept low.
    add(plate())
    width=4.3*bin(affinity[i-1]).count('1')+1
    add(block(0,-11.55,2.66,width,4.5,5.45,.48))
    first_feature=len(parts)
    if i==1: # Osa. Low silk abdomen on six bent legs, three exposed egg cells on the free flank.
        add(orb(0,2,12,11.5,11.9,10.3))
        for k in (-1,1):
            for p in [-7,0,7]:
                add(rise((2.85,k*11,p,2.05,2.07),(8,k*13,p,2.16,2.4),(13,k*10.3,p*.8,2.85,2.7),(16,k*7,p*.7,2.7,2.2),n=6))
        for j in range(3):
            y=-4.8+j*6.2
            add(rise((10,-9,y,3.1,2.8),(16,-10,y,4.5,3.38),(18,-10,y,4.4,3.26),n=6))
            add(orb(-10,y,18,3.18,2.98,5.15+(j==1)*1.4))
        add(orb(0,-8.45,12.7,8.8,6.1,6.9))
        eyes(3.55,13.6,-12.2,2.03,2.9)
        for k in [-1,1]:
            add(leaf(5*k,-8,15,3*k,0,8.8,2.5,.7))
        pair([(1.8,11),(5.6,12),(7.1,9.6),(6.7,6.3),(3,5),(4.4,8.2)],-11,3.6)
    elif i==2: # Veyr. Narrow high perch, drooping flight feathers and three independent crown tines.
        add(rise((4,0,2,7,7),(11,0,2,4,4),(20,0,1,8.6,9),(27,0,1,6,7)))
        for k in [-1,1]:
            for j in range(3):
                x=(6.4+j*2.9)*k
                add(rise((4+j*2,x,1-j*2.7,1,1.1),(13+j,x,1-j*2.7,2.35,2.9),(23,x*.83,-2-j*1.7,3.6,3.55),(27,x*.65,-4,1.7,2.2),n=6))
        add(orb(0,-7.1,24,7.7,6.6,6.55))
        add(relief([(-4,24),(0,26.8),(4,24),(1.3,18),(-1,15.3),(-.8,20)],-11,5.5,.52))
        slits(2,25,-10,4.4)
        add(relief([(-7,26),(-10,37),(-4.2,31),(0,38.9),(3.7,31),(10,37),(7,26),(0,28)],-4.85,4.7,.52))
        for k in (-1,1):cut(front([(k*8.3,12),(k*8.9,18),(k*8.1,21),(k*7.4,16)],-1.2,8))
    elif i==3: # Tessel. Bridge piers, open arch and offset honeycomb construction.
        add(block(0,4,6,17,12,11,2))
        add(block(0,0,13,23,14,8.4,2))
        for k in [-1,1]:
            add(rise((2.85,9*k,-5,4.75,6),(7,9.5*k,-5,3.9,5),(17,7*k,-4.8,4.6,5.5),n=6))
        add(relief([(-12,3),(-12,15),(-6,21),(7,21),(12,16),(12,3),(7,3),(6,10),(3.4,13),(-3.4,13),(-6,10),(-7,3)],-7,4.9,.5))
        for x,z in [(-8.9,15.3),(0,17.7),(8.9,15.3)]:
            add(badge(x,z,4.3,-8.9,4.5,6).edges('<Y').chamfer(.43))
            cut(badge(x,z,2.7,-10.5,4.5,6))
        add(leaf(-10,1,11,-3.1,2,12.5,3.25))
        cut(front([(-12,14),(-13,20),(-11.6,19)],4,9))
        add(leaf(0,-11,10,0,-2,6.1,2.45))
    elif i==4: # Pip. A bellows frog. A deep resonating mouth occupies the entire front.
        add(orb(0,1,10.8,14.5,12.5,8.3))
        for k in [-1,1]:
            add(orb(10*k,3,8,5.7,9.1,5.5))
            add(orb(11*k,-7,5,4.45,5.6,2.9))
            add(orb(8.2*k,-6,18.2,5.6,6.4,6.1))
            add(leaf(9.4*k,-5,20,3*k,1,6.84,2.28))
        add(orb(0,-7.8,12.9,13.95,7.4,7.7,16))
        eyes(8.2,20.7,-9.6,3.18,3.5)
        cut(orb(0,-14,12.9,11.7,4.65,3.76,16))
        for k in [-1,1]:
            cut(front([(k*9,5.2),(k*12,8),(k*10,5.3)],-9,6))
        add(orb(0,-13.1,9.8,5.5,3.2,1.85))
    elif i==5: # Twill. A reed knot with open loops that curl over the host.
        add(rise((3,0,1,8,7),(10,1,0,5,6),(17,-1,-1,7,6),(22,0,1,6,5)))
        pair([(2,5),(10,8),(15,16),(15,24),(11,31),(6,32.8),(3,29),(6,25),(8.4,26.5),(7,29),(10,27),(12,22),(11,16),(7,12),(2,10)],-3.6,4.5,.38)
        add(leaf(-5,-5,3,9,-3,20.8,4.38))
        add(leaf(6,-6.4,4,-11,-2.4,15,3.9))
        add(orb(0,-8.9,14.7,4.96,3.9,5.2))
        eyes(2,15.5,-11.2,1.5,1.9)
    elif i==6: # Orun. Four heavy stepped feet carry a broad lintel with a recessed furnace throat.
        for k in [-1,1]:
            for j in [-1,1]:
                for a,w,b in [(2.84,10.9,4.7),(7.3,8.05,5.5),(12.4,9.71,5.8)]:
                    add(block(k*8.58,6.1*j,a,w,w,b,1.45).edges('>Z').chamfer(.48))
        add(block(0,1,14.2,26,20.5,9.35,2.85).edges('>Z').chamfer(1))
        for k in (-1,1):
            add(block(k*9,2,19,8.4,14,6.2,1.5))
            add(relief([(k*x,z) for x,z in [(7,17),(13,19),(14,28.9),(10,25.3),(8,28)]],-5.7,4.2))
        add(block(0,-9.75,10.5,17,10,9.5,1.6))
        add(block(0,-9.12,18.65,22,11.45,4.86,1.8).edges('>Z').chamfer(.95))
        cut(block(0,-14.5,18,14,5,2.2,.5))
        for x in [-5,-2.5,0,2.5,5]:cut(block(x,-14.5,11.6,1.22,4,4.9))
        add(relief([(-4,21),(-2,27),(-.3,25),(2,28.7),(4,21)],-8.2,4.1))
    elif i==7: # Burr. Small round tick with one outsized locking claw and one opposing hook.
        add(orb(0,0,10.2,10.4,10.15,7.9))
        add(orb(0,-7,11,8,6.2,5.5))
        for j in [-1,1]:
            pair([(6,6),(13,4),(16,9),(13.2,8.3),(10,11),(6,10)],j*4+1,2.9)
        add(relief([(-6,9),(-12,8),(-16,14),(-15,22),(-11.7,25.7),(-12,17),(-9.6,14),(-7.5,21.8),(-5.1,19),(-4.8,13)],-4.84,5.6,.48))
        add(relief([(4,7),(10,6),(15,12),(13,18),(10,19),(12,14),(8,11),(5,12)],-6.6,4))
        eyes(2.45,12.4,-11,1.7,2.65)
        add(leaf(1,-3.8,12,2.2,0,10.5,1.83))
        add(leaf(1,-3.8,14,-2.6,0,10.9,1.95))
    elif i==8: # Cairn. Stocky ram and two hollow whistle horns.
        add(rise((3,0,1,10,10),(10,0,1,8,9),(19,0,1,11,10),(26,0,2,8,8)))
        add(rise((7,0,-9,3,4),(13,0,-10,5.5,6),(22,0,-7,6,6.4),(27,0,-6,4.6,4)))
        for k in [-1,1]:
            add(block(7*k,-6,2.8,5.9,7.8,9.5,1.3))
            add(badge(k*9.6,23.8,6.95,-4.2,6.2,12).edges('<Y').chamfer(.76))
            cut(badge(k*9.6,23.8,3.28,-2.6,11,10))
            add(relief([(k*x,z)for x,z in [(4,24),(7,23),(7,28),(11,31.8),(5,30)]],-6,3.5))
        add(block(0,-13.46,11.7,7.5,5.3,4.6,1.24))
        slits(1.26,20,-10,3.7)
        for x in (-1.6,1.6):cut(badge(x,14.3,.73,-14,4))
    elif i==9: # Sola. A sapling breast opens into a pair of tall, unequal flame pinions.
        add(rise((3,0,-2,7,6),(8,0,-1,4.2,4.8),(14,0,0,8,7.1),(19,0,0,7.7,7.5),(25,0,0,5.8,5.4)))
        pair([(3,11),(9,15),(15.65,30),(15.5,20),(12.4,16),(16,17),(13.5,12),(6,9)],-2.2,4)
        pair([(5,14),(7,27),(14,37.85),(13.5,28),(10,21),(14,23),(9,16)],-3.8,4.1,.44)
        add(orb(-1,-6.2,24,5.7,5.95,5.9))
        add(relief([(-5.7,24),(-1,25.7),(3,23),(-2.3,17.7),(-1.9,21)],-10,5.25,.55))
        for k in [-1,1]:
            add(leaf(k*5,-7,6,-k*3,-1,11.7,2.35))
            cut(front([(-1+k*1.2,24),(-1+k*4.2,26.4),(-1+k*3.6,24)],-9.4,4))
        add(relief([(-3.2,26),(1,35.5),(2,31),(5,35),(3.4,26)],-3,3.45))
        add(leaf(0,-8.4,6,0,-2,11.4,3.4))
    elif i==10: # Rusk. Hunchbacked shell, single great scooping hand and asymmetrical lenses.
        add(orb(0,2,12.2,11.5,11.9,9.75))
        add(rise((3,-2,-5,7,5),(10,-2,-6,8,6.3),(17,-2,-5,7.3,6.2),(19,-2,-4,6,5)))
        add(orb(-2,-9,14,8.4,5.3,5.37))
        for x,z,r in [(-5.25,15.05,3.75),(1.2,14.25,2.5)]:
            add(badge(x,z,r,-11,4.4,10).edges('<Y').chamfer(.41))
            cut(badge(x,z,r*.62,-13.4,3))
        add(rise((3,9,-4,4,5),(9,10,-5,5.6,5.6),(15,10,-4,4.45,6),(20,9,0,3.2,4),n=7))
        add(relief([(4,4),(13,4),(15.3,10),(14,16),(11.7,11),(10,15),(7,10.4),(4,11.1)],-6,6.1,.64))
        cut(block(10,-12,7,6.8,4,9.1,1.2))
        add(relief([(-11,13),(-13,23),(-10.6,21),(-7,24.9),(-7.5,16)],-5.9,3.8))
        add(relief([(-4,12),(-2,8),(2,10),(1,12)],-11.5,4.34))
        for z in (8,11,14):add(block(10,4,z,7,8,1.7,.66))
    elif i==11: # Keel. Forward-set whale skull and a broad, fluted lower jaw.
        add(rise((3,0,1,9,9),(8,0,1,11.84,11.8),(18,0,.2,12.3,12),(26,0,2,9.54,10),(28.65,0,3,8,9),n=12))
        add(orb(0,-6.2,19,13.1,9.4,8.75,16))
        add(orb(0,-7.4,11,12.5,8.35,6.6,16))
        cut(orb(0,-13,15.2,13.5,5.85,2.72,16))
        for x in [-8,-5.3,-2.6,0,2.6,5.3,8]:
            cut(block(x,-15,7.8,1.1,6,5.8,.28))
        for k in [-1,1]:
            add(leaf(9.85*k,-8,9,2.45*k,-1.4,14,2.15))
            add(leaf(k*7,3,6,k*6.5,4.4,12.54,3.95))
        eyes(7.25,20,-12.4,1.72,2.14)
        for j in [0,1,2]:add(badge(-11.1,14+4.1*j,2.95,-1,6.5,6))
    elif i==12: # Iri. A flared shrine carried on a slim stem, with a window through the crest.
        add(rise((3,0,0,11,10),(9,0,1,5,5),(15,0,1,4.4,4.6),(21,0,1,8.6,9.6),(28,0,2,8,9),n=10))
        add(relief([(-6,3),(-2,11),(-5,20),(0,25),(5,20),(2,11),(6,3)],-2.33,5))
        add(badge(0,28,12.1,-4.7,5.9,16).edges('<Y').chamfer(.81))
        add(badge(0,28,8.54,-7,6.3,16).edges('<Y').chamfer(.39))
        cut(badge(0,28,1.74,-8,7,48))
        pair([(1,20),(7,22),(13,30),(12,37),(16,34),(15.35,26),(8,18)],-4.9,3.6)
        pair([(4,37),(9,39),(4.9,43.83),(0,43.5),(0,38.2)],-5.5,3.7)
        cut(badge(0,39.66,2.25,-3,9,8))
        for k in [-1,1]:
            add(leaf(6.2*k,-4,3,4.6*k,-.9,15.75,2.8))
            add(leaf(6.7*k,-4,4,-2*k,-2.6,9.4,2.3))
    elif i==13: # Yarrow. Hollow-waisted walking tree with cupped stone roots and a split canopy.
        add(rise((3,0,-1,10.5,9),(9,-1.4,0,6.18,7),(15,1.65,.4,5.7,6),(22,.5,1,9.2,9),(26,.2,2,8,7)))
        pair([(2,13),(8,19),(11,30),(13,25),(16,29),(15,22),(9,16),(5,12)],-4.3,4)
        for k in (-1,1):
            for X,Y,Z,D,H in [(11.55,-7.02,22.63,1.45,11.8),(7.3,-4.62,20,1.5,17.85),(6.76,-7.27,21,-1.94,11.65)]:
                add(leaf(k*X,Y,Z,k*D,0,H,3.2,.86))
            add(rise((2.85,k*8,-7,5,5),(7,k*8.4,-6.1,4.75,5.36),(13,k*4,-5,3.8,3.3),n=6))
            add(block(8*k,-6.4,6.6,9.2,10.5,2.11,1.4))
        add(orb(0,-6.84,18.6,6.37,6.8,6.6))
        add(leaf(0,-10,7,0,-2,9.7,3.25))
        slits(1.1,19.2,-10,3.4,-.6)
    elif i==14: # Kite. A slim dart between four pierced wings, with daylight between lobes.
        add(rise((3,0,0,4.8,6),(9,0,0,3.42,5.5),(16,0,0,6,6),(23,0,1,5.7,5)))
        pair([(2,11),(7,24),(16.6,32.8),(16.2,23),(12,18),(6.5,14)],-6.4,3.8,.48)
        add(rise((9,0,-5.2,3.6,2.8),(13.88,0,-6.8,8.54,3.13),(17.58,0,-6.5,3.1,3.42),n=8))
        pair([(3,11),(10,15),(15.2,14),(12,6),(6.6,9)],-6.6,3.65)
        add(rise((5,0,-7,1.05,1.7),(12,0,-7.5,2.86,3),(17,0,-7,3.44,4.74),(20,0,-7,2.86,3.28)))
        for k in [-1,1]:
            add(orb(k*2.73,-9.15,19.42,2.71,3.57,3.52,8))
            add(relief([(k*x,z) for x,z in [(1,18),(1.3,26),(3.4,24),(5.6,28),(4,19)]],-5,3.9))
            cut(front([(k*x,z)for x,z in [(7.3,17.1),(10,24),(14.67,29),(13,23)]],-3.7,9))
            cut(front([(k*x,z)for x,z in [(7,11),(12.5,13),(11.8,9.34)]],-4.2,8))
    elif i==15: # Scree. Alternating turns of a coiled body with an elevated hooked tail and hood.
        for j,(x,y,z,r) in enumerate([(-1,0,7,13),(1,-.4,12,12),(-1,-.2,17,10)]):
            add(rise((z-3.7,x,y,r*.75,7),(z-1,x,y-2,r,10.4),(z+1,x,y-2,r,10.44),(z+3.4,x,y,r*.77,8),n=12))
        add(rise((15,-3,-2,5,6),(21,-4,-5,5.5,6),(27,-1,-6,5.4,5),(30,0,-6,6,4)))
        add(orb(1,-9,28.8,7.45,6.66,4.4,10))
        add(relief([(-7,8),(-14,11),(-16,24),(-13,32),(-8,35),(-12,26),(-11,20),(-5,18)],-2,5))
        add(relief([(7,8),(13,11),(15.7,20),(15,31),(11,36.8),(9.3,32),(12,27),(10,17),(6,14)],-3,4.2))
        cut(front([(12.16,17),(14,20),(13.8,27),(12.1,25)],-1.8,8))
        cut(orb(1,-14.82,27,7,3.1,1.06))
        slits(1.81,29.23,-12,3.7)
    elif i==16: # Tarn. Tall swept ears, wedge muzzle, sitting haunches and a folded tail.
        add(rise((3,0,3,9,9),(9,0,3,10,10),(15,0,2,7.23,7.8),(21,0,-1,9,8.4),(24,0,-1,8.56,7.7)))
        for k in [-1,1]:
            add(orb(k*8.15,6.1,8,5.14,6.1,5.23))
            add(rise((2.76,k*5.8,-8.2,3.3,4.21),(6,k*5.8,-7.8,2.64,3.81),(13,k*5.4,-6,2.13,2.88),(18,k*5,-4.5,3.52,4.6),n=6))
        pair([(2,21),(4.1,27),(11,34.86),(10.2,24),(7,20)],-4.28,5,.41)
        pair([(5,14),(12.33,12),(10,16),(14.6,16),(10.65,21),(6,22)],-5.2,4.1)
        add(orb(0,-7,21,8.4,6.2,5.59,10))
        add(rise((14.6,0,-12,2.72,2.77),(17,0,-11.9,4.3,4.45),(21,0,-8.6,5.2,4.54),(23,0,-6,3.66,4.23),n=8))
        add(block(0,-15.2,16.2,4.38,3.45,2.4,.75))
        for k in [-1,1]:
            cut(front([(5.63*k,25),(9.4*k,31.6),(8.2*k,25)],-7.83,4))
        slits(1.8,21.4,-9.7,4.1)
        add(leaf(8,4,4,4.4,3,17,3.56))
    if features:return parts[first_feature:],cutters
    # Fuse anatomy first. Recut the exact negative of each keyed pocket from its master.
    s=parts[0]
    for a in parts[1:]:s=s.union(a)
    for a in cutters:s=s.cut(a)
    if len(s.solids().vals())!=1:raise ValueError(('unjoined',i,[q.Volume() for q in s.solids().vals()]))
    for points in marks(affinity[i-1],5.54,1.71,4.3):
        s=s.cut(front(points,-12.54,6))
    s=s.cut(block(0,0,-1,6.9,6.9,5.4))
    # Vertical room for clips and the transport retainer, including the reverse sleeve.
    s=s.cut(block(0,ys[0]+(5.47 if i in [4,7,8,9,15] else 9.08),h,40,24,35))
    for y in ys:
        void=block(0,y,h-13.04,13.76,4.02,13.04).cut(master)
        void=next(a for a in void.solids().vals() if a.Volume()>150)
        s=s.cut(cq.Workplane().newObject([void]))
    if i in stations:
        a,z=stations[i]
        s=receiver(s,a,z)
        # Clearance for the four existing keeper fingers above parked tools.
        if i in (3,6,9,14):
            s=s.cut(rot(block(0,-20.6,z+5.25,6.2,18.8,42),a))
    if len(s.solids().vals())!=1:raise ValueError(('cut fragments',i,[q.Volume() for q in s.solids().vals()]))
    return s
