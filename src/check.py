import numpy as np, pathlib, collections
def read(p):
    return np.fromfile(p,offset=84,dtype=[('n','3f'),('v','(3,3)f'),('a','u2')])
def check(p):
    data=read(p)
    v=data['v']
    points,ids=np.unique(v.reshape((-1,3)),axis=0,return_inverse=True)
    f=ids.reshape((-1,3))
    e=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
    ctr=collections.Counter(map(tuple,e))
    bad=[(a,b) for (a,b),c in ctr.items() if c!=1 or ctr[b,a]!=1]
    a,b,c=v.transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    print(p,np.round(points.min(0),2),np.round(points.max(0),2),len(bad),'bad edges',np.sum(area==0),'zero area',len(points)+len(f)-len(ctr)//2)
    for a,b in bad[:3]:print(points[a],points[b])
if __name__=='__main__':
    for p in pathlib.Path('parts').rglob('*.stl'):check(p)
