from pathlib import Path
import gzip,subprocess,tempfile,csv,io,json
import numpy as np
from forces import affinity,needs
from landscapes import trials
sets=list(trials())+list(trials(1711))+list(trials(52007))
root=Path('Simulation')
with tempfile.TemporaryDirectory() as tmp:
 exe=tmp+'/study'
 subprocess.run(['clang++','-std=c++17','-O3','Simulation/design.cpp','-o',exe],check=True)
 data=subprocess.check_output([exe,*map(str,affinity+needs+[len(sets)])],input=' '.join(str(x) for group in sets for x in group).encode())
(root/'Matches.csv.gz').write_bytes(gzip.compress(data,mtime=0))
games=np.genfromtxt(io.BytesIO(data),delimiter=',',names=True,dtype=int)
assert len(games)==5*len(sets) and np.all(games['winner'][games['unresolved']==1]==0)
live=games[games['live']==1];eligible=live[abs(live['gap5'])>=3];end=games[games['finish']>0]
def pct(a):return round(a.mean()*100,2)
stats=dict(charge=pct((games["claimed"]&3)>0),heal=pct((games["claimed"]&12)>0),water=pct(games["water"]>0),peaks=pct(games["peaks"]>0),side=pct(games["installs"]>0),trigger=pct(games["triggers"]>0),total=len(games),live=len(live),eligible=len(eligible),wins=int(sum(eligible['gap5']*eligible['winner']<0)),comeback=pct(eligible['gap5']*eligible['winner']<0),switch=pct(live['late_changes']>0),median=int(np.median(end['r'])),p90=int(np.percentile(end['r'],90)),draws=int(sum(end['winner']==0)),unfinished=len(games)-len(end),north=int(sum(end['winner']==1)),south=int(sum(end['winner']==-1)),grafts=int(sum(games['grafts']>0)),both=int(sum(games['grafts']==2)),graftCount=int(sum(games['grafts'])),reserves=int(sum(games['rescues']>0)),strike=int(sum(end['finish']==1)),seal=int(sum(end['finish']==2)))
stats['gaps']=[]
for lo,hi in [(0,2),(3,5),(6,15)]:
 q=live[(abs(live['gap5'])>=lo)&(abs(live['gap5'])<=hi)]
 stats['gaps'].append([lo,hi,len(q),pct(q['late_changes']>0)])
(root/'Summary.json').write_text(json.dumps(stats,indent=2))
print(stats)
# Preserve the first batch for exploration. Confirm the central crossing against
# the flanks on fresh layouts and random streams. Resample paired objectives.
labels=['Open plain','Twin valleys','River ford','High pass','Confluence']
def summary(t):
 data=[]
 for i,label in enumerate(labels):
  a=t[i::5];assert np.all(a['family']==i)
  l=a[a['live']==1];e=l[abs(l['gap5'])>=3];f=a[a['finish']>0]
  data.append(dict(name=label,n=len(a),live=len(l),eligible=len(e),flip=pct(l['late_changes']>0),
    comeback=pct(e['gap5']*e['winner']<0),close=pct(f['final_gap']<=2),both=pct((a['water']>0)&(a['peaks']>0)),
    median=int(np.median(f['r'])),p90=int(np.percentile(f['r'],90)),unfinished=int(a['unresolved'].sum()),north=pct(a['winner']>0),south=pct(a['winner']<0),spark=pct(a['claimed']&3>0),spring=pct(a['claimed']&12>0)))
 return data
cut=len(games)//3
confirm=games[cut:]
rng=np.random.default_rng(317)
idx=rng.integers(1216,size=(2500,1216))
def paired(field,valid):
 def ratios(i):
  n=lambda a:a[i::5].reshape(2,1216,16).sum(axis=(0,2))[idx].sum(axis=1)
  return n(field&valid)/n(valid)
 return np.percentile(100*(ratios(4)-ratios(1)),[2.5,97.5]).round(2).tolist()
live=confirm['live']==1
table=dict(pilot=summary(games[:cut]),confirm=summary(confirm),all=summary(games),
 interval=dict(flip=paired(confirm['late_changes']>0,live),comeback=paired(confirm['winner']*confirm['gap5']<0,live&(abs(confirm['gap5'])>=3)),both=paired((confirm['water']>0)&(confirm['peaks']>0),confirm['r']>0)))
(root/'Landscapes.json').write_text(json.dumps(table,indent=2))
