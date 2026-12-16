"""Close-up product views from the final meshes, no simulated ink or overlays."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import porcelain,render as r
from render import part,at,rot,shoot,clear
r.look='clay'
clear()
part('ElementTest/Ability-check',r.shell)
shoot('mark-test',(0,0,4),-15,30,62,1000,465,True)
# Use a fixed lens to inspect the boss at the physical dial pointer.
r.fit_product=lambda *args:None
clear()
part('Base/Axle',r.rock)
part('Base/Dial',r.shell,at(0,0,2.4)@rot('Z',-36*5))
part('Base/Dial',r.red,at(0,0,8.8)@rot('Z',-36*2))
part(r.bodyfile(13),r.jade,at(0,0,15.6))
shoot('mark-yarrow',(0,-14.9,21.8),-9,11,28,1000,590,True)
clear()
part(r.clipfile(9),r.jade)
shoot('mark-clip',(0,10,4),-8,69,25,1000,590,True)
clear()
part(r.clipfile(24),r.jade)
shoot('mark-rotor',(0,1,1),-14,67,27,1000,650,True)
