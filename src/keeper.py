"""A face-down keeper grid under the field tray. Printed flat, guides facing upward."""
from style import *
from bodies import site
import json
p=BASE/'src/packing.json'
data=json.loads(p.read_text())
rows=data['Grove']
Z=64.57;sheet=1.96
# The top of the keeper is the flat printable face. Rotate about X to install.
# Bottom edge scallops and an offset triangular arrow identify the pointer side.
frame=block(0,0,0,148.2,150.2,sheet,3.8).cut(block(0,0,-1,138,140,5,2.6))
for x in [-55.5,-18.5,18.5,55.5]:frame=frame.union(block(x,0,0,9.6,145,sheet))
for y in [-54.5,-17.5,19.5,56.5]:frame=frame.union(block(0,-y-3,0,142,9,sheet))
frame=frame.cut(poly([(-5,76),(0,71),(5,76)],6,-1))
def guide(length):
    root=block(0,0,sheet-.2,11.58,5.75,length-sheet+.2,.62)
    # Shoulders stop on the load-bearing saddle. Leads have no undercut.
    pin=block(0,0,length-.12,6.65,2.72,2.42,.22)
    tip=cq.Workplane().workplane(offset=length+2.29).rect(6.52,2.64).workplane(offset=1.51).rect(3.1,1.12).loft(ruled=True)
    return root.union(pin).union(tip)
for name,_,x,y,z,rx,rz in rows:
    if name.startswith('ElementBodies/'):
        i=int(name.split('/')[1][:2]);h,ys=site(i)
        y+=ys[len(ys)//2] if len(ys)==3 else ys[0]
        length=Z-z-h-.38
        assert length>sheet
        frame=frame.union(guide(length).translate((x,-y,0)))
    if name=='Rail/Shoe':
        # Stop against the solid outer strip of the moving shoe. Leave rotor faces free.
        a=rz*pi/180
        x-=1.05*sin(a);y+=1.05*cos(a)
        length=Z-z-5-.45
        frame=frame.union(block(x,-y,0,8 if rz==180 else 5,5 if rz==180 else 8,sheet,.5))
        frame=frame.union(block(x,-y,sheet-.16,5 if rz==180 else 1.85,1.85 if rz==180 else 5,length-sheet+.16,.2))
# Each shoe stop requires a short beam to the central lattice.
for name,_,x,y,z,rx,rz in rows:
    if name=='Rail/Shoe':
        a=rz*pi/180
        frame=frame.union(block(x-7*sin(a),-y-7*cos(a),0,6 if rz==180 else 14,14 if rz==180 else 6,sheet,.4))
save(frame,'Case/Keeper')
save(guide(9).union(block(0,0,0,15,10,sheet,.6)),'ElementTest/Locator')
data['Secured']=rows+[['Case/Keeper','coral',0,0,Z,180,0]]
p.write_text(json.dumps(data,indent=1))
print('Flat back Z',Z,'under field Z 64.8. Grid underside',Z-sheet,'above tallest feature 61.8.')
print('16 tapered pilots, 0.38 mm shoulder gap. 4 carrier stops, 0.45 mm gap. Lateral pilot clearance 0.44 mm on each side of 3.60 mm slots.')
