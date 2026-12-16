"""Test delivered render alpha, including the soft footprint on creature cards."""
from pathlib import Path
from PIL import Image
import numpy as np
import json

root=Path(__file__).resolve().parents[1]
art=root/'Guide/dist/art'
editions=json.loads((root/'src/formats.json').read_text())
porcelain=set(range(1,17)) | {16+k for v in editions for k in v['upgrades']}
stages=['step1','step2','step3','step4','wing-ready','wing-spent','wing-parts','wing-slide','lock-low','lock-high','lock-parts','eye-open','eye-closed','eye-parts','graft-3','bank']
def check(folder,names):
    for name in names:
        path=folder/(name+'.png')
        with Image.open(path) as image:
            assert image.mode=='RGBA',path
            a=np.asarray(image.getchannel('A'))
        assert (a==0).mean()>.05 and (a==255).mean()>.01,path
        # The eye diagrams deliberately fill the frame with the shutter detail.
        if name.startswith('eye-'):
            continue
        assert not a[[0,-1]].any() and not a[:,[0,-1]].any(),f'Clipped edge on {path}'
        if name.startswith('card') and int(name[4:])<=16:
            # Ignore antialiasing at the silhouette. Look for translucent pixels
            # below the last opaque point in each column of the foot.
            height,width=a.shape
            assert (width,height)==(440,400)
            bottom=height-1-(a[::-1]==255).argmax(axis=0)
            below=np.arange(height)[:,None]>bottom+2
            assert np.count_nonzero(below & (a>4) & (a<180))>250,path
    print(folder.relative_to(root),len(names),'renders passed')
check(art/'glaze'/'south',[f'card{i}' for i in range(1,17)])
check(art/'glaze',['owners'])
check(art/'glaze',[f'card{i}' for i in sorted(porcelain)]+stages+['mini-valley','medium-valley','clay-joined','clay-joining'])
check(art,[f'card{i}' for i in range(1,41)]+[f'row{i}' for i in range(1,6)]+stages+
      [f'form-{i}' for i in (1,2,4,8,3,5,6,9,10,12)]+['keepers','lineage','inlay','fit','graft-0','graft-1','graft-2'])
print('Contact shadow verified for all 16 full collection and 16 porcelain creatures.')
