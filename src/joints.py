"""Paired, mirrored drop-in dovetails. Full pitch, with no separate fasteners."""
from model import W
import cadquery as cq
from math import sqrt
import numpy as np
PITCH=40.
GAP=.26
CLEARANCE=.25
def contour(fit=CLEARANCE):
    # Upper right edge in tangent (toward rightmost corner), normal coordinates.
    # Each opposing face is a half-turn about the midpoint of this edge.
    p=PITCH/2
    half=GAP/2
    a=p-half
    run=a/sqrt(3)
    male=np.array([(-1.34,-.8),(-1.34,.84),(-2.36,1.39),(-2.36,2.06),(-2.00,2.42),(2.,2.42),(2.36,2.06),(2.36,1.39),(1.34,.84),(1.34,-.8)])
    male[:,0]-=4.55
    # Offset straight segments, including sloping shoulders, for equal normal clearance.
    lines=np.diff(male,axis=0)
    n=np.stack([-lines[:,1],lines[:,0]],axis=1)
    b=(n*male[:-1]).sum(axis=1)+fit*np.linalg.norm(n,axis=1)
    inside=[np.linalg.solve(n[i:i+2],b[i:i+2]) for i in range(len(b)-1)]
    socket=-np.array([[male[0,0]-fit,half],*inside,[male[-1,0]+fit,half]])[::-1]
    male[[0,-1],1]=-half
    edge=[(-run,-half),*male,*socket,(run,-half)]
    q=[(sqrt(3)*t/2+(u+p)/2,-t/2+sqrt(3)*(u+p)/2) for t,u in edge]
    return q+[(x,-y) for x,y in q[::-1]]+[(-x,-y) for x,y in q[1:]]+[(-x,y) for x,y in q[-1:0:-1]]
def linked_hex(fit=CLEARANCE):
    return W().polyline(contour(fit)).close().extrude(3).edges('>Z').chamfer(.22).edges('<Z').chamfer(.18)
def relieve_tray():
    import json
    from style import save,BASE,block
    s=cq.importers.importStep(str(BASE/'src/blanks/Field-original.step'))
    rows=json.loads((BASE/'src/packing.json').read_text())['Forest']
    stacks={(x,y) for key,_,x,y,*_ in rows if key in ['Map/'+n for n in ('Plain','Seal','Water','Mountain','Entry')]}
    assert len(stacks)==6
    for x,y in sorted(stacks):
        for sign in (1,-1):
            s=s.cut(block(x,y+sign*19.4,5,20.4,6.8,22))
    save(s,'Case/Field')
