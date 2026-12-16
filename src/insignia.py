"""Physical keyword marks. XY is the face of a flat tool, XZ on the plinth.
One shape vocabulary exports both the engraving cutters and the web legend.
All lengths in the glyphs use a nominal 6 mm square, Y points up.
"""
from model import *
from sculpt import shapes,affinity
from math import radians
import json
base=Path(__file__).resolve().parents[1]
def rect(x,y,w,h):
 return [(x+w*u/2,y+h*v/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def ring(x,y,r,n=10):return [(x+r*cos(2*pi*k/n),y+r*sin(2*pi*k/n)) for k in range(n)]
def flip(a):return [(-x,-y) for x,y in a]
arrow=[(-2.95,.56),(.55,.56),(.55,-.27),(3,1.37),(.55,3),(.55,2.07),(-2.95,2.07)]
shield=[(-2.87,2.72),(2.87,2.72),(2.61,-.65),(1.42,-2.05),(0,-3),(-1.42,-2.05),(-2.61,-.65)]
cross=[(-.87,3),(.87,3),(.87,.87),(3,.87),(3,-.87),(.87,-.87),(.87,-3),(-.87,-3),(-.87,-.87),(-3,-.87),(-3,.87),(-.87,.87)]
glyph={
 'Heal':[cross],
 'Shift':[arrow,flip(arrow)],
 'Move':[[(-3,-.7),(.12,-.7),(.12,-2.5),(3,0),(.12,2.5),(.12,.7),(-3,.7)]],
 'Attack':[[(-2.98,-2.1),(-2,-1.11),(-2.96,-.12),(-2.15,.73),(-1.11,-.31),(1.38,2.55),(3,3),(2.56,1.32),(-.31,-1.11),(.72,-2.14),(-.12,-2.95),(-1.1,-1.99),(-2.1,-2.99)]],
 'Hit':[[(-3,0),(-1.56,.88),(-2.1,2.28),(-.72,1.66),(0,3),(.72,1.66),(2.1,2.28),(1.56,.88),(3,0),(1.56,-.88),(2.1,-2.28),(.72,-1.66),(0,-3),(-.72,-1.66),(-2.1,-2.28),(-1.56,-.88)]],
 'Share':[[(-3,.81),(-1.35,.81),(1.3,2.17),(1.3,2.92),(3,2.92),(3,.98),(1.6,.98),(-.16,0),(1.6,-.98),(3,-.98),(3,-2.92),(1.3,-2.92),(1.3,-2.17),(-1.35,-.81),(-3,-.81)]],
 'Return':[[(-3,.65),(-.75,2.95),(-.75,1.57),(1.63,1.57),(2.9,.21),(2.9,-1.51),(1.55,-2.9),(-1.19,-2.9),(-1.19,-1.5),(1.01,-1.5),(1.5,-1),(1.5,-.36),(.95,.15),(-.75,.15),(-.75,-.81)]],
 'Ready':[[(-3,.78),(-1,2.85),(1.26,2.85),(3,1.16),(3,-1.28),(1.34,-2.96),(-.57,-2.96),(-.57,-1.63),(.8,-1.63),(1.64,-.76),(1.64,.68),(.8,1.53),(-.53,1.53),(-1.23,.78),(-.3,-.1),(-3,-.86)]],
 'Cross':[[(-3,-.45),(-.94,2.95),(.39,1.11),(1.33,2.15),(3,-.45)],[(-3,-1.51),(-1.6,-1.13),(.2,-1.61),(1.61,-1.13),(3,-1.51),(3,-2.92),(1.61,-2.54),(.1,-3),(-1.6,-2.53),(-3,-2.92)]],
 'Lock':[[(-2.6,-2.85),(-2.6,.7),(-1.9,.7),(-1.9,1.87),(-.94,2.94),(.94,2.94),(1.9,1.87),(1.9,.7),(2.6,.7),(2.6,-2.85)]],
 'Block':[shield],'Save':[shield],
 'Guard':[[(-3,2.7),(-.55,2.7),(-.55,-2.7),(-2.78,-1.08)],[(.55,2.7),(3,2.7),(2.78,-1.08),(.55,-2.7)]],
 'Hatch':[[(0,3),(2,1.14),(2.6,-1.12),(1.28,-2.78),(-1.28,-2.78),(-2.6,-1.12),(-2,1.14)]],
 'Copy':[rect(-1.31,.83,2.4,4.2),rect(1.31,-.83,2.4,4.2)],
 'Ride':[rect(0,-1.3,5.9,1.9),ring(0,1.62,1.22)],
 'Root':[[(0,-3),(-3,-.1),(-2.08,.84),(-.68,-.58),(-.68,2.86),(.68,2.86),(.68,-.58),(2.08,.84),(3,-.1)]],
 'Poison':[[(0,3),(2.32,-.74),(2,-2.15),(0,-3),(-2,-2.15),(-2.32,-.74)]],
 'Reach':[rect(-2.33,0,1.31,5),rect(2.33,0,1.31,5),rect(0,0,1.36,1.36)],
 'Fit':[[(-2.9,2.5),(-1.48,2.5),(-1.48,-.9),(1.48,-.9),(1.48,2.5),(2.9,2.5),(2.9,-2.5),(-2.9,-2.5)]]
}
# Islands left at face level make the check, bar and padlock readable in relief.
islands={'Save':[[(-1.91,.34),(-1.13,1.12),(-.38,.31),(1.29,1.95),(2.01,1.14),(-.4,-1.21)]],
 'Block':[rect(0,.46,3.36,1.3)],'Lock':[rect(0,1.28,1.6,1.24)]}
bodies=['','Hatch','Attack','Share','Copy','Ride','Move','Lock','Shift','Return','Fit','Attack','Ready','Heal','Shift','Shift','Attack']
gear=['','Cross','Move','Shift','Shift','Root','Shift','Block','Hit','Heal','Save','Block','Guard','Attack','Poison','Hit','Heal','Hit','Attack','Hit','Reach','Heal','Fit','Heal','Shift']
counts={2:1,6:1,7:1,9:2,11:1,12:1,13:2,16:2}
values={2:1,7:1,9:1,10:2,13:1,15:1,16:1,17:2,18:1,20:2,21:1,23:1}
act={1,4,5,7,10,12,13,15}
tools={3,4,6,21,22,23}
def cutface(s,key,x,y,z,span,depth=.70,vertical=False):
 def cutter(p):
  pts=[(x+u*span/6,y+v*span/6) for u,v in p]
  return front(pts,z+depth,3.2) if vertical else poly(pts,2,z-depth)
 for outline in glyph[key]:
  a=cutter(outline)
  for hole in islands.get(key,[]):a=a.cut(cutter(hole))
  s=s.cut(a)
 return s
def cues(s,x,y,z,count,active,vertical):
 paths=[]
 if active:paths.append([(x-.85,y+2.75),(x+1.06,y+1.6),(x-.85,y+.45)])
 for k in range(count):
  paths.append(ring(x,y+(-.64-k*1.79 if active else (k-(count-1)/2)*2.16),.66))
 for p in paths:s=s.cut(front(p,z+.68,3) if vertical else poly(p,1.6,z-.68))
 return s
def body(s,i):
 # Chamfered base rests directly on the 32 mm dial platform, facing the pointer.
 z=6.61;face=-15.06
 plaque=block(0,face+2.73,2.64,17.44,5.46,7.94,.57).edges('<Z').chamfer(.57).edges('>Z').chamfer(.39)
 s=s.union(plaque)
 s=cutface(s,bodies[i],.16,z,face,6.20,.78,True)
 flags=[v for v in shapes if affinity[i-1]&v]
 for k,f in enumerate(flags):
  x,y,r=-6.11,z+(k-.5)*3.53,1.47
  if len(flags)==3:x,y,r=[(-6.62,z-1.78,1.31),(-4.93,z,1.18),(-6.62,z+1.78,1.31)][k]
  s=s.cut(front([(x+r*u,y+r*v) for u,v in shapes[f]],face+.74,3))
 if len(s.shells().vals())>1:s=W().newObject([cq.Solid.makeSolid(max(s.shells().vals(),key=lambda sh:sh.Area()))])
 return cues(s,6.04,z,face,counts.get(i,0),i in act,True)
def upgrade(s,i):
 y=10.38
 # Keep the same keyed spring, underside, spacing and low force strip.
 s=s.union(block(0,y,0,9.54,8.06,4.40,1.04).edges('>Z').chamfer(.24))
 s=cutface(s,gear[i],-.92,y,4.40,5.95)
 return cues(s,3.08,y,4.40,values.get(i,0),i in tools,False)
def side_tool(s,i):
 x,y={1:(0,-6.18),11:(-5.18,-3.37),19:(-5.95,1.69),24:(0,6.18)}[i]
 s=s.union(disk(3.22,0,1.8).translate((x,y,0)))
 return cutface(s,gear[i],x,y,1.8,4.18,.60)
def mark(s,name):
 family,part=name.split('/')
 if not part[:2].isdigit():return s
 fn={'ElementBodies':body,'Elements':upgrade,'Rail':side_tool}.get(family)
 return fn(s,int(part[:2])) if fn else s
if __name__=='__main__':
 from style import save
 # Run once on the fresh, unmarked output of style.py.
 for d in ['Rail','Elements','ElementBodies']:
  if len(sys.argv)>1 and d not in sys.argv[1:]:continue
  for path in sorted((base/'STEP'/d).glob('[0-9]*.step')):
   name=d+'/'+path.stem
   print(name,flush=True)
   s=cq.importers.importStep(str(path))
   save(mark(s,name),name)
