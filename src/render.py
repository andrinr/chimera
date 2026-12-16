"""Blender Cycles product photography from print meshes. Pass shot names after --."""
import bpy, math,sys,struct
from pathlib import Path
from mathutils import Vector,Matrix
from math import radians as rad,cos,sin,pi
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Guide'/'dist'/'art'
OUT.mkdir(parents=True,exist_ok=True)
S=.025
def V(p):return Vector(p)*S
def rot(k,a):return Matrix.Rotation(rad(a),4,k)
def at(*p):return Matrix.Translation(V(p))
I=Matrix.Identity(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
scene.render.image_settings.file_format='PNG';scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('studio')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
scene.view_settings.look='AgX - High Contrast'
def mat(name,color,metal=.05,rough=.39):
 m=bpy.data.materials.new(name);m.use_nodes=True
 node=m.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=(*color,1)
 node.inputs['Metallic'].default_value=metal;node.inputs['Roughness'].default_value=rough
 return m
gold=mat('Hammered gold',(.98,.52,.034),.05,.28)
brass=mat('Antique brass',(.4,.16,.04),.52)
green=mat('Patina',(.026,.275,.246),.25)
jade=mat('Jade',(.049,.37,.32),.03)
blue=mat('Petrol',(.022,.125,.15),.37)
red=mat('Cinnabar',(.62,.093,.033),.25)
coral=mat('Terracotta',(.76,.185,.063),.02)
shell=mat('Carved bone',(.94,.95,.96),.02)
black=mat('Basalt',(.012,.032,.041),.2,.52)
rock=mat('Blue slate',(.048,.085,.12),.02,.47)
paper=mat('Limestone',(.72,.65,.5),0,.73)
clay=mat('Ivory study',(.79,.84,.82),0,.8)
vellum=mat('Parchment',(.70,.57,.38),0,.8)
draft=mat('Drafting surface',(.078,.166,.26),.03,.78)
porcelain=False
look=None
sys.path.insert(0,str(ROOT/'src'))
import paint
def painted(mesh,i):
 groups=paint.faces(i)
 assert len(groups)==len(mesh.polygons),('Run paint_mesh.py after any STL build',i)
 for color in paint.swatches(i):
  m=shell.copy();m.name='Paint '+str(i)+' '+color
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Base Color'].default_value=tuple((v/255)**2.2 for v in bytes.fromhex(color[1:]))+(1,)
  p.inputs['Roughness'].default_value=.42
  mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',list(groups))
cache={}
def part(name,material,pose=I,bevel=.105):
 # Bodies use a white print with two optional brush accents.
 if name in ('Base/Dial','Base/Axle'):material=coral if material==coral else jade
 elif name in ('Map/Entry','Map/Nexus','Gate/Bastion'):material=coral if material==coral else jade
 elif name in ('Map/Seal','Map/Spark','Map/Spring'):material=gold
 elif not name.startswith('studies/'):material=shell
 if look=='clay' and not porcelain:material=clay
 key=(name,material.name)
 if key not in cache:
  path=ROOT/'Guide'/f'{name}.stl' if name.startswith('studies/') else next((ROOT/'STL').glob(name+'.stl'))
  data=path.read_bytes()
  verts={};faces=[]
  for tr in struct.iter_unpack('<12fH',data[84:]):
   faces.append([verts.setdefault(tr[j:j+3],len(verts)) for j in (3,6,9)])
  mesh=bpy.data.meshes.new(name);mesh.from_pydata([V(p) for p in verts],[],faces);mesh.update()
  mesh.materials.append(material)
  if name.startswith('ElementBodies/'):painted(mesh,int(name.split('/')[1][:2]))
  cache[key]=mesh
 o=bpy.data.objects.new(name,cache[key]);scene.collection.objects.link(o);o.matrix_world=pose
 if bevel:
  b=o.modifiers.new('Edge glint','BEVEL');b.width=bevel*S;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.45;b.use_clamp_overlap=True
  b.harden_normals=True
 return o
def clear():
 for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
def light(pos,power,size,color,target):
 a=bpy.data.lights.new('Softbox','AREA');a.energy=power;a.shape='DISK';a.size=size*S;a.color=color
 o=bpy.data.objects.new('Light',a);scene.collection.objects.link(o);o.location=V(pos);o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def contact_surface(span):
 # Render a local occlusion shadow into the transparent film. Its reach is
 # measured in the same millimetres as the STL, independent of output pixels.
 plane=bpy.context.object
 plane.name='Contact shadow'
 m=bpy.data.materials.new('Clear ground')
 m.use_nodes=True
 nodes=m.node_tree.nodes
 link=m.node_tree.links.new
 ao=nodes.new('ShaderNodeAmbientOcclusion')
 ao.inputs['Distance'].default_value=min(span*.17,18)*S
 ao.samples=6
 # Map open ground to full transmission, dense contact to soft slate.
 mix=nodes.new('ShaderNodeMixRGB')
 mix.inputs[1].default_value=(.18,.22,.29,1)
 mix.inputs[2].default_value=(1,1,1,1)
 # Feather only ground rays at the film boundary, never the actual model.
 window=nodes.new('ShaderNodeTexCoord').outputs['Window']
 xy=nodes.new('ShaderNodeSeparateXYZ')
 link(window,xy.inputs[0])
 def math_node(op,a,b):
  n=nodes.new('ShaderNodeMath');n.operation=op
  for k,v in enumerate((a,b)):
   if isinstance(v,(int,float)):n.inputs[k].default_value=v
   else:link(v,n.inputs[k])
  return n.outputs[0]
 offsets=[math_node('ABSOLUTE',math_node('SUBTRACT',v,.5),0) for v in xy.outputs[:2]]
 edge=math_node('MAXIMUM',*offsets)
 fade=nodes.new('ShaderNodeMapRange')
 fade.interpolation_type='SMOOTHSTEP'
 fade.inputs[1].default_value=.415
 fade.inputs[2].default_value=.492
 link(edge,fade.inputs[0])
 link(math_node('MAXIMUM',ao.outputs['AO'],fade.outputs[0]),mix.inputs[0])
 trans=nodes.new('ShaderNodeBsdfTransparent')
 link(mix.outputs[0],trans.inputs[0])
 link(trans.outputs[0],nodes['Material Output'].inputs['Surface'])
 plane.data.materials.append(m)
def fit_product(camera,w,h,margin):
 # Measure the actual silhouette in camera space, including extended clips.
 # Keep the intended zoom unless a part would touch the image boundary.
 axes=camera.rotation_euler.to_matrix()
 view=axes.transposed()
 xs,ys=[],[]
 for obj in scene.objects:
  if obj.type!='MESH':continue
  local=view.to_4x4()@obj.matrix_world
  for v in obj.data.vertices:
   p=local@v.co
   xs.append(p.x);ys.append(p.y)
 if not xs:return
 dx,dy=max(xs)-min(xs),max(ys)-min(ys)
 size=max(w,h)*max(dx/w,dy/h)/(1-2*margin)
 camera.data.ortho_scale=max(size,camera.data.ortho_scale)
 origin=view@camera.location
 origin.x=(min(xs)+max(xs))*.5
 origin.y=(min(ys)+max(ys))*.5-.012*camera.data.ortho_scale
 camera.location=axes@origin
def shoot(name,focus,angle,el,span,w=960,h=960,hero=False):
 a=rad(angle);e=rad(el)
 cam=bpy.data.cameras.new('Product');cam.type='ORTHO';cam.ortho_scale=span*S
 c=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(c);scene.camera=c
 c.location=V(focus)+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*9
 c.rotation_euler=(V(focus)-c.location).to_track_quat('-Z','Y').to_euler()
 bg.inputs[0].default_value=(.36,.46,.5,1) if hero else (.67,.76,.82,1)
 bg.inputs[1].default_value=.15 if hero else .20
 light((-65,-85,122),225,52,(1,.85,.68),focus)
 light((85,-40,74),43,65,(.69,.9,1),focus)
 light((-5,87,92),235 if hero else 195,52,(.82,1,.94),focus)
 if look=='night':
  bg.inputs[0].default_value=(.055,.14,.34,1)
  bg.inputs[1].default_value=.35
  for o in scene.objects:
   if o.type=='LIGHT':o.data.energy*=.35
  light((-72,45,54),550,36,(.12,.56,1),focus)
  light((80,36,44),760,32,(1,.3,.064),focus)
  light((3,-76,30),135,60,(.77,.97,1),focus)
 if look=='sun':
  bg.inputs[0].default_value=(.68,.61,.54,1)
  bg.inputs[1].default_value=.45
  light((-110,-15,105),350,15,(1,.85,.6),focus)
 floating=porcelain or name.startswith(('card','row','step','wing-','lock-','eye-','graft-','form-')) or name in ('keepers','lineage','inlay','bank','fit')
 if floating and not name.startswith('eye-'):
  fit_product(c,w,h,.07 if name.startswith('card') else .055)
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002-(3*S if name.endswith('-valley') or name=='hero' else 0)))
 scene.render.film_transparent=floating
 scene.render.image_settings.color_mode='RGBA' if floating else 'RGB'
 if floating:
  contact_surface(span)
 else:
  bpy.context.object.data.materials.append(draft if look=='clay' else vellum if look=='sun' else black if hero else paper)
 scene.view_settings.exposure=-1.2 if hero else -.95
 if look:scene.view_settings.exposure={'night':-1.04,'sun':-1.16,'clay':-1.28}[look]
 scene.cycles.samples=(16 if hero else 12) if floating else (22 if hero else 12)
 scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.filepath=str(OUT/(name+'.png'))
 bpy.ops.render.render(write_still=True)
