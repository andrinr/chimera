from pathlib import Path
import subprocess,tempfile,csv,json,sys
from itertools import combinations
from formats import resolve,root,mask
from forces import needs,affinity,side,fits
from roster import heroes,mods
from layouts import layout
import math
header='host,a,b,order,donorMask,seed,games,wins,draws,open,installed,paired,control,controlScore,lift,ss,better,worse'
def designs(v):
 for i in v['creatures']:
    yield (i,0,0,1,0)
    for j in v['upgrades']:
        if fits(i,j):yield(i,j,0,1,0)
    for a,b in combinations(v['upgrades'],2):
        rails=int(a in side)+int(b in side)
        if rails>1 or 2-rails>heroes[i-1][3]:continue
        if not fits(i,a):a,b=b,a
        if not fits(i,a):continue
        if fits(i,b):yield (i,a,b,2,0);continue
        missing=needs[b-1]&~affinity[i-1]
        if b in side or missing.bit_count()!=1:continue
        donors=mask(j for j in v['creatures'] if j!=i and affinity[j-1]&missing)
        if donors:yield (i,a,b,1,donors)
def rate(r):return (r['wins']+.5*r['draws'])/(r['games']-r['open'])
def load(file):
 return [{k:(float(v) if '.' in v else int(v)) for k,v in row.items()} for row in csv.DictReader(file.open())]
def tag(r):
 return (heroes[r['host']-1][0],*[mods[r[x]-1][0] for x in ['a','b'] if r[x]])
def category(r):return 'pair' if r['b'] else 'single' if r['a'] else 'body'
def scan(v,exe):
 slug=v['name'].lower();size=layout(v)['total']
 stages=[]
 for phase in ['screen','confirm']:
    file=root/f'Checks/{slug}-{phase}.csv'
    if phase=='screen':
        jobs=list(designs(v))
    else:
        jobs=[]
        for group,take in [('body',20),('single',8),('pair',14)]:
            items=sorted([r for r in stages[0] if category(r)==group],key=rate,reverse=True)
            selected=items[:take]
            if group=='pair':
                for i in v['creatures']:
                    selected+=next(([r] for r in items if r['host']==i),[])
                selected+=[r for r in items if r['donorMask']][:3]
            for r in selected:
                job=tuple(r[k] for k in ('host','a','b','order','donorMask'))
                if job not in jobs:jobs.append(job)
    text=''
    for j,job in enumerate(jobs):
        n=(256 if job[2] else 512 if job[1] else 2048) if phase=='screen' else 2048
        seed=(192739 if phase=='screen' else 631189)+j*127
        text+=' '.join(map(str,(*job,n,int(phase=='confirm'),seed)))+'\n'
    print(slug,phase,len(jobs),'designs',flush=True)
    with file.open('w') as f:
        print(header,file=f,flush=True)
        subprocess.run([exe,str(v['key']),str(size),*map(str,affinity+needs)],text=True,input=text,stdout=f,check=True)
    rows=load(file);assert len(rows)==len(jobs)
    stages.append(rows)
    for group in ['body','single','pair']:
        best=sorted([r for r in rows if category(r)==group],key=rate,reverse=True)
        print(group,len(best),[(tag(r),round(rate(r)*100,1),round(100*r['lift']/max(1,r['control']),1)) for r in best[:4]],flush=True)
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as td:
    exe=td+'/scan'
    subprocess.run(['clang++','-std=c++17','-O3','Simulation/openings.cpp','-o',exe],check=True)
    for v in resolve()[:2]:
        if len(sys.argv)==1 or v['name'].lower() in sys.argv:scan(v,exe)
