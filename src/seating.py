"""Final STEP checks in assembled coordinates. Positive volume denotes interference."""
import cadquery as cq,json
from pathlib import Path
def load(key):
 return cq.importers.importStep(str(next(Path('STEP').glob(key+'.step'))))
def validate(a,b):
 v=sum(s.Volume() for s in a.intersect(b).solids().vals())
 assert v<.0001,v
plain=load('Map/Plain')
for key,y,z in [('Map/Spark',0,1.5),('Map/Spring',-3,2.1),('Gate/Spindle',0,2.1)]:
 item=load(key).translate((0,y,z))
 validate(plain,item)
 print(key,'clear on plain at',y,z,flush=True)
data=json.loads(Path('src/packing.json').read_text())
def place(row):
 name,_,x,y,z,rx,rz=row
 part=load(name)
 if rx:part=part.rotate((0,0,0),(1,0,0),rx)
 if rz:part=part.rotate((0,0,0),(0,0,1),rz)
 return part.translate((x,y,z))
grid=place(data['Secured'][-1])
validate(grid,load('Case/Figures'))
validate(grid,load('Case/Field').translate((0,0,64.8)))
print('Both cases clear seated grid',flush=True)
for row in data['Grove']:
 if row[0].startswith(('ElementBodies/','Rail/','Eye/')):
    item=place(row)
    for lift in [0,1.5,3.8,7,12]:
        validate(grid.translate((0,0,lift)),item)
    print(row[0],'clear seated and at 1.5, 3.8, 7 and 12 mm lift',flush=True)
