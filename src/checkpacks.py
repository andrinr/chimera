from pathlib import Path
from collections import Counter
from formats import resolve,inventory,root
import csv,zipfile,json,re,io
import numpy as np
from check import read
from html.parser import HTMLParser
from urllib.parse import urlsplit
out=root/'Guide/dist'
class Local(HTMLParser):
 def handle_starttag(self,t,attrs):
    for k,v in attrs:
        if k in ('href','src') and v and not v.startswith(('data:','http')):
            f=urlsplit(v).path
            if f:assert (out/f).exists(),f
for f in out.glob('*.html'):Local().feed(f.read_text())
for f in out.glob('*.zip'):
 with zipfile.ZipFile(f) as z:assert z.testzip() is None
print('Guide links and ZIP integrity passed')
inks=['Gold','Teal','Copper','White']
total=Counter()
for v in resolve():
 name=v['name']
 with zipfile.ZipFile(out/(name+'.zip')) as z:
    prefix=name+'/'
    manifest=list(csv.DictReader(io.StringIO(z.read(prefix+'Print-list.csv').decode())))
    page=z.read(prefix+'Start-here.html').decode()
    quick=z.read(prefix+'Quick-rules.html').decode()
    assert quick==(out/(name+'-rules.html')).read_text()
    assert f"{v['health']} Nexus health" in quick and f"{v['drafts']} drafts" in quick
    from reference import ACTIONS
    assert len(ACTIONS)==6
    for title,_,rule,_ in ACTIONS:
        for target in (page,quick,(out/'index.html').read_text(),(out/'keywords.js').read_text()):
            assert title in target and rule in target,(name,title)
    print(name,'offline rules and six shared actions verified')
    assert '<a ' not in page and all(prefix+img in z.namelist() for img in re.findall('src="(.*?)"',page))
    for r in manifest:total[r['Spool'],r['Part']]+=int(r['Quantity'])
    expected=Counter()
    for (c,k),n in inventory(v).items():
        p,=(root/'STL').glob(k+'.stl')
        expected[inks[c],p.relative_to(root).as_posix()]=n
    assert total==expected
    beds=json.loads((root/'Checks'/(name+'-beds.json')).read_text())
    for plate,footprints in beds.items():
        raw=z.read(prefix+plate)
        count=sum(len(read(root/r['Part']))*int(r['Quantity']) for r in manifest if r['Plate']==plate)
        assert len(raw)==84+count*50 and int.from_bytes(raw[80:84],'little')==count
        assert len(footprints)==sum(int(r['Quantity']) for r in manifest if r['Plate']==plate)
    print(name,len(beds),'plates verified against mesh triangle counts and color quantities.',sum(total.values()),'pieces cumulative')
