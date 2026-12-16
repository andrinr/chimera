"""Build a reusable, named PNG set from the same portraits served by the guide."""
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
from roster import units,mods
import sys,re
root=Path(__file__).resolve().parents[1]
art=root/'Guide/dist/art'
with ZipFile(sys.argv[1],'w',ZIP_STORED) as z:
    for group,entries,offset in [('Creatures',units,0),('Upgrades',mods,16)]:
        for i,entry in enumerate(entries,1):
            name=re.sub('[^A-Za-z0-9 -]','',entry[0]).strip()
            img=f'card{i+offset}.png'
            file=art/'glaze'/img
            if not file.exists():file=art/img
            z.write(file,f'{group}/{i:02d} {name}.png')
    for name in ('Mini','Medium'):
        z.write(art/'glaze'/(name.lower()+'-valley.png'),f'Boards/{name}.png')
    assert len(z.namelist())==len(units)+len(mods)+2
    print(len(z.namelist()),'named transparent images')
