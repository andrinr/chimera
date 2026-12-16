"""Same host in uncolored material. Illustrative form studies only, excluded from the play kit."""
from anatomy import *
from style import BASE
from clean import clean
p=BASE/'Guide/studies'
p.mkdir(exist_ok=True)
master=cq.importers.importStep(str(next((BASE/'src/blanks/ElementBodies').glob('09-*'))))
for mask in (1,2,4,8,3,5,6,9,10,12):
 s=mount(master,9,38,mask)
 assert s.val().isValid() and len(s.solids().vals())==1
 path=p/f'{mask}.stl'
 cq.exporters.export(s,str(path),tolerance=.025,angularTolerance=.13);clean(path)
 print(mask,flush=True)