def creature(i,P=I,paint=green,step=4,explode=0,closed=False):
 attack,vitality,h,up={3:(2,5,23,[(7,1)]),12:(0,4,31,[(9,-1),(7,5),(4,11)]),6:(5,8,27,[(17,3)])}[i]
 if porcelain:attack,vitality=units[i-1][1:3]
 part('Base/Axle',black,P)
 if step>=1:part('Base/Dial',green,P@at(0,0,2.4+explode*7)@rot('Z',-36*vitality))
 if step>=2:part('Base/Dial',red,P@at(0,0,8.8+explode*14)@rot('Z',-36*attack))
 B=P@at(0,0,15.6+explode*22)
 if step>=3:
  part(bodyfile(i),paint,B)
  if i==12:
   part('Eye/Shutter',gold,B@at(0,-13.55-explode*10,28)@rot('X',90)@rot('Z',180*int(closed)))
   part('Eye/Pin',brass,B@at(0,-17.25-explode*21,28)@rot('X',-90))
 if step>=4:
  if i==3 and not porcelain:rotor(B)
  for j,(m,y) in enumerate(up):
   part(clipfile(m),gold if m!=7 else brass,B@at(0,y+1.55,h+explode*(14+j*5))@rot('X',90))
sys.path.insert(0,str(ROOT/'src'))
def bodyfile(i):return f'ElementBodies/{i:02d}-*'
from sculpt import side,affinity,needs,spool,body_force
palette=[rock,jade,coral,shell]
def clipfile(i):return ('Rail/' if i in side else 'Elements/')+f'{i:02d}-*'
def rotor(B,spread=0,spent=0):
 P=B@rot('Z',90)
 part('Rail/Shoe',coral,P@at(0,-13.4,13.2)@rot('X',-90))
 part(clipfile(1),shell,P@at(0,-13.7-spread*9,13.2)@rot('X',90)@rot('Z',-90*spent))
 part('Rail/Pin',rock,P@at(0,-17.2-spread*18,13.2)@rot('X',-90))
