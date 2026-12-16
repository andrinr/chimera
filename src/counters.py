"""One full turn counts all sixteen health values. Reuse the base bearing diameter."""
from style import *
import json
# Same radial fit as the adult dial. Shorten the square key between the crown channels.
base=disk(15,0,1.6).edges('<Z').chamfer(.3)
base=base.union(disk(5.35,1.4,6.3)).union(block(0,0,7.6,4.2,4.2,3.3,.3).edges('>Z').chamfer(.3))
# Wide recessed pointer in the stationary foot, repeated on the top rim.
base=base.cut(poly([(-1.7,-16),(0,-13.0),(1.7,-16)],2,-.1))
master=cq.importers.importStep(str(BASE/'src/masters/Bastion.step')).translate((0,0,-.7))
body=master.cut(block(0,0,-2,40,40,2)).cut(block(0,0,-1,4.7,4.7,4.5))
body=body.cut(poly([(-2,-16),(0,-12),(2,-16)],4,-.1))
from nexus import lantern,rosette
body=lantern(body)
save(rosette(),'Gate/Crown')
wheel=cq.Workplane().polygon(16,29.8).extrude(5.8).rotate((0,0,0),(0,0,1),11.25).edges('>Z or <Z').chamfer(.25).cut(disk(5.65,-1,9))
digits=['abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg']
for v in range(16):
    pieces=[]
    for idx,ch in enumerate(str(v)):
        offset=0 if v<10 else (-1.92 if not idx else .82)
        for code,(x,y) in zip('abcdefg',[(0,1.85),(1.01,.925),(1.01,-.925),(0,-1.85),(-1.01,-.925),(-1.01,.925),(0,0)]):
            if code not in digits[int(ch)]:continue
            width,h=(2.72,.71) if code in 'adg' else (.7,2.25)
            pieces.append(block(offset+(0 if ch=='1' else x),-14.62,2.9+y-h/2,width,1.38,h))
    cutter=pieces[0]
    for a in pieces[1:]:cutter=cutter.union(a)
    wheel=wheel.cut(turn(cutter,22.5*v))
for key,s in [('Bastion',body),('Health',wheel),('Spindle',base)]:
 save(s,'Gate/'+key)
# Common currency, plus markers. Stored in the four bored columns below the Hatchlings.
coin=disk(6.65,0,2.8).edges('>Z').chamfer(.3).cut(poly([(0,5),(-3.45,-.6),(-.6,-.6),(-1.4,-5),(3.6,1),(.7,1),(1.5,5)],5,-1))
save(coin,'Map/Spark')
for name,n,r in [('Venom',3,6.7),('Lock',4,6.45),('Used',24,6.35),('Lead',6,6.6)]:
 s=cq.Workplane().polygon(n,r*2).extrude(2.4).edges('>Z').chamfer(.26)
 if name!='Lead':s=s.cut(disk(3.7 if name=='Used' else 1.95,-1,5))
 save(s,'Markers/'+name)
p=BASE/'src/packing.json'
pack=json.loads(p.read_text())
tray=pack['Forest']
tray[:]=[a for a in tray if not a[0].startswith(('Gate/','Markers/','Map/Spark'))]
for x in [-58,58]:
 for key,shade,z,rx,rz in [('Spindle','rock',2,0,0),('Health','shell',3.6,0,22.5),('Bastion','green' if x<0 else 'coral',9.7,0,0),('Crown','shell',35,180,0)]:
  tray.append(['Gate/'+key,shade,x,-50,z,rx,rz])
for j,items in enumerate([['Spark']*6,['Venom']*8,['Venom']*8,['Lock']*4+['Used']*4+['Lead']]):
 z=2
 for n in items:
  tray.append([('Map/' if n=='Spark' else 'Markers/')+n,dict(Spark='coral',Venom='jade',Lock='rock',Used='shell',Lead='coral')[n],63.8,[64,42.7,21.4,.1][j],round(z,3),0,0])
  z+=2.8 if n=='Spark' else 2.4
 assert z<=24
p.write_text(json.dumps(pack,indent=1))
# Crown stem clearance in both orientations and in transit.
crown=cq.importers.importStep(str(BASE/'STEP/Gate/Crown.step')).rotate((0,0,0),(1,0,0),180)
def check(s,t):
 assert sum(x.Volume() for x in s.intersect(t).solids().vals())<1e-6
mounted=body.translate((0,0,7.7))
check(base,mounted)
for h,angle in [(h,0) for h in range(33,43)]+[(42,a) for a in range(5,91,5)]+[(41,90),(40,90)]:
 c=turn(crown,angle).translate((0,0,h))
 check(mounted,c);check(base,c)
for i in range(16):
 w=turn(wheel,22.5*i).translate((0,0,1.6))
 check(w,base);check(w,mounted)
print('16 health readings. Bore radial clearance 0.30 mm, headroom 0.30 mm. Crown low 33, raised 40, turning at 42 mm. No CAD overlap.')
