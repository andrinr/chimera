from pathlib import Path
from paint import web_paint
import json,base64
from bodies import site
from roster import heroes as units,mods,tales
from check import read,np
families=['Movement','Defense','Offense','Support']
from formats import resolve
from forces import labels,affinity,needs,side,stations,body_force
base=Path(__file__).resolve().parents[1]
meshes={}
def add(name,p):
    points=np.rint(read(p)['v']*500)
    assert np.abs(points).max()<32767
    meshes[name]=base64.b64encode(points.astype('<i2').tobytes()).decode()
for d in ('Base','Map','Eye','Gate'):
    for p in sorted((base/'STL'/d).glob('*.stl')):
        add(('Eye' if d=='Eye' else '')+p.stem,p)
for i in range(1,17):add('EB'+str(i),next((base/'STL/ElementBodies').glob(f'{i:02d}-*.stl')))
for i in range(1,25):add('ES'+str(i),next((base/('STL/Rail' if i in side else 'STL/Elements')).glob(f'{i:02d}-*.stl')))
for k in ['Shoe','Pin']:add('Rail'+k,base/f'STL/Rail/{k}.stl')
for k in ['Front','Rear']:add('G'+k,base/f'STL/Graft/Sleeve.stl')
data=json.dumps([units,mods,[site(i) for i in range(1,17)],meshes,families,labels,affinity,needs,side,stations,tales,body_force,resolve()])
(base/'Guide/dist/Workshop.html').write_text(Path(__file__).with_name('workshop.html.in').read_text().replace('__DATA__',data).replace('__PAINT__',json.dumps(web_paint())))
