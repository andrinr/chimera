"""Compare the same 209-part build with four independently packed queues."""
from pathlib import Path
import csv,zipfile,struct,io
import numpy as np
from check import read
base=Path(__file__).resolve().parents[1]
out=base/'Guide/dist'
def report():
    buf=io.StringIO()
    w=csv.writer(buf)
    w.writerow(['Scale_percent','Pitch_mm','Parts','Plates','Mid_run_changes','Spool_changes','A1_hours_with_setup','P1_X1_hours_with_setup','Machine_hours_excl_setup','Elapsed_hours','PLA_g','No_case_elapsed_hours'])
    html=''
    for scale in (100,90,80,75):
        path=base/'Checks'/('time.csv' if scale==100 else f'scale-{scale}.csv')
        rows=list(csv.DictReader(path.open()))
        def hours(c,case=True):
            return sum(float(r['seconds'])+600 for r in rows if r['plate'].split('/')[0] in c and (case or '/Case-' not in r['plate']))/3600
        colors=[['White'],['Teal','Copper','Gold']] if any(r['plate'].startswith('White/') for r in rows) else [['Ivory','Teal'],['Copper','Slate']]
        a,b=[hours(c) for c in colors]
        mass=sum(float(r['mm']) for r in rows)*.00298
        n=len(rows)
        machine=(a+b)-n/6
        without=max(hours(c,False) for c in colors)
        w.writerow([scale,round(scale*.4,1),209,n,n-2,2,*[round(v,2) for v in (a,b,machine,max(a,b),mass,without)]])
        html+=f'<tr><td>{scale}%</td><td>{scale*.4:.0f} mm</td><td>{n}</td><td>{n-2}</td><td>{max(a,b):.1f} h</td><td>{without:.1f} h</td><td>{mass:.0f} g</td></tr>'
    (out/'Sizes.csv').write_text(buf.getvalue())
    return html
def trials():
    # The tile triangle prints with open space between parts, no prejoined seam.
    with zipfile.ZipFile(out/'Tile-tests.zip','w',zipfile.ZIP_DEFLATED) as f:
        for scale in [1,.8]:
            for kind,items in [('Joints',[('Map/Plain',-25,26),('Map/Mountain',25,26),('Map/Water',0,-26),('Base/Axle',48,-26)]),('Mechanisms',[('ElementBodies/03-Tessel',-56,0),('Base/Dial',-14,0),('Base/Dial',25,0),('Rail/Shoe',55,0),('Rail/Pin',71,0),('Rail/01-Wings',-50,40),('Elements/07-Armor',0,40),('ElementTest/Locator',30,40)])]:
                bounds=[];parts=[]
                for key,x,y in items:
                    d=read(base/('STL/'+key+'.stl'));v=d['v'].reshape(-1,3)
                    v[:,:2]+=[x,y]-(v.min(0)[:2]+v.max(0)[:2])*.5
                    v*=scale
                    # The packed STL view has a 50-byte stride. reshape can copy.
                    d["v"][:]=v.reshape(-1,3,3)
                    assert np.array_equal(d["v"].reshape(-1,3), v)
                    lo,hi=v.min(0)[:2],v.max(0)[:2]
                    assert np.abs(v[:,:2]).max()<=100
                    for l,h in bounds:assert np.any((hi+3<l)|(h+3<lo))
                    bounds.append((lo,hi));parts.append(d)
                whole=np.concatenate(parts)
                f.writestr(f'{int(scale*100)}pct/{kind}.stl',b'Chimera fit trial, already scaled. Import at 100 percent.'.ljust(80)+struct.pack('<I',len(whole))+whole.tobytes())
        f.writestr('Read me.txt','''Use one scale folder at a time. Both folders already have their intended size. Import at 100% in millimeters. These extra trial plates can each use one color. Check the slice including first layer, supports under the bodies, empty channels and readable numbers.
1. Print Joints at 0.16 mm. Put the two straight edges together on the plain and mountain. Lower the water hex into both zigzag edges. Try 20 assemblies. Lift straight up to separate. If any corner jams or turns white, stop. Verify the axle seats and rotates between the four indexed positions by lifting it. Push the base sideways gently and check whether the tile separates.
2. Print Mechanisms at 0.16 mm. Use the axle from step 1 with the two dials, Tessel, Armor and a Wings assembly. Check dial legibility, free rotation, clip grip, pin retention and tool motion. Remove Armor before trying the Locator. Repeat with the other folder to compare. Keep different scales separate.
3. These are prototypes. The 80 percent models scale all the fit allowances too. A successful trial does not check every mechanism. The full production plate set is 100 percent. No machine commands are included.''')
if __name__=='__main__':report();trials()
