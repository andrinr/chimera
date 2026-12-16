"""Ownership belongs to the base. Gold always identifies a seal or pickup."""
from pathlib import Path
from collections import Counter
from PIL import Image
import csv,numpy as np
out=Path(__file__).resolve().parents[1]/'Guide/dist'
art=out/'art'/'glaze'
for pack,bases,entries in [('Mini',4,2),('Medium',2,2),('Element-list',8,6)]:
    expected=Counter({'Base/Dial':2*bases,'Base/Axle':bases,'Map/Entry':entries})
    if pack!='Medium':expected['Gate/Bastion']=1
    scores={c:Counter() for c in ('White','Teal','Copper','Gold')}
    for row in csv.DictReader((out/(pack+'.csv')).open()):
        code=row['Part'][4:-4]
        spool=row['Spool']
        assert row['Plate'].startswith(spool+'/')
        scores[spool][code]+=int(row['Quantity'])
    assert scores['Teal']==scores['Copper']==expected
    assert scores['Gold']==(Counter() if pack=='Medium' else Counter({'Map/Spark':6,'Map/Spring':2,'Map/Seal':3}))
    assert all(x not in scores['White'] for x in set(expected)|set(scores['Gold']))
    print(pack,{c:sum(scores[c].values()) for c in scores})
for i in range(1,17):
    for south in (False,True):
        path=(art/'south' if south else art)/f'card{i}.png'
        if not path.exists() and not south:path=out/'art'/f'card{i}.png'
        a=np.array(Image.open(path),dtype=int)
        red,green,blue,alpha=a.transpose(2,0,1)
        solid=alpha>248
        # Sample only the dial area for ownership, clear of the body.
        y=np.arange(a.shape[0])[:,None]
        dial=solid&(y>=282)
        warm=(red-green>25)&(green-blue>5)&dial
        cold=(green-red>25)&(green>=blue-10)&dial
        color,opposite=(warm,cold) if south else (cold,warm)
        assert color.sum()>900 and opposite.sum()<color.sum()*.05,(path,color.sum(),opposite.sum())
        from paint import scheme
        hues={'Fire':(red>green+38)&(red>blue+20),'Nature':(green>red+18)&(green>blue+16),
          'Stone':(blue>green+12)&(blue>red+7)&(red>=green-4),'Wind':(blue>red+45)&(blue>green+18)}
        first,second=scheme(i)
        for region in [hues[first]&(y<226),hues[second]&(y<226)]:
            assert (solid&region).sum()>80,(i,south,first,second,(solid&region).sum())
        assert (solid&(y<215)&(np.ptp(a[:,:,:3],axis=2)<28)).sum()>900
print('32 painted portraits with both anatomical accents, neutral body and team dials.')
