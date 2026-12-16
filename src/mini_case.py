"""CHIMERA Mini | millimetres | run from the repository with the CAD environment."""
import cadquery as cq, sys, json, csv, math
from pathlib import Path
from collections import Counter
import numpy as np
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'src'))
from model import block,disk,poly,W
from bodies import site
from check import read
from verify import verify
from clean import clean
OUT=BASE/'Mini-case';OUT.mkdir(exist_ok=True)
manifest=list(csv.DictReader((BASE/'docs/Mini.csv').open()))
inventory=Counter()
for r in manifest:inventory[r['Part'][4:-4],r['Spool']]+=int(r['Quantity'])
rows=[];steps={}
def add(key,x,y,z,rx=0,rz=0,color='White',layer=0):
 if '*' in key:key=str(next((BASE/'STL').glob(key+'.stl')).relative_to(BASE/'STL'))[:-4]
 assert inventory[key,color]>0,(key,color)
 inventory[key,color]-=1;rows.append([key,color,x,y,z,rx,rz,layer])
def write(o,name):
 assert len(o.solids().vals())==1 and o.val().isValid()
 cq.exporters.export(o,str(OUT/(name+'.step')))
 back=cq.importers.importStep(str(OUT/(name+'.step')))
 assert back.val().isValid() and len(back.solids().vals())==1
 p=OUT/(name+'.stl');cq.exporters.export(back,str(p),tolerance=.04,angularTolerance=.13);clean(p);verify(p)
 print(name,round(back.val().Volume(),1),flush=True)
def cyl(x,y,z,r,h):return disk(r,z,h).translate((x,y,0))
def cover_post(end):
 shoulder=block(0,0,2.15,11.58,5.75,end-2.15,.62)
 pin=block(0,0,end-.12,6.65,2.72,2.42,.22)
 tip=W().workplane(offset=end+2.29).rect(6.52,2.64).workplane(offset=1.51).rect(3.1,1.12).loft(ruled=True)
 return shoulder.union(pin).union(tip)
