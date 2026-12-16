import subprocess,tempfile,sys,json
from pathlib import Path
import numpy as np
from forces import affinity,needs
from roster import tales
from formats import resolve,root
def metrics(a,v):
 seed,w,r,done,flip,lead,p,q,m,n,fits,tools,gap,h,k,occupied=a.T
 def pct(b):return round(float(100*np.mean(b)),2) if b.size else None
 def rate(mask):
    s=np.where((m&mask)>0,w,-w)
    return pct(s[((m|n)&mask>0)&(w!=0)]>0)
 return dict(games=len(a),north=pct(w[w!=0]>0),median=float(np.median(r)),p90=float(np.percentile(r,90)),late=pct(flip>0),comeback=pct(w*lead<0),unresolved=pct(done==0),empty=pct((done==0)&(occupied==0)),draws=pct((done>0)&(w==0)),sides=pct(tools>0),draftWin={tales[i-1][0]:rate(1<<i) for i in v['creatures']})
if __name__=='__main__':
 count=int(sys.argv[1]);start=int(sys.argv[2])
 with tempfile.TemporaryDirectory() as td:
    exe=td+'/games'
    subprocess.run(['clang++','-std=c++17','-O3','Simulation/editions.cpp','-o',exe],check=True)
    for v in resolve():
        rows=subprocess.check_output([exe,str(count),str(start),str(v['key']),*map(str,affinity+needs)])
        a=np.loadtxt(rows.splitlines(),dtype=int,delimiter=',')
        m=metrics(a,v)
        print(v['name'],m,flush=True)
        if 'save' in sys.argv:
            (root/('Checks/'+v['name']+'.json')).write_text(json.dumps(m,indent=2))
            import gzip
            with gzip.open(root/('Checks/'+v['name']+'.csv.gz'),'wb') as stream:stream.write(b'seed,winner,rounds,finish,late_changes,first_lead,first_n,first_s,drafted_n,drafted_s,fits,tools,final_gap,hp_n,hp_s,occupied\n'+rows)
