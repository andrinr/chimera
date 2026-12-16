"""Project the combined STL meshes and allocate full spools to independent queues."""
import csv,json,zipfile,collections,io
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
root=Path(__file__).resolve().parents[1]
out=root/'Guide/dist'
rows=list(csv.DictReader((root/'Checks/time.csv').open()))
beds=json.loads((root/'Checks/footprints.json').read_text())
assert len(beds)==len(rows) and set(beds)=={r['plate'] for r in rows}
from bed_view import render
sheet=io.StringIO()
w=csv.writer(sheet)
w.writerow(['Printer','Order','Filament','Plate','Parts','Layer_mm','Estimated_hours','Estimated_PLA_g','Hours_including_10_min_setup_per_job'])
plan=[]
archive=out/'Element-plates.zip'
with zipfile.ZipFile(archive) as z:
 for printer,colors in [('A1',['White']),('P1 or X1',['Teal','Copper','Gold'])]:
    total=0
    queue=[]
    for color in colors:
        for r in sorted((r for r in rows if r['plate'].startswith(color+'/')),key=lambda r:-int(r['seconds'])):
            name=r['plate']
            parts=collections.Counter(p[0] for p in beds[name])
            seconds=int(r['seconds'])
            total+=seconds+600
            mass=int(r['mm'])*.00298
            image='art/bed-'+name[:-4].replace('/','-')+'.png'
            render(z.read(name),out/image,color)
            queue.append(dict(name=name,image=image,counts=parts,hours=seconds/3600,grams=mass,layer=r['layer']))
            w.writerow([printer,len(queue),color,name,sum(parts.values()),r['layer'],round(seconds/3600,2),round(mass,1),round(total/3600,2)])
    print(printer,len(queue),total/3600)
    plan.append(dict(printer=printer,queue=queue,elapsed=total/3600))
assert sum(sum(p['counts'].values()) for q in plan for p in q['queue'])==209
(root/'Checks/schedule.json').write_text(json.dumps(plan,indent=1))
(out/'Print-plan.csv').write_text(sheet.getvalue())
with zipfile.ZipFile(archive,'a',zipfile.ZIP_DEFLATED) as z:
 if 'Print-plan.csv' not in z.namelist():
    z.write(out/'Print-plan.csv','Print-plan.csv')
    for q in plan:
        for p in q['queue']:z.write(out/p['image'],'Layouts/'+p['name'][:-4]+'.png')
