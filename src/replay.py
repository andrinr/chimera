from pathlib import Path
from figures import export as export_figures
import subprocess,tempfile,json
import numpy as np
from forces import body_force,affinity,needs,side,stations
from formats import resolve
from roster import mods,heroes as units,tales,bond

base=Path(__file__).resolve().parents[1]
games=[]
a=np.loadtxt(base/'Simulation/Matches.csv.gz',delimiter=',',skiprows=1,dtype=int)
with tempfile.TemporaryDirectory() as tmp:
 exe=tmp+'/rec'
 subprocess.run(['clang++','-std=c++17','-O3',str(base/'Simulation/record.cpp'),'-o',exe],check=True)
 for seed,kind,name in [(4972,4,'Confluence · The last crossing'),(2388,1,'Twin valleys · Two grafts'),(1772,2,'River ford · Eight behind'),(147,3,'High pass · Trading the lead'),(2096,0,'Open plain · Four pickups')]:
    row=a[seed*5+kind];key=int(row[27])
    assert row[0]==seed and row[28]==kind
    raw=subprocess.check_output([exe,*map(str,affinity+needs+[seed,key])])
    frames=[json.loads(l) for l in raw.splitlines()]
    last=frames[-1];print(last[:14],row)
    assert (last[0],int(np.sign(last[5]-last[6])),last[13])==(row[1],row[2],row[16])
    for x in frames:
        positions=[u[2] for u in x[14] if u[3]>0 and u[2]>=0];assert len(positions)==len(set(positions))
    print(name,seed,len(frames),'events, end',last[:14])
    games.append([name,seed,frames,key])
 for v in resolve():
    log=np.loadtxt(base/('Checks/'+v['name']+'.csv.gz'),delimiter=',',dtype=int,skiprows=1)
    seed=int(next(k[0] for k in log if k[1] and k[4]>=2 and k[11]>0 and k[2]<=10))
    raw=subprocess.check_output([exe,*map(str,affinity+needs+[seed,v['key']])])
    frames=[json.loads(l) for l in raw.splitlines()]
    games.append([v['name']+' · '+str(len(v['cells']))+' tiles',seed,frames,v['key']])
d=base/'Guide/dist'
(d/'kit.js').write_text('const KIT='+json.dumps(dict(editions=resolve(),shared=sorted(bond),bodyForce=body_force,tales=[""]+[t for n,t in tales],side=side,stations=stations,stats=[[1,1,0]]+[u[1:4] for u in units],effects=['']+[m[1] for m in mods]))+';')
from effects import keyword_script,print_script
(d/'keywords.js').write_text(keyword_script())
(d/'print-icons.js').write_text(print_script())
export_figures()
for f in ['motion.js','figures.js','keywords.css','layouts.js','boards.js','match.js','play.js','play.css','table.js','table.css','bands.js','terrain.js']:(d/f).write_text((d.parent/f).read_text())
(d/'replay-data.js').write_text('const REPLAY='+json.dumps([games,None,['Hatchling']+[u[0] for u in units],[None]+[m[0] for m in mods],None,affinity,needs],separators=(',',':'))+';')
(d/'replay.html').write_text((d.parent/'replay.in').read_text())
(d/'replay.js').write_text((d.parent/'replay.js').read_text())
(d/'abilities.js').write_text('const abilities='+json.dumps(['No sockets. Cannot score.']+[u[-1].split(' See ')[0] for u in units])+';')
