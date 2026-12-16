"""Portraits after drafting. Keep existing CAD and change the base spool."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import porcelain, render as r
from render import at,rot
original=r.part
def team_part(name,material,*args,**kwargs):
    if name in ('Base/Axle','Base/Dial'):material=r.coral
    return original(name,material,*args,**kwargs)
r.part=team_part
out=r.OUT;r.OUT=out/'south';r.OUT.mkdir(exist_ok=True)
for i in (list(map(int,sys.argv[sys.argv.index("--")+1:])) if "--" in sys.argv else []) or range(1,17):r.shot('card'+str(i))
r.OUT=out
r.clear();r.look='clay'
for x,team,angle in [(-21,r.jade,16),(21,r.coral,-16)]:
    root=at(x,0,0)@rot('Z',angle)
    original('Base/Axle',team,root)
    for z,v in [(2.4,5),(8.8,2)]:original('Base/Dial',team,root@at(0,0,z)@rot('Z',-36*v))
    original(r.bodyfile(13),r.shell,root@at(0,0,15.6))
r.shoot('owners',(0,0,24),0,19,87,1100,775,True)
