from formats import resolve,root
from forces import affinity,needs
from layouts import layout
import subprocess,tempfile
with tempfile.TemporaryDirectory() as td:
 exe=td+'/support'
 subprocess.run(['clang++','-std=c++17','-O3','Simulation/support.cpp','-o',exe],check=True)
 for v in resolve()[:2]:
    with open(root/f'Checks/{v["name"]}-support.csv','w') as f:
        subprocess.run([exe,str(v['key']),str(layout(v)['total']),'4096',*map(str,affinity+needs)],stdout=f,check=True)
