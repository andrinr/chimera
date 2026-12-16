"""Each sampled board is one block, containing both seats and both agents."""
import json,gzip,sys
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parents[1]
def score(r,s):
    x=r['result']
    return None if x is None else (1+x*(1-2*s))/2
def report(slug):
 data=json.load(gzip.open(base/f'Checks/{slug}-league.json.gz'))
 N=len(data)
 assert len(set(row['board'] for row in data))==N
 games=unresolved=0
 groups={}
 for i,row in enumerate(data):
    a,b=row['legs']
    rows={}
    for leg in row['legs']:
        basegame=leg['base']
        tests=[basegame]+[t[k] for t in leg['tests'] for k in ['late','runner','noise','cpu']]
        games+=len(tests);unresolved+=sum(t['result'] is None for t in tests)
        def add(key,val):
            if val is not None:rows.setdefault(key,[]).append(val)
        add('north',score(basegame,0));add('lateFlip',int(basegame['flip']>0))
        add('draw',int(basegame['result']==0));add('length',basegame['r'])
        for side,t in enumerate(leg['tests']):
            who=leg['seats'][side]
            x=score(basegame,side)
            add(who,x)
            add('cpu'+who,score(t['cpu'],side));add('cpu',score(t['cpu'],side))
            add('winCPU',int(score(t['cpu'],side)==1) if t['cpu']['result'] is not None else None)
            for kind in ['noise','late','runner']:
                q=t[kind];y=score(q,side)
                if kind!='noise':
                    add(kind+'Eligible',int(bool(q['changed'])))
                    if not q['changed']:continue
                    assert q['changed']==1 and q['pivot']['r']>= (3 if slug=='mini' else 5)
                if None in (x,y):continue
                add(kind+'Base',x);add(kind+'Score',y);add(kind+'Loss',x-y)
                add(kind+'Change',int(x!=y));add(kind+'Better',int(y>x));add(kind+'Worse',int(y<x))
                add(kind+'Reverse',int(abs(x-y)==1));add(kind+'Count',q['changed'])
                add(kind+who+'Loss',x-y)
    if a['base']['result'] and b['base']['result']:
        rows['bothSeats']=[float(a['base']['result']!=b['base']['result'])]
    for k in groups.keys()|rows.keys():
        z=rows.get(k,[])
        groups.setdefault(k,[(0,0)]*i).append((sum(z),len(z)))
 result={'N':N,'runs':games,'open':unresolved}
 # Cluster-robust standard errors of the paired mean (board as cluster).
 for k,vals in groups.items():
    assert len(vals)==N
    sums,counts=np.array(vals).T
    mean=sums.sum()/counts.sum();se=np.std(sums-counts*mean,ddof=1)*N**.5/counts.sum()
    scale=1 if k=='length' or k.endswith('Count') else 100
    result[k]=dict(n=int(counts.sum()),sum=float(sums.sum()),mean=round(float(scale*mean),2),interval=[round(float(scale*(mean+d*1.96*se)),2) for d in (-1,1)])
 return result
if __name__=='__main__':
 stats={slug:report(slug) for slug in (sys.argv[1:] or ['mini','medium'])}
 if len(stats)==2:(base/'Checks/league.json').write_text(json.dumps(stats,sort_keys=True,indent=2))
 for slug,r in stats.items():
    print(slug,r['runs'],r['open'],{k:r[k]['mean'] for k in ('River','Ridge','north','bothSeats','lateFlip','cpu','winCPU','cpuRiver','cpuRidge','noiseScore','lateBase','lateScore','lateChange','lateReverse','lateBetter','lateWorse','runnerLoss','runnerChange','runnerReverse')})
