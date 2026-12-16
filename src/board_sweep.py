"""One game per numbered board, cycling all 16 ordered bot pairs."""
from benchmark import *
from layouts import layout
import gzip
report={}
with tempfile.TemporaryDirectory() as td:
 exe=td+'/games'
 subprocess.run(['clang++','-std=c++17','-O3','-DBOARD_SWEEP','Simulation/editions.cpp','-o',exe],check=True)
 for v in resolve()[:2]:
    spec=layout(v);name=v['name']
    rows=subprocess.check_output([exe,str(spec['total']),'300000',str(v['key']),*map(str,affinity+needs)])
    a=np.loadtxt(rows.splitlines(),dtype=int,delimiter=',')
    with gzip.open(root/f'Checks/{name}-boards.csv.gz','wb') as stream:
        stream.write(b'seed,winner,rounds,finish,late_changes,first_lead,first_n,first_s,drafted_n,drafted_s,fits,tools,final_gap,hp_n,hp_s,occupied\n'+rows)
    group=np.repeat([q[3] for q in spec['bands']],spec['span'])
    group[0],group[spec['swap']]=group[spec['swap']],group[0]
    report[name]=[]
    for gap in sorted(set(group)):
        results=metrics(a[group==gap],v)
        result=dict(gap=int(gap),**{k:results[k] for k in ['games','north','median','late','draws','unresolved']})
        print(name,result,flush=True);report[name].append(result)
    assert sum(b['games'] for b in report[name])==spec['total']
(root/'Checks/boards.json').write_text(json.dumps(report,indent=2))
