from pathlib import Path
import json,shutil,zipfile,re
from sculpt import *
import editions,scale_report
from gallery import gallery,plates,samples
from roster import heroes as units,mods,bond,tales
base=Path(__file__).resolve().parents[1]
g=base/'Guide'
dist=g/'dist'
def pack(name,files):
 with zipfile.ZipFile(dist/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as archive:
    for p in sorted(files):archive.write(p,p.relative_to(base/'STL'))
def read(file):return (g/file).read_text()
allstl=list((base/'STL').glob('*/*.stl'))
pack('Elements',[p for p in allstl if p.parent.name not in ('Case','SideTest')])
with zipfile.ZipFile(dist/'Side-fit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for trial in sorted((base/'STL/SideTest').glob('*.stl')):z.write(trial,trial.name)
 z.write(base/'Side-fit.txt','Read first.txt')
 from check import read as read_mesh
 import struct
 buf=bytearray()
 for part,x,y in [('Light',-17,-10),('Standard',0,-10),('Firm',17,-10),('Socket',0,16)]:
    item=read_mesh(base/f'STL/SideTest/{part}.stl')
    item['v'][:]+=[x,y,0]
    buf.extend(item.tobytes())
 assert len(buf)%50==0
 z.writestr('Trial-plate.stl',b'Chimera | front row from left: Light, Standard, Firm'.ljust(80,b' ')+struct.pack('<I',len(buf)//50)+buf)
pack('Counters',[p for p in allstl if p.parent.name in ('Gate','Markers') or p.stem=='Spark'])
with zipfile.ZipFile(dist/'Counters.zip','a',zipfile.ZIP_DEFLATED) as archive:
 archive.writestr('Assembly.txt',(base/'Counters.txt').read_text())
pack('Travel-case',[p for p in allstl if p.parent.name=='Case'])
pack('Samples',[p for p in allstl if p.parent.name in ('ElementTest','Gate') or p.stem in ['Check','Plain','Hatchling','07-Armor','Fit-block','Shoe','Pin','01-Wings','03-Tessel','Dial','Axle']])
shutil.copy(base/'Simulation/Matches.csv.gz',dist)
records=[[f'{i:02d}  {n}',f'Attack {a} · Vitality {v} · {s} top',e,tales[i-1][1]] for i,(n,a,v,s,e) in enumerate(units,1)]
records+=[[f'{i:02d}  {n}','Upgrade'+(' · Shared by Tessel' if i in bond else ''),e] for i,(n,e) in enumerate(mods,1)]
stats=json.loads((base/'Simulation/Summary.json').read_text())
numbers=[(str(stats[k])+u,t) for k,u,t in [('comeback','%','Comeback wins'),('switch','%','Late lead changes'),('median','','Median rounds'),('p90','','90th percentile rounds')]]
crests=''
for i,(bit,shape) in enumerate(shapes.items()):
 line=' '.join(f'{22+19*x:.1f},{22-19*y:.1f}' for x,y in shape)
 subtitle,copy=[('Split flame','Favors strong attacks.'),('Veined leaf','Can enter water.'),('Hexagonal facet','Can enter mountains.'),('Swept chevron','Often moves allies.')][i]
 crests+=f'<div><svg viewBox="0 0 44 44" aria-hidden="true"><polygon points="{line}"/></svg><h4>{labels[i]}</h4><b>{subtitle}</b>{copy}</div>'
tools=''
for j,host in zip(side,[3,6,14,9]):
 title,effect=mods[j-1]
 assert fits(host,j)
 tools+=f'<a href="Workshop.html?model={host}&amp;part={j}"><img loading="lazy" src="art/card{j+16}.png" alt="{title}"><small>{words(needs[j-1])} · Side {j:02d}</small><h4>{title} ↗</h4>{effect}</a>'
html=read('guide.html.in')
for key,name in dict(LOOKS='looks.in',LOOKCSS='looks.css',LOOKJS='looks.js',PRINTING='printing.in',RULEBOOK='rulebook.in',BANK='bank.in',CARDCSS='cards.css',WORLD='universe.in',VALLEY='valley.in',VALLEYJS='valley.js',BANDS='bands.js',TERRAINJS='terrain.js',LESSONS='lessons.js',CATALOG='catalog.in',LAB='lab.in',COMPARISON='comparison.in',WORLDJS='world.js',CARDJS='catalog.js',RATINGSJS='ratings.js').items():html=html.replace('__'+key+'__',read(name))
values={k.upper():f'{v:,}' for k,v in stats.items() if k!='gaps'}
shutil.copy(base/'Simulation/Landscapes.json',dist)
table=json.loads((base/'Simulation/Landscapes.json').read_text())['all']
values['STUDYROWS']=''.join(f'<tr><td><a href="?valley={key}#valley">{row["name"]} ↗</a></td>'+''.join(f'<td>{row[k]:.2f}%</td>' for k in ['flip','comeback','close','both'])+f'<td>{row["median"]}</td><td>{row["unfinished"]}</td></tr>' for key,row in zip([15336,202799,254974,300749,342693],table))
samples(base,dist)
scale_report.trials()
values.update(EDITIONS=editions.generate(),SCALES=scale_report.report())
values.update(BODYGALLERY=gallery(),QUEUES=plates(json.loads((base/'Checks/schedule.json').read_text())),CRESTS=crests,TOOLS=tools,RAILS=json.dumps([side,stations]),FORCES=json.dumps([labels,{4:[affinity,needs]}]),RECORDS=json.dumps(records),NUMBERS=''.join(f'<div><b>{n}</b>{k}</div>' for n,k in numbers),GAPS=''.join(f'<div>{lo}–{hi} health · {n:,} games · <b>{pct}%</b></div><div class="gapbar"><div style="width:{pct}%"></div></div>' for lo,hi,n,pct in stats['gaps']))
for k,v in values.items():html=html.replace('__'+k+'__',v)
assert not re.findall(r'__[A-Z]+__',html)
# Preserve the 59-tile rules and landscape designer as a separate reference.
html=html[:html.index('<main>')]+ '<main>'+html[html.index('<section id="world"'):]
html=html.replace('<body>', '<body data-book="plan">').replace('href="#formats">Sets', 'href="index.html">Mini / Medium')
html=html.replace(read('looks.js'), '''let raised=false;
document.getElementById('jointToggle').onclick=()=>{
 raised=!raised;
 document.getElementById('joinArt').src='art/glaze/clay-'+(raised?'joining':'joined')+'.png';
 document.getElementById('jointToggle').textContent=raised?'Seat the tile ↓':'Lift the tile ↑'
};''').replace('src="art/joined.png"','src="art/glaze/clay-joined.png"')
# Expire the older studio backgrounds for static and script-selected illustrations.
html=re.sub(r'\.png(?=["\'])', '.png?v=23', html)
(dist/'Collection.html').write_text(html)
from handbook import publish
publish(editions.books,crests)
