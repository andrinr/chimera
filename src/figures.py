"""Compact indexed CAD for the orthographic game portraits. Preserve face order for paint."""
from pathlib import Path
import base64,json
import numpy as np
from check import read
from bodies import site
from forces import side
from paint import web_paint

root=Path(__file__).resolve().parents[1]
def encode(a):
    return base64.b64encode(a.tobytes()).decode()

def model(path):
    xyz=np.rint(read(next((root/'STL').glob(path+'.stl')))['v'].reshape(-1,3)*500)
    assert abs(xyz).max()<32767
    points,faces=np.unique(xyz.astype('<i2'),axis=0,return_inverse=True)
    assert len(points)<65536
    return [encode(points),encode(faces.astype('<u2'))]

def export():
    items={name:model(path) for name,path in {
        'base':'Base/Axle','dial':'Base/Dial','egg':'Map/Hatchling','shoe':'Rail/Shoe',
        'pin':'Rail/Pin','sleeve':'Graft/Sleeve','lid':'Eye/Shutter','pivot':'Eye/Pin'}.items()}
    paint=web_paint()
    for i in range(1,17):
        items[f'b{i}']=model(f'ElementBodies/{i:02d}-*')
        assert len(base64.b64decode(paint[i-1][0]))*6==len(base64.b64decode(items[f'b{i}'][1]))
    for i in range(1,25):
        items[f'p{i}']=model(('Rail/' if i in side else 'Elements/')+f'{i:02d}-*')
    data=dict(items=items,paint=paint,sites=[None]+[site(i) for i in range(1,17)])
    (root/'Guide/dist/figures-data.js').write_text('const FIGURES='+json.dumps(data,separators=(',',':'))+';\n')
if __name__=='__main__': export()
