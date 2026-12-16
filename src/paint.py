"""Optional acrylic accents on named CAD features, in species.shape order.
Negative indices identify recessed cutter faces (-1 is the first cut).
"""
from forces import affinity,labels
from pathlib import Path
import json,base64
paints={'Fire':'#c42050','Nature':'#59ad39','Stone':'#635195','Wind':'#347bd5'}
# Each line is one broad motif and one optional accent.
patterns={
 1:(('Nature','Egg cluster',[8,10,12]),('Stone','Eye rims',[14,15])),
 2:(('Wind','Outer feathers',[3,6]),('Fire','Beak',[8])),
 3:(('Stone','Bridge arch',[4]),('Wind','Three hex rims',[5,6,7])),
 4:(('Nature','Eye rings',[10,11]),('Fire','Inside mouth',[-3])),
 5:(('Nature','Looped tendrils',[1,2]),('Wind','Face disc',[5])),
 6:(('Stone','Brow plate',[18]),('Fire','Furnace grille',[17])),
 7:(('Fire','Large pincer',[6]),('Nature','Small hook',[7])),
 8:(('Wind','Curled horns',[3,6]),('Stone','Muzzle',[8])),
 9:(('Fire','Inner flame wings',[3,4]),('Nature','Breast leaves',[7,8,10])),
 10:(('Wind','Lens rims',[3,4]),('Fire','Scooping hand',[6])),
 11:(('Stone','Fluted jaw',[2]),('Nature','Cheek fins',[3,5])),
 12:(('Wind','Eye halo',[2]),('Nature','Stem leaves',[8,9,10,11])),
 13:(('Nature','Canopy leaves',[3,4,5,8,9,10]),('Stone','Root cuffs',[7,12])),
 14:(('Wind','Upper wings',[1,2]),('Fire','Lower wings',[4,5])),
 15:(('Stone','Middle coil',[1]),('Wind','Hood fins',[5,6])),
 16:(('Fire','Cheek ruff',[7,8]),('Stone','Nose',[11]))}
def scheme(i):return tuple(k for k,_,_ in patterns[i])
def swatches(i):return [paints[k] for k in scheme(i)]
def faces(i):
 return (Path(__file__).parent/'pigments'/f'{i:02}.bin').read_bytes()
def web_paint():
 return [[base64.b64encode(faces(i)).decode(),*(int(a[1:],16) for a in swatches(i))] for i in range(1,17)]
for i in patterns:
 assert all(affinity[i-1]&(1<<labels.index(k)) for k in scheme(i))
