"""Shared silhouette grammar. Local X is outboard, Y is upward, Z is relief."""
from model import cq,block,poly,disk
from forces import F,N,S,W,affinity,needs
from math import sin,cos,pi
def limb(force,w,h,depth,lean=0):
    # Forms meet the torso at the broad root and narrow toward the crest.
    def point(x,y):return (x*w+lean*y,y*h)
    def skin(points,lo=0,hi=1,bevel=0):
        q=poly([point(x,y) for x,y in points],depth*(hi-lo),lo*depth)
        if bevel:q=q.edges('>Z').chamfer(bevel)
        return q
    if force==F:
        # Unequal fork, sharp recurve, split down the hot face.
        s=skin([(-.53,0),(.39,0),(.68,.48),(.55,.81),(.27,.58),(.19,.55),(.26,.75),(-.11,1),(-.09,.67),(-.48,.51)],bevel=.24)
        s=s.union(skin([(-.36,.12),(-.03,.3),(.06,.48),(.12,.34),(.43,.47),(.1,.1)],.92,1.2))
        return s
    if force==W:
        # Repeated, separated flight vanes. The air gap goes all the way through.
        s=skin([(-.54,0),(.14,0),(.88,.54),(.31,.38),(.95,.77),(.28,.55),(.83,1),(.07,.79),(-.56,.31)],bevel=.22)
        return s.cut(skin([(-.31,.21),(-.29,.36),(.09,.65),(.18,.66),(-.16,.25)],-.1,1.2))
    if force==S:
        # Interlocking basalt courses, with flat tops and heavy bevels.
        s=skin([(-.57,0),(.23,0),(.57,.17),(.57,.74),(.31,.95),(-.29,.95),(-.59,.79)],bevel=.49)
        for y in (.16,.48):
            s=s.union(skin([(-.44,y+.03),(.08,y),(.68,y+.12),(.68,y+.29),(.06,y+.2),(-.48,y+.25)],.85,1.19,.22))
        return s
    # A curved paired leaflet and a raised midrib following the split.
    def leaf(x,y,dx,dy,r,lo,hi):
        a=point(x,y);b=point(x+dx,y+dy)
        u,v=b[0]-a[0],b[1]-a[1];length=(u*u+v*v)**.5
        i,j=-v*r/length,u*r/length
        p=cq.Workplane('XY').moveTo(*a).threePointArc((a[0]+u*.49+i,a[1]+v*.49+j),b).threePointArc((a[0]+u*.51-i,a[1]+v*.51-j),a).close().extrude((hi-lo)*depth).translate((0,0,lo*depth))
        return p.edges('>Z').fillet(min(.48,r*.47))
    s=leaf(-.14,-.12,.18,1.12,.44*w,0,1)
    s=s.union(leaf(-.11,.08,.91,.62,.26*w,0,.86))
    return s.union(skin([(-.19,.01),(-.02,.05),(.04,.84),(-.12,.57)],.69,1.15))
# Upper silhouette, jaw / forelimb and third force for the triple hybrids.
plans={1:(N,S),2:(F,W),3:(W,S,N),4:(F,N,W),5:(W,N),6:(F,S),7:(N,F),8:(W,S),
       9:(F,N),10:(F,S,W),11:(S,N),12:(N,W),13:(N,S),14:(W,F),15:(S,W),16:(F,S)}
