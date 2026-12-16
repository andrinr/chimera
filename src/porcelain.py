"""Blender batch for the two field guides. White bodies with optional accent paint."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
import render as r
from render import at,rot,part
r.porcelain=True
r.OUT=r.OUT/'glaze'
r.OUT.mkdir(exist_ok=True)
for material,rgb in [(r.jade,(.024,.42,.375)),(r.coral,(.91,.195,.065)),(r.shell,(.93,.945,.96)),(r.gold,(.98,.52,.034)),(r.rock,(.055,.107,.184))]:
    bs=material.node_tree.nodes.get('Principled BSDF').inputs
    for key,val in [('Base Color',(*rgb,1)),('Metallic',0),('Roughness',.29),('Coat Weight',.34),('Coat Roughness',.19)]:
        bs[key].default_value=val
cards=[]
for v in json.loads((r.ROOT/'src/formats.json').read_text()):
    cards+=v['creatures']+[i+16 for i in v['upgrades']]
    for n,values in v['stats'].items():
        i=int(n)-1
        r.units[i]=(r.units[i][0],*values,*r.units[i][3:])
def valley(name):
    r.clear();r.look='clay'
    mini=name=='mini-valley'
    for x,y,key,color in [(-40,0,'Plain',r.shell),(0,0,'Seal',r.rock),(40,0,'Plain',r.shell),(-20,-34.641016,'Plain',r.shell),(20,-34.641016,'Plain',r.shell),(-20,34.641016,'Mountain',r.rock),(20,34.641016,'Water',r.jade)]:
        part('Map/'+key,color,at(x,y,-3))
    for i,x,angle in zip([13,16,14] if mini else [2,12,15],[-40,0,40],[24,0,-13]):
        P=at(x,0,-.9)@rot('Z',angle)
        if i==12:
            r.creature(i,P,step=3)
            continue
        team=r.coral if x==40 else r.jade
        part('Base/Axle',team,P)
        part('Base/Dial',team,P@at(0,0,2.4)@rot('Z',-36*r.units[i-1][2]))
        part('Base/Dial',team,P@at(0,0,8.8)@rot('Z',-36*r.units[i-1][1]))
        part(r.bodyfile(i),r.shell,P@at(0,0,15.6))
    part('Map/Spark',r.coral,at(-20,-34.641016,-1.5))
    part('Map/Spring',r.jade,at(20,-34.641016,-1.5))
    r.shoot(name,(0,0,15),17 if mini else -12,35,161,1360,960,True)
shots=['mini-valley','medium-valley']+['card'+str(i) for i in sorted(set(cards)|set(range(1,17)))]+['step1','step2','step3','step4','wing-ready','wing-spent','wing-parts','wing-slide','lock-low','lock-high','lock-parts','eye-open','eye-closed','eye-parts','joined','joining','graft-3','bank']
if __name__=='__main__':
 for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or shots:
     (valley if name.endswith('-valley') else r.shot)(name)
