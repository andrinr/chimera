"""CAD checks for the decorated bodies, separate side tools and keyed top stems."""
from style import *
from bodies import site
from check import read,np
def load(folder,key):return cq.importers.importStep(str(next((BASE/'STEP'/folder).glob(key+'.step'))))
def common(a,b):return sum(q.Volume() for q in a.intersect(b).solids().vals())
def pose(s,depth,angle=-90):return s.rotate((0,0,0),(1,0,0),angle).translate((0,-depth,0))
def top(s,y,z):return s.rotate((0,0,0),(1,0,0),90).translate((0,y+1.55,z))
def teeth(mask):
    t=block(5.66,-1.6,0,1.36,4.8,3.1)
    for k in range(4):
        if mask&(1<<k):
            dep=6.2 if k<2 else 2.2
            t=t.union(block(5.66 if k<2 else -5.66,-dep/2+.4,1.85*(k%2),1.36,dep+.8,1.25))
    return t
shoe=pose(load('Rail','Shoe'),13.4)
pin=pose(load('Rail','Pin'),17.2)
assert not common(shoe,pin)
for j in side:
    shape=load('Rail',f'{j:02d}-*')
    wheel=pose(shape,13.7,90)
    assert common(wheel,shoe)+common(wheel,pin)<.0001
    points=read(next((BASE/'STL/Rail').glob(f'{j:02d}-*')))['v'].reshape(-1,3)
    radius=np.linalg.norm(points[:,:2],axis=1).max()
    assert radius<9.6
    print('Rotor',j,'radius',radius,'mm',flush=True)
# Swept solid covering all rotor angles for the entire horizontal stroke.
sweep=pose(disk(9.6,0,36),13.7,90)
paths=[sweep,block(0,-27.60,-5,10,32,10),block(0,-23.82,-2.59,5.18,32,5.18)]
# Paired tines occupy just the outer strips. Test rigid guide independently.

# Throat crosses at X 5.20. Compress each beam by 0.36 mm, including firm option.
paths+=[block(sign*4.36,-23.82,-4.64,1.62,32,1.85) for sign in [-1,1]]
options=[pose(load('SideTest',j),13.4) for j in ('Light','Standard','Firm')]
def test(s,orient):
    for x in [shoe,pin]+options+paths:
        assert common(s,orient(x))<.0001,(i,x.val().Volume())
    for x in options:
        assert common(s,orient(x.translate((0,-1.36,0))))>.01,i
        assert common(s,orient(x.translate((0,0,1))))>.01,i
i=0
test(load('SideTest','Socket'),lambda q:q.translate((0,0,8)))
print('Test block and all three detents fit. Rigid withdrawal and upward shift encounter stops.',flush=True)
sockets=0
for i in range(1,17):
    s=load('ElementBodies',f'{i:02d}-*')
    if i in stations:
        az,z=stations[i]
        def orient(p):return turn(p.translate((0,0,z)),az)
        test(s,orient)
    h,ys=site(i)
    for y in ys:
        q=stem(.26).union(teeth(0))
        assert common(s,top(q,y,h))<.0001
        assert common(s,turn(top(q,0,h),180).translate((0,y,0)))>.2
        for k in range(4):
            v=common(s,top(teeth(1<<k),y,h))
            assert v<.0001 if affinity[i-1]&(1<<k) else v>.5,(i,y,k,v)
        sockets+=1
    print('Body',i,len(ys),'tops','rail' if i in stations else 'top only',flush=True)
print(sockets,'top sockets. All key checks and all 14 side sockets passed seating, assumed inward deflection and rigid retention checks.')
adapter=top(load('Graft','Sleeve'),0,0)
for i in range(1,17):
    body=load('ElementBodies',f'{i:02d}-*')
    h,ys=site(i);back=i in (2,12,13)
    a=turn(adapter,180 if back else 0).translate((0,ys[-1 if back else 0],h))
    assert common(a,body)<.0001,i
for j in range(1,25):
    if j in side:continue
    part=load('Elements',f'{j:02d}-*')
    assert common(adapter,top(part,-1.85,16.4))<.0001,j
print('Reversible adapter fits all 16 hosts and accepts all 20 top clips.')
