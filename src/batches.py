"""One spool per plate. Pack unrotated STL footprints on a 200 mm square inside 220."""
from pathlib import Path
from check import read,np
from sculpt import *

import csv,struct,zipfile,io,collections
base=Path(__file__).resolve().parents[1]
import os
scale=float(os.environ.get('STUDY_PERCENT',100))/100
study=os.environ.get('STUDY_DIR')
assert .7<=scale<=1 and (scale==1 or study)
out=Path(study) if study else base/'Guide/dist'
checks=out if study else base/'Checks'
out.mkdir(exist_ok=True,parents=True)
import sys

layouts={}
archiveName='Element-plates'
colors=['Gold','Teal','Copper','White']
keycolor=[0,2,3]
by=collections.defaultdict(list)
def put(color,n,path,label='Core',job=''):
    if path.startswith('ElementBodies/'):label='Detail'
    if path in ('Base/Axle','Base/Dial'):label='Field'
    if label=='Core':label='Detail'
    p,=list((base/'STL').glob(path+'.stl'))
    by[label,color].extend([(p,job)]*n)
for team in (1,2):
    put(team,8,'Base/Axle');put(team,16,'Base/Dial')
    put(team,1,'Gate/Bastion');put(team,6,'Map/Entry','Field')
put(3,1,'Base/Fit-block')
for i in range(1,17):put(3,1,f'ElementBodies/{i:02d}-*')
for j in range(1,25):put(3,1,('Rail/' if j in side else 'Elements/')+f'{j:02d}-*')
put(3,4,'Rail/Shoe');put(3,4,'Rail/Pin')
put(3,1,'Eye/Shutter');put(3,1,'Eye/Pin')
for k in ['Crown','Spindle','Health']:put(3,2,'Gate/'+k)
put(3,4,'Map/Hatchling')
for k,n in [('Venom',16),('Lock',4),('Used',4),('Lead',1)]:put(3,n,'Markers/'+k,'Field')
put(3,2,'Graft/Sleeve')
for k,n in [('Water',6),('Mountain',6),('Plain',32)]:put(3,n,'Map/'+k,'Field')
for k,n in [('Seal',3),('Spark',6),('Spring',2)]:put(0,n,'Map/'+k,'Field')
for t in ['Figures','Field','Cover','Keeper']:put(3,1,'Case/'+t,'Case')
kit=os.environ.get('PACK')
if kit:
    assert study and scale==1
    from formats import resolve,inventory
    mini,medium=map(inventory,resolve()[:2])
    assert mini<=medium
    by.clear()
    for (color,path),n in (mini if kit=='Mini' else medium-mini).items():
        p,=list((base/'STL').glob(path+'.stl'))
        by['Detail',color].extend([(p,'')]*n)
sizes={}
for table in ['slices']:
    for row in csv.DictReader((base/f'Checks/{table}.csv').open()):
        sizes[row['part']]=float(row['filament_mm'])/1000
manifest=io.StringIO();w=csv.writer(manifest)
w.writerow(['Spool','Group','Plate','Quantity','Part','Use','Estimated_m'])
summary=collections.defaultdict(float)
with zipfile.ZipFile(out/(archiveName+'.zip'),'w',zipfile.ZIP_DEFLATED,compresslevel=5) as archive:
 for (label,c),group in sorted(by.items()):
    beds=[]
    def shape(a):
        p,job=a
        data=read(p);data['v']*=scale;v=data['v'].reshape(-1,3)
        x,y,z=np.ptp(v,axis=0)
        assert v[:,2].min()>-.0001 and max(x,y)<=200
        return float(x),float(y),p,job,data
    for dx,dy,p,job,data in sorted(map(shape,group),key=lambda t:(-t[1],-t[0])):
        found=False
        for bed in beds:
            for row in bed:
                if dy<=row[1] and row[2]+dx<=200:
                    found=True;break
            if found:break
            start=bed[-1][0]+bed[-1][1]+5
            if start+dy<=200:
                row=[start,dy,0,[]];bed.append(row);found=True;break
        if not found:
            row=[0,dy,0,[]];beds.append([row])
        row[3].append((row[2],dx,p,job,data));row[2]+=dx+5
    for k,bed in enumerate(beds,1):
        geo=[];rect=[];counts=collections.Counter();diagram=[]
        for low,h,width,parts in bed:
            for left,dx,p,job,t in parts:
                v=t['v'].reshape(-1,3)
                x=left-(width-5)/2;y=low-(bed[-1][0]+bed[-1][1])/2
                t['v'][:,:,:2]+=np.array([x,y])-v[:,:2].min(0)
                v=t["v"].reshape(-1,3)
                lo,hi=v[:,:2].min(0),v[:,:2].max(0)
                assert np.max(np.abs(v[:,:2]))<=100.001
                for l,r in rect:assert np.any((hi+4.99<l)|(r+4.99<lo))
                diagram.append([p.stem,*[round(float(m),2) for m in [*lo,*hi]]])
                rect.append((lo,hi));geo.append(t);counts[p.relative_to(base).as_posix(),job]+=1
        tag=f'{colors[c]}/'+(kit+'-' if kit else '')+f'{label}-{k:02d}.stl'
        for (file,job),n in counts.items():
            meters=n*sizes[file];w.writerow([colors[c],label,tag,n,file,job,round(meters,3)])
            summary[(colors[c],label)]+=meters
        import json
        layouts[tag]=diagram
        t=np.concatenate(geo)
        archive.writestr(tag,b'CHIMERA 0.20 - single spool layout, millimeters'.ljust(80)+struct.pack('<I',len(t))+t.tobytes())
 archive.writestr('Print-list.csv',manifest.getvalue())
 archive.writestr('Read-me.txt',(kit+' edition, 100% in millimeters, 0.16 mm layers. '+('Add all contents to Mini. Keep all earlier parts.' if kit!='Mini' else 'Complete standalone game.')+' One spool per plate. Inspect supports, exclusions and readability. See the guide for counters and setup. Travel case separate.') if kit else '''All plates already have their print orientation. Place the Keeper flat with all fingers pointing up. One color per plate, with counts already included. Print each desired file once at 100% in mm. Use a 220 mm bed and preserve the exported orientation. No filament swaps during a print. Slicer supports and adhesion depend on your machine. Inspect each plate. Use original individual files from the project for smaller jobs.
'''+('Detail includes figures and mechanisms. Field includes bases and dials. Detail includes two identical reversible graft sleeves, one per player. Field and Case are separate. Stow six Spark coins and status markers under the four Hatchlings. Springs use 19 and 24. Seat the Keeper over the empty sockets in place of the lower foam. Turn both crowns to low for travel. For Open plain use eight spare terrain pieces face down as plain ground. Digital prototype.'))
 print(len(archive.namelist())-2,'plates')
(checks/'footprints.json').write_text(json.dumps(layouts))
(out/'Element-list.csv').write_text(manifest.getvalue())
for k,m in sorted(summary.items()):print(*k,round(m,2))
