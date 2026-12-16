"""Check engraved floors on delivered manifolds in print orientation."""
from pathlib import Path
from verify import verify, read, np
root=Path(__file__).resolve().parents[1]/'STL'
for folder,axis,level,count in [('ElementBodies',1,-14.28,16),('Elements',2,3.70,20),('Rail',2,1.20,4)]:
    files=sorted((root/folder).glob('[0-9]*.stl'))
    assert len(files)==count
    for path in files:
        verify(path)
        tri=read(path)['v']
        floor=tri[np.isclose(tri[:,:,axis],level,atol=0.0001).all(axis=1)]
        assert len(floor)>=2,path
    print(folder, count, 'single closed meshes with engraved floors')
verify(root/'ElementTest'/'Ability-check.stl')
print('Test strip passed')
