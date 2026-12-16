"""Cross-section check at 10 micron increments. Prescribed lateral travel, not a stress simulation."""
from snap import carrier,sample
socket=sample()
def edges(obj,x,host=False):
    # A horizontal slice across the middle of the finger, parallel to the snap direction.
    matrix=obj.rotate((0,0,0),(1,0,0),90) if not host else obj
    plane=matrix.section(4.2 if host else 3.8)
    segs=[]
    for e in plane.edges().vals():
        a,b=e.startPoint(),e.endPoint()
        if not host:
            a,b=(cq.Vector(v.x,-v.y,0) for v in (a,b))
        else:a,b=(cq.Vector(v.x,v.y+13.4,0) for v in (a,b))
        if min(a.x,b.x)>=x and abs(a.y-b.y)>1e-6:segs.append((a.x,a.y,b.x,b.y))
    return segs
def at(s,z):
    return [x+(xx-x)*(z-y)/(yy-y) for x,y,xx,yy in s if min(y,yy)-1e-6<=z<=max(y,yy)+1e-6]
wall=edges(socket,3.15,True)
for label,bump in [('Light',.14),('Standard',.23),('Firm',.31)]:
    hook=edges(carrier(bump),3.8)
    stroke=[]
    for i in range(401):
        lift=i/100
        zs=[a[1]-lift for a in hook]+[a[3]-lift for a in hook]+[a[1] for a in wall]+[a[3] for a in wall]
        travel=0
        for z in zs:
            tip=at(hook,z+lift);slot=at(wall,z)
            if z>=2.2-1e-6 and tip and slot:
                throat=min(x for x in slot if x>4)
                travel=max(travel,max(tip)-throat)
        stroke.append(travel)
    print(label,'peak geometric compression per hook',round(max(stroke),3),'mm. Seated',stroke[0],'mm. Clear at 4 mm',stroke[-1],flush=True)
    assert abs(max(stroke)-bump)<.001 and stroke[0]==0 and stroke[-1]==0