def make():
 # Outer rim, 2.2 mm walls, 2 mm floor. Chamfers and through cuts print upright.
 tub=block(0,0,0,158,132,62,3.4).cut(block(0,0,2,153.6,127.6,62,2.2))
 lid=block(0,0,0,163.0,137.0,7.6,4.7).cut(block(0,0,2.4,159.0,133.0,7,3.45))
 for x in (-37.5,37.5):
  for side in (-1,1):
   lid=lid.cut(block(x,side*68.5,-1,11,1.7,10))
   tub=tub.cut(block(x,side*66,-1,11,1.25,65))
 # Printed top down. A V notch at the front matches the base.
 lid=lid.cut(poly([(-5,69.5),(0,66.95),(5,69.5)],10,-1))
 tub=tub.cut(poly([(-5,-67),(0,-64.45),(5,-67)],65,-1))
 tub=tub.union(block(0,13.5,1.8,154,1.8,37.6))
 for x in (-67,0,67):tub=tub.union(block(x,13.5,38,13,1.8,23.8))
 for x in (-43,0,43):
  tub=tub.union(block(x,39.1,1.8,1.8,50,37.6))
 # There is no floor overhang. Lift the insert from the ends.
 for sign in (-1,1):
  tub=tub.cut(block(78*sign,39.1,41,9,23,25,2))
  x=59.9*sign;y=39.1
  tube=cyl(x,y,1.85,16.95,7.15).cut(cyl(x,y,5,15.55,6))
  tub=tub.union(tube)
  add('Gate/Spindle',x,y,5);add('Gate/Health',x,y,6.6,0,22.5)
  add('Gate/Bastion',x,y,12.7,color='Teal' if sign<0 else 'Copper')
  add('Gate/Crown',x,y,38,180)
  x=21.5*sign
  # Access through inner and rear lips. Bottom pad under the shorter stack.
  for cy in (13.5,65):
   tub=tub.cut(block(x,cy,7,18,6,58))
  pile=['Plain']*12 if sign<0 else ['Entry']*4+['Water']*2+['Mountain']*2+['Seal']*3
  if sign>0:tub=tub.union(block(x,39.1,1.8,40.5,46.8,3.2,4))
  for i,kind in enumerate(pile):
   add('Map/'+kind,x,39.1,2+(12-len(pile)+i)*3,color=('Teal' if i<2 else 'Copper') if kind=='Entry' else 'Gold' if kind=='Seal' else 'White')
 # Close circular seats with a directional notch and matching lid pilots.
 for i,unit in enumerate([3,6,8,9,11,13,14,16]):
  x=(i%4-1.5)*37.5;y=-6.5 if i<4 else -44
  ring=cyl(x,y,1.8,18,4.55).cut(cyl(x,y,1.7,16.56,6))
  ring=ring.cut(block(x,y-16,0,7,7,9))
  tub=tub.union(ring)
  team='Teal' if i<4 else 'Copper'
  add('Base/Axle',x,y,2,color=team)
  for z in (4.4,10.8):add('Base/Dial',x,y,z,color=team)
  add('ElementBodies/%02d-*'%unit,x,y,17.6)
  h,ys=site(unit);cy=y+(ys[1] if len(ys)==3 else ys[0])
  lid=lid.union(cover_post(64.4-17.6-h-.46).translate((x,-cy,0)))
 # Caddy rests on the tops of the three partitions. Fixed floors limit loose vertical travel.
 tr=block(0,0,0,152.4,48.2,22,2.7)
 def pocket(x,y,w,d,z):
  nonlocal tr
  tr=tr.cut(block(x,y,z,w,d,25,.65))
 def place(key,x,y,z,rx=0,rz=0,color='White'):
  add(key,x,y+39.1,z+39.4,rx,rz,color,1)
 a=-74.1
 for c,w in enumerate([25.8,17.6,18.6,18.4,15.2,21.5,21.5]):
  x=a+w/2;a+=w+1.6
  if c<4:
   group=[['Elements/02-*','Elements/07-*','Elements/09-*','Elements/13-*'],['Elements/17-*','Elements/04-*','Elements/10-*'],['Graft/Sleeve']*2,['Map/Spring']*2][c]
   z=[3.5,7.5,5.4,14.8][c];h=[4.4,4.4,7.63,2.95][c]
   pocket(x,0,w,[34,34.8,30.5,27.5][c],z)
   for j,key in enumerate(group):
    v=read(next((BASE/'STL').glob(key+'.stl')))['v'].reshape(-1,3);off=(v.min(0)+v.max(0))/2
    place(key,x-float(off[0]),-float(off[1]),z+j*h,color='Gold' if c==3 else 'White')
  elif c==4:
   for y,qty,h,z in [(-10.1,6,2.8,4),(10.1,4,2.4,11.1)]:
    pocket(x,y,w,16.5,z)
    for j in range(qty):place('Map/Spark' if y<0 else ('Markers/Used' if j else 'Markers/Lead'),x,y,z+j*h,color='Gold' if y<0 else 'White')
  else:
   for j,y in enumerate([-11.2,11.2]):
    if c==6 and j==1:
     tr=tr.cut(cyl(x,y,-1,8,25));continue
    pocket(x,y,w,20.7,11.3)
    tr=tr.cut(cyl(x,y,9.9,3.38,3))
    n=[1,11,24][(c-5)*2+j]
    place('Rail/Pin',x,y,9.9);place('Rail/%02d-*'%n,x,y,13.4,180);place('Rail/Shoe',x,y,13.7)
 # Leave a thumb channel beside each wheel.
 for x in (40.25,):
  tr=tr.cut(block(x,0,15,10,9,9,.8))
 # Access notches across banks. Keep internal barriers taller than any free space.
 for x in (-61.2,-37.9,-18.2,1.8):
  tr=tr.cut(block(x,-18.8,13,10,13,11,1))
 # Finger notch from the rear rim and a pull-through hole in the last corner.
 tr=tr.cut(block(20.3,0,13,11,11,12,1))
 for x in (40.4,63.5):
  for y in (20,-20):tr=tr.cut(block(x,y,13.5,10,11,11,1))
 assert not +inventory and len(rows)==93
 (OUT/'Packing.json').write_text(json.dumps(rows,indent=1))
 for body,n in [(tub,'01-Base'),(tr,'02-Insert'),(lid,'03-Lid')]:write(body,n)
 # The lid prints upside down with its fingers pointing away from the bed.
 import struct
 meshes=[]
 for part,dy in [('03-Lid',-28.1),('02-Insert',72.5)]:
  mesh=read(OUT/(part+'.stl'))
  mesh['v'][:,:,1]+=dy
  meshes.append(mesh)
 plate=np.concatenate(meshes)
 assert np.max(np.ptp(plate['v'].reshape(-1,3),axis=0)[:2])<=220
 header=b'Chimera Mini / print lid pins up'.ljust(80)+struct.pack('<I',len(plate))
 (OUT/'02-Lid-and-insert.stl').write_bytes(header+plate.tobytes())
if __name__=='__main__':make()