from roster import units
cards=['card'+str(i) for i in range(1,41)]
def shot(name):
 global look
 clear()
 look='clay' if porcelain else None
 prefix,_,suffix=name.partition('-')
 if prefix in ('sun','night','clay'):
  look=prefix
  name=suffix
 if name=='valley':
  for x,y,key,color in [(-40,0,'Mountain',rock),(0,0,'Seal',rock),(40,0,'Water',jade),(-20,-34.641016,'Plain',shell),(20,-34.641016,'Entry',jade),(-20,34.641016,'Plain',shell),(20,34.641016,'Water',jade)]:
   part('Map/'+key,color,at(x,y,-3))
  for i,x,y in [(13,-40,0),(16,0,0),(14,40,0)]:
   P=at(x,y,-.9)
   part('Base/Axle',black,P)
   part('Base/Dial',green,P@at(0,0,2.4)@rot('Z',-36*units[i-1][2]))
   part('Base/Dial',red,P@at(0,0,8.8)@rot('Z',-36*units[i-1][1]))
   part(bodyfile(i),shell,P@at(0,0,15.6))
  part('Map/Spark',coral,at(-20,-34.641016,-1.5))
  part('Map/Hatchling',coral,at(20,-34.641016,-1.5))
  angle,el,span={'night':(14,16,151),'sun':(-13,27,156),'clay':(19,39,167)}[look]
  shoot(look+'-valley',(0,0,16),angle,el,span,1240,880,True)
 elif name.startswith('row'):
  group=int(name[-1])
  for j,i in enumerate([[1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16],[4,8,9,15]][group-1]):
   P=at((j-1.5)*43,0,0)@rot('Z',(-14 if i in [2,6,7,10,13,16] else 15))
   part('Base/Axle',black,P)
   part('Base/Dial',green,P@at(0,0,2.4)@rot('Z',-36*units[i-1][2]))
   part('Base/Dial',red,P@at(0,0,8.8)@rot('Z',-36*units[i-1][1]))
   part(bodyfile(i),shell,P@at(0,0,15.6))
   if i==12:
    part('Eye/Shutter',gold,P@at(0,-13.55,43.6)@rot('X',90))
    part('Eye/Pin',brass,P@at(0,-17.25,43.6)@rot('X',-90))
  shoot((look+'-' if look else '')+name,(0,0,26),0,15,178,1240,474,True)
 elif name.startswith('form-'):
  part('studies/'+name.split('-')[1],shell)
  shoot(name,(0,-1,18),18,12,49,640,620,True)
 elif name=='keepers':
  for x,i,ang in [(-46,13,18),(0,9,-12),(46,14,-24)]:
   P=at(x,0,0)@rot('Z',ang)
   part('Base/Axle',black,P)
   part('Base/Dial',green,P@at(0,0,2.4)@rot('Z',-36*units[i-1][2]))
   part('Base/Dial',red,P@at(0,0,8.8)@rot('Z',-36*units[i-1][1]))
   part(bodyfile(i),shell,P@at(0,0,15.6))
  shoot(name,(0,-1,23),0,14,145,1200,552,True)
 elif name=='lineage':
  for pos,k in [(-41,4),(0,12),(41,8)]:part('studies/'+str(k),shell,at(pos,0,0)@rot('Z',-18))
  shoot(name,(0,-1,18),0,12,127,1140,444,True)
 elif name.startswith('graft-'):
  stage=int(name[-1])
  part('Base/Axle',black)
  part('Base/Dial',green,at(0,0,2.4)@rot('Z',-36*units[5][2]))
  part('Base/Dial',red,at(0,0,8.8)@rot('Z',-36*units[5][1]))
  part(bodyfile(6),jade,at(0,0,15.6))
  if stage>0:part('Graft/Sleeve',coral,at(0,4.55,42.6+(14 if stage==1 else 0))@rot('X',90))
  if stage>=2:part(clipfile(10),gold,at(0,2.7,59+(14 if stage==2 else 0))@rot('X',90))
  shoot(name,(0,0,[21,36,43,36][stage]),27,[33,18,15,17][stage],[66,94,116,100][stage],850,900,True)
 elif name.startswith('card'):
  i=int(name[4:])
  if i<=16:
   part('Base/Axle',black)
   part('Base/Dial',green,at(0,0,2.4)@rot('Z',-36*units[i-1][2]))
   part('Base/Dial',red,at(0,0,8.8)@rot('Z',-36*units[i-1][1]))
   obj=part(bodyfile(i),[jade,coral,green,shell][(i+i//4-1)%4],at(0,0,15.6))
   if i==12:
    part('Eye/Shutter',gold,at(0,-13.55,43.6)@rot('X',90))
    part('Eye/Pin',brass,at(0,-17.25,43.6)@rot('X',-90))
   height=max(v.co.z for v in obj.data.vertices)/S+15.6
   shoot(name,(0,0,height*.43),-28 if i in [1,2,6,13,16] else 27,19,max(64,height*1.36),440,400,True)
  else:
   j=i-16
   part(clipfile(j),[jade,coral,gold,blue][(j-1)//6])
   shoot(name,(0,0,1) if j in side else (0,4,1),-13,61,26 if j in side else 43,440,400)
 elif name.startswith('wing-'):
  B=at(0,0,15.6)
  creature(3,step=3)
  part(clipfile(7),shell,B@at(0,2.55,23)@rot('X',90))
  rotor(B@at(10 if name=='wing-slide' else 0,0,0),int(name=='wing-parts'),int(name=='wing-spent'))
  shoot(name,(14 if name=='wing-parts' else 10 if name=='wing-slide' else 5,0,30),30 if name=='wing-slide' else 59,19,67 if name=='wing-slide' else 62,820,750,True)
 elif name=='hero':
  for y in range(-3,4):
   for x in range(-3,4):
    part('Map/'+('Seal' if (x,y)==(0,0) else 'Plain'),rock if (x+y)%3 else black,at(40.0*(x+.5*(y%2)),34.641016*y,-3))
  creature(3,at(0,0,-.9),jade)
  creature(12,at(-60.0,34.641016,-.9),shell)
  creature(6,at(40.0,0,-.9),coral)
  shoot(name,(-4,12,34),21,19,148,1600,1200,True)
 elif name.startswith('case'):
  import json
  from mathutils.bvhtree import BVHTree
  if name=='case':
   part('Case/Figures',blue);part('Case/Field',green,at(0,0,64.8));part('Case/Cover',shell,at(0,0,103.3))
   shoot(name,(0,0,53),28,33,277,1200,1060)
  else:
   layer=name.split('-')[1]
   data=json.loads((ROOT/'src'/'packing.json').read_text())[layer]
   tray=part('Case/'+('Figures' if layer in ('Counters','Grove','Secured') else 'Field' if layer=='Forest' else layer),blue)
   def bvh(o,lift):
    m=o.matrix_world
    return BVHTree.FromPolygons([m@v.co+V((0,0,lift)) for v in o.data.vertices],[p.vertices for p in o.data.polygons],all_triangles=True)
   shellTree=bvh(tray,0)
   contents=[]
   for key,color,x,y,z,rx,rz in data:
    obj=part(key,globals()[color],at(x,y,z)@rot('Z',rz)@rot('X',rx))
    # The earlier field layout used only one nonzero rotation per placement.
    obj.matrix_world=at(x,y,z)@rot('Z',rz)@rot('X',rx)
    if shellTree.overlap(bvh(obj,.02)):raise ValueError(('Tray collision',key,x,y))
    # Inter-item test. Ignore deliberate face contact within a single stack.
    tree=bvh(obj,0)
    for key2,x2,y2,tr in contents:
     if abs(x-x2)<.001 and abs(y-y2)<.001:continue
     if key!='Case/Keeper' and (abs(x-x2)>50 or abs(y-y2)>50):continue
     if key=='Rail/Shoe' and key2.startswith('ElementBodies/') and abs(math.hypot(x-x2,y-y2)-13.4)<.01:continue
     if key=='Rail/Shoe' and key2.startswith(('Keyed/','RailPorts/')) and abs(math.hypot(x-x2,y-y2)-13.4)<.01:continue
     if key=='Carriers/Cube-6' and key2.startswith('Carriers/Level-') and abs(math.hypot(x-x2,y-y2)-14.9)<.01:continue
     if tree.overlap(tr):raise ValueError(('Item contact',key,x,y,key2,x2,y2))
    contents.append((key,x,y,tree))
   print(layer,len(data),'items cleared tray walls at 0.02 mm lift',flush=True)
   shoot(name,(0,0,31),-6,70,208,1250,1250)
 elif name.startswith('lock'):
  gap=1 if name=='lock-parts' else 0
  part('Gate/Spindle',rock)
  part('Gate/Health',shell,at(0,0,1.6+11*gap)@rot('Z',22.5))
  part('Gate/Bastion',jade,at(0,0,7.7+19*gap))
  part('Gate/Crown',shell,at(0,0,33 if name=='lock-low' else 40 if name=='lock-high' else 68)@rot('Z',0 if name=='lock-low' else 90)@rot('X',180))
  shoot(name,(0,0,19 if not gap else 34),7,13,52 if not gap else 85)
 elif name=='bank':
  for key,color,z in [('Spindle',rock,0),('Health',shell,1.6),('Bastion',jade,7.7),('Crown',shell,33)]:
   part('Gate/'+key,color,at(-23,0,z)@rot('X',180 if key=='Crown' else 0)@rot('Z',22.5 if key=='Health' else 0))
  for j in range(6):part('Map/Spark',coral,at(5+(j%3)*16,10-(j//3)*16,0))
  for j,(key,col) in enumerate([('Venom',jade),('Lock',rock),('Used',shell),('Lead',coral)]):
   part('Markers/'+key,col,at(-5+j*15,-23,0)@rot('Z',90))
  shoot(name,(2,-3,8),4,42,109,960,680,True)
 elif name=='fit':
  part('ElementTest/Port-3',blue);part('ElementTest/Clip-3',gold,at(0,1.55,29.6)@rot('X',90))
  shoot(name,(0,0,25),28,24,62)
 elif name.startswith('step'):
  k=int(name[-1]);creature(3,paint=jade,step=k,explode=[0,.92,.8,.58,0][k])
  shoot(name,(0,0,[8,10,16,25,27][k]),32,26 if k<3 else 19,[48,49,54,69,70][k])
 elif name.startswith('eye'):
  creature(12,paint=blue,step=3 if porcelain else 4,closed=name=='eye-closed',explode=int(name=='eye-parts'))
  if name=='eye-parts':shoot(name,(0,-12,66),-50,22,65)
  else:shoot(name,(0,-10,43),-9,6,39)
 elif name in ('joined','joining'):
  # A three-tile jig. Flat sides face each other across a row.
  part('Map/Plain',shell,at(-20,17.320508,0))
  part('Map/Mountain',rock,at(20,17.320508,0))
  part('Map/Water',jade,at(0,-17.320508,0 if name=='joined' else 12))
  shoot((look+'-' if look else '')+name,(0,0,2),-8,60 if name=='joined' else 43,106,1050,800,True)
 elif name=='inlay':
  for i,key in enumerate(['Water','Seal','Plain']):
   part('Map/'+key,[jade,rock,shell][i],at((i-1)*40.0,0,0))
  creature(3,at(0,0,2.1),step=3)
  part('Map/Hatchling',coral,at(40.0,0,1.5))
  shoot(name,(0,0,6),5,57,138,1100,590,True)
 elif name=='map':
  k=-1
  for j in range(9):
   for i in range(7-j%2):
    k+=1
    P=at(40.0*(i-3+.5*(j%2)),(4-j)*34.641016,0)
    # Confluence 342693
    q=min(k,58-k)
    key='Entry' if j in (1,7) else 'Seal' if q in (21,29) else 'Water' if q in (26,27,28) else 'Mountain' if q in (16,17,22) else 'Plain'
    part('Map/'+key,rock if key=='Mountain' else coral if j==7 else jade,P@rot('Z',180 if j==1 else 0))
    if q in (20,23):part('Map/Spark' if q==20 else 'Map/Spring',coral if q==20 else jade,P@(at(0,0,1.5) if q==20 else at(0,-3,2.1)))
    if j in (0,8) and i==3:
     part('Gate/Spindle',rock,P@at(0,0,2.1));part('Gate/Health',shell,P@at(0,0,3.7)@rot('Z',22.5))
     part('Gate/Bastion',green if j==0 else coral,P@at(0,0,9.8));part('Gate/Crown',shell,P@at(0,0,35.1)@rot('X',180))
  shoot(name,(0,0,0),0,72,355,1050,1150,True)
if __name__=='__main__':
 for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or [l+'-'+v for l in ['sun','night','clay'] for v in ['valley','joined','row1','row2','row3','row4']]+['joined','joining','inlay','case-Secured','row1','row2','row3','row4','row5','bank','keepers','lineage','case','lock-low','lock-high','lock-parts','case-Grove','case-Forest','wing-parts','wing-slide','wing-ready','wing-spent','hero','graft-3','fit','step1','step2','step3','step4','eye-open','eye-closed','eye-parts','map','graft-0','graft-1','graft-2']+cards+['form-'+str(i) for i in [1,2,4,8,3,5,6,9,10,12]]:shot(name)
