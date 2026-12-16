from check import *
def verify(p):
    tri=read(p)['v'].astype(float)
    assert np.isfinite(tri).all() and abs(tri[:,:,2].min())<1e-5
    v,idx=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
    f=idx.reshape(-1,3)
    a,b,c=tri.transpose(1,0,2)
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>0)
    assert (np.cross(a,b)*c).sum()>0
    edges=collections.Counter(map(tuple,np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])))
    assert all(x==1 and edges[j,i]==1 for (i,j),x in edges.items())
    neigh=collections.defaultdict(set)
    for i,j in edges:neigh[i].add(j)
    todo=[0];seen=set()
    while todo:
        k=todo.pop()
        if k in seen:continue
        seen.add(k);todo.extend(neigh[k]-seen)
    assert len(seen)==len(v),(p,len(v)-len(seen))
    if 'Map' in p.parts:return 0
    if np.min(v[:,1])<-10 and p.parts[-2] in ('Firm','Standard','Soft'):
        return max(np.linalg.norm(np.stack([v[:,0],y+1.55-v[:,2]]).T,axis=1).max() for y in (-6.,11.))
    return np.linalg.norm(v[:,:2],axis=1).max()
