import numpy as np
def clean(p):
    a=np.fromfile(p,offset=84,dtype=[('n','3f'),('v','(3,3)f'),('a','u2')])
    v=a['v']
    v[np.abs(v)<1e-6]=0
    x,y,z=v.transpose(1,0,2)
    normals=np.cross(y-x,z-x)
    lengths=np.linalg.norm(normals,axis=1)
    keep=lengths>0
    a['n'][keep]=normals[keep]/lengths[keep,None]
    a=a[keep]
    with open(p,'wb') as out:
        out.write(b'CHIMERA v0.10'.ljust(80,b' ')+len(a).to_bytes(4,'little'))
        a.tofile(out)
