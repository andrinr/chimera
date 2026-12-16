"""Orthographic assembly and inventory renders, reconciled with the plate manifests."""
import sys,json,csv,math,bpy
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent))
import porcelain,render as r
from render import at,rot,part,V,S,scene,Vector
from mathutils import Matrix
data=json.loads((r.ROOT/'src/packing.json').read_text())
colors=dict(Teal=r.jade,Copper=r.coral,White=r.shell,Gold=r.gold)
def manifest(name):
    cnt=Counter()
    for row in csv.DictReader((r.OUT.parents[1]/(name+'.csv')).open()):
        cnt[row['Part'][4:-4],row['Spool']]+=int(row['Quantity'])
    return cnt
def packed(name):
    inventory=manifest('Mini')
    if name=='medium':inventory+=manifest('Medium')
    stock=inventory.copy()
    def key(n):return next((r.ROOT/'STL').glob(n+'.stl')).relative_to(r.ROOT/'STL').with_suffix('').as_posix()
    def want(n):return any(stock[n,c] for c in colors)
    rows=[[],[]]
    for k,layer in enumerate(('Grove','Forest')):
        records=data[layer]
        skip=0
        for i,(n,t,x,y,z,rx,rz) in enumerate(records):
            if skip:skip-=1;continue
            if n=='Base/Axle' and not want(key(records[i+3][0])):skip=3;continue
            if n=='Rail/Shoe' and not want(key(records[i+1][0])):skip=2;continue
            n=key(n)
            if not want(n):continue
            c=next(c for c in colors if stock[n,c])
            if n=='Base/Axle':team=c
            if n=='Base/Dial':c=team
            if n=='Gate/Bastion':c='Copper' if t=='coral' else 'Teal'
            assert stock[n,c],(n,c)
            stock[n,c]-=1
            rows[k].append((n,c,at(x,y,z)@rot('Z',rz)@rot('X',rx)))
    assert not +stock,str(+stock)
    print(name,list(map(len,rows)),flush=True)
    return rows,inventory
def add(n,c,p):
    o=part(n,colors[c],p,0)
    if n.startswith('ElementBodies/'):
        assert c=='White' and o.data.materials[0]==colors[c] and len(o.data.materials)==3
        return o
    assert o.data.materials[0]==colors[c],(n,c,o.data.materials[0].name)
    return o
def photograph(name,focus,angle,el,span,w,h):
    a=math.radians(angle);e=math.radians(el)
    cam=bpy.data.cameras.new('Diagram');cam.type='ORTHO';cam.ortho_scale=span*S
    c=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(c);scene.camera=c
    c.location=V(focus)+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*36
    c.rotation_euler=(V(focus)-c.location).to_track_quat('-Z','Y').to_euler()
    r.bg.inputs[0].default_value=(.75,.85,1,1);r.bg.inputs[1].default_value=.67
    scene.view_settings.exposure=-.68
    scene.cycles.samples=10
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.filepath=str(r.OUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def exploded(name,layers):
    r.clear()
    for n,c,z,rx in [('Figures','White',0,0),('Keeper','White',286,180),('Field','White',388,0),('Cover','White',679,0)]:
        add('Case/'+n,c,at(0,0,z)@rot('X',rx))
    for row,dz in zip(layers,[130,525]):
        for n,c,p in row:add(n,c,at(0,0,dz)@p)
    for z in [50,285,530,760]:
        r.light((-170,-240,z+55),720,205,(1,.87,.77),(0,0,z))
        r.light((250,105,z+60),800,160,(.8,.94,1),(0,0,z))
    photograph(name+'-case',(0,0,352),19,21,772,840,2160)
def loose(name,stock):
    r.clear()
    groups=['ElementBodies','Base','Eye','Elements','Rail','Gate','Graft','Markers','Map']
    objects=[]
    for (n,c),qty in sorted(stock.items(),key=lambda kv:(groups.index(kv[0][0].split('/')[0]),kv[0])):
        for i in range(qty):
            o=add(n,c,rot('X',-32))
            pts=[o.matrix_world@Vector(v)/S for v in o.bound_box]
            lo=Vector(min(p[k] for p in pts) for k in range(3));hi=Vector(max(p[k] for p in pts) for k in range(3))
            objects.append((o,hi.x-lo.x+5,hi.y-lo.y+5,(lo+hi)/2,groups.index(n.split('/')[0])))
    width=393
    rows=[]
    for item in objects:
        if not rows or sum(o[1] for o in rows[-1])+item[1]>width or (item[-1] in (1,3,5,8) and item[-1]!=rows[-1][-1][-1]):rows.append([])
        rows[-1].append(item)
    y=0
    for row in rows:
        height=max(o[2] for o in row);x=-sum(o[1] for o in row)/2
        for o,w,h,center,k in row:
            o.matrix_world=at(x+w/2-center.x,y-height/2-center.y,-center.z)@o.matrix_world
            x+=w
        y-=height
    span=abs(y)+16
    for dy in range(0,int(span)+50,210):
        r.light((-130,-dy+65,238),1400,202,(1,.92,.84),(0,-dy,0))
        r.light((215,-dy-110,165),680,172,(.8,.91,1),(0,-dy,0))
    photograph(name+'-loose',(0,y/2,0),0,90,max(width,span),1572,round(span*4))
for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or ['mini','medium']:
    layers,stock=packed(name)
    exploded(name,layers)
    loose(name,stock)
    if name=='medium':loose('extra',manifest('Medium'))
