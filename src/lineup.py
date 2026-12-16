"""A portrait of four finished miniatures with one of each force color."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import porcelain,render as r
from render import part,at,rot
r.clear();r.look='clay'
for x,i,ang in [(-63,8,18),(-21,7,12),(21,3,-12),(63,16,-22)]:
    P=at(x,0,0)@rot('Z',ang)
    team=r.jade if x<0 else r.coral
    part('Base/Axle',team,P)
    for h,j in [(2.4,2),(8.8,1)]:part('Base/Dial',team,P@at(0,0,h)@rot('Z',-36*r.units[i-1][j]))
    part(r.bodyfile(i),r.shell,P@at(0,0,15.6))
r.shoot('lineup',(0,0,24),0,14,182,1320,490,True)