def mount(s,i,top,mask=None):
    plan=plans[i] if mask is None else tuple(b for b in (F,N,S,W) if b&mask)
    if mask is None:assert sum(plan)==affinity[i-1]
    hi,low=plan[0],plan[1%len(plan)]
    # Keep the square post, bearing seats, shutter path and slide-in rail untouched.
    start=top*({1:.38,2:.55,3:.46,6:.51,7:.45,8:.38,9:.32,10:.42,11:.41,13:.38,14:.29,15:.53,16:.52}.get(i,.47))
    if i==12:start=24
    if i in [5,7,8,9,11,13,14,15,16,2,4,12]:
        # Prune the old generic horns at the temples, preserving the species mask.
        for sign in [-1,1]:
            s=s.cut(block(sign*(6.1+10),-10.6,top*.68 if i!=12 else 29.8,20,11,44))
        if len(s.solids().vals())>1:s=cq.Workplane().newObject([max(s.solids().vals(),key=lambda v:v.Volume())])
    for k in [-1,1]:
        def put(piece,x,y,z):
            nonlocal s
            q=piece.rotate((0,0,0),(1,0,0),90).translate((x,y,z))
            s=s.union(q if k==1 else q.mirror('YZ'))
        # Lean the upper fan outward. The two forces meet at the shoulder.
        w={F:6.35,N:6.2,W:5.85,S:6.6}[hi]
        x=6.92 if i!=12 else 7.9
        lean={F:2.6,N:1.26,W:1.02,S:1.65}[hi]
        # Long flight vanes and large branching canopies extend beyond the cheek.
        if i in (5,9,13,14,15,16):lean+=1.93
        if i==6:x=7.1;lean=2.25
        front={1:-6.87,3:-7.37,4:-7.2,6:-8.67,10:-6.98,11:-6.6}.get(i,-5.4)
        put(limb(hi,w,top-start-.34,4.45,lean),x,front,start)
        z=5.3 if i!=12 else 6
        wide=6.1 if low==W else 6.45
        ratio={1:.55,2:.47,3:.64,4:.59,5:.59,6:.48,7:.49,8:.56,9:.72,10:.42,11:.68,12:.46,13:.42,14:.35,15:.47,16:.41}[i]
        put(limb(low,wide,top*ratio,3.48,.97 if low==W else 1.37),6.92,-9.7 if i in (1,3,4,6,10,11) else -8.46,z)
        if len(plan)==3:
            put(limb(plan[2],4.2,top*.46,2.4,1.35),5.62,-11.25,top*.354)
    return s

def crown(s,i):
    """Rebuild everything above the flexure from the same forms as the adults."""
    if not needs[i-1]:return s
    # Clip stem, teeth, straight print bed. The plate above the stem joins every frond.
    s=s.cut(block(0,22.42,-1,40,40,9)).union(block(0,4.22,0,9.8,4.36,3.12,.48))
    def add(force,x,y,w,h,lean,both=True,d=3.17):
        nonlocal s
        b=limb(force,w,h,d,lean).translate((x,y,0))
        s=s.union(b)
        if both:s=s.union(b.mirror('YZ'))
    if i==3: # split digging plates
        add(W,3.1,4,4.94,11.2,2)
        add(S,0,4.4,7.82,15,.4,False,3.5)
    if i==4: # single hooked return
        add(W,-2,4,7,14.9,3.3,False)
        s=s.union(poly([(1,15),(-4,16),(-4.5,13),(-8,16.5),(-4,18.9),(2.6,18),(4,16)],3.1))
    if i==5:add(S,2.48,4.2,5.9,12.8,4.6)
    if i==6:
        add(W,3.63,4.3,4.84,10.5,2.36)
        add(N,0,4.72,5.6,7,0,False,3.47)
    if i==8:add(S,.4,4.5,7,16,1.3,False)
    if i==9:
        add(N,2.94,4.9,5.05,9.52,5.32)
        add(N,0,5,5.4,13.9,-.52,False,3.57)
    if i==10:
        add(F,0,5,6.1,11.96,.26,False,2.72)
        add(N,2.55,4.82,4.65,9.7,2.07,True,3.58)
    if i==12:
        add(W,2.6,4.6,6,13.3,3.64)
        add(S,0,5,7.3,9.66,0,False,3.48)
    if i==14:
        add(N,.05,4.8,7.2,15.9,-.48,False)
        add(F,2.64,4.83,3.46,10.35,1.4,True,3.46)
    if i==15:
        add(F,3.08,5.01,5.6,12.6,4.2)
        add(F,.01,4.62,5.79,15.25,.34,False,2.74)
        add(S,0,4.96,10.65,9,0,False,3.53)
    if i==16:add(F,.14,4.1,8.9,15.86,0,False)
    if i==17:
        add(F,-.31,4,6.66,16.92,1.3,False)
        add(S,.16,4.22,8.7,8,0,False,3.45)
    if i==18:
        add(F,3.24,4.8,5.46,9.63,3.3)
        add(F,0,4.8,6.1,12.18,.17,False,3.52)
    if i==20:
        add(W,2.92,5,4.28,14.55,4.55)
        add(N,.05,4.32,5.82,9.2,0,False,3.53)
    if i==21:
        add(S,0,4.4,6.26,11.2,0,False)
        add(N,1.96,9.61,4,10.2,2.17,True,3.42)
    if i==23:add(N,0,4.87,8.6,14,0,False)
    return s
