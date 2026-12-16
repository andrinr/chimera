"""A single short print tests both orientations and the actual rotor scale."""
from insignia import *
from style import save
import shutil
s=block(0,0,0,48,15,1.8,1).union(block(0,5.5,1.55,48,4,8.65,.55))
s=cutface(s,'Heal',-19,5.95,3.50,6.20,.78,True)
s=cues(s,-13.3,5.95,3.50,2,True,True)
for x,key in [(-6,'Attack'),(2.5,'Return'),(11,'Share'),(19.5,'Ready')]:
 s=cutface(s,key,x,5.95,3.50,6.2,.78,True)
for x,key in [(-19,'Heal'),(-10,'Save')]:
 s=cutface(s,key,x,-2,1.8,5.95)
for x,key in [(-2,'Cross'),(5,'Block'),(12,'Hit'),(19,'Shift')]:
 s=cutface(s,key,x,-2,1.8,4.18,.60)
save(s,'ElementTest/Ability-check')
out=base/'Guide/dist'
shutil.copy(base/'STL/ElementTest/Ability-check.stl',out/'Ability-check.stl')
def path(lines):
 return ' '.join('M'+' '.join(f'{12+3*x:.3f},{12-3*y:.3f}' for x,y in line)+'Z' for line in lines)
data={k:path(v+islands.get(k,[])) for k,v in glyph.items()}
(base/'Guide/print-icons.js').write_text('const printIcons='+json.dumps(data,separators=(',',':'))+';\n')
shutil.copy(base/'Guide/print-icons.js',out/'print-icons.js')
print('Test strip 48 × 15 × 10.2 mm. 5 vertical, 2 top and 4 small rotor marks.')
