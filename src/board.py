from model import *
def tile():
    return W().polygon(6,80/3**.5).extrude(3).edges('>Z').chamfer(.72).rotate((0,0,0),(0,0,1),30)
def field():
    yield (tile(),'Map/Plain')
    goal=tile()
    for r in (9,16.5):goal=goal.cut(W(origin=(0,0,2.15)).circle(r).circle(r-1.15).extrude(2))
    for j in range(12):goal=goal.cut(block(0,11.9,2.15,1.5,4,2).rotate((0,0,0),(0,0,1),30*j))
    yield (goal,'Map/Seal')
    entry=tile()
    for i in [-1,1]:
        entry=entry.cut(poly([(i*-1,-1),(i*10,6),(i*10,2),(i*-1,-5)],2,2.15))
    yield (entry,'Map/Entry')
    nex=tower(0,0,0,15,5,8).edges('>Z').chamfer(1.5).union(facet([(0,0,4,9,8),(0,0,22,9,8),(0,0,33,1.25,8)]))
    for j in range(8):
        x=10*cos(j*pi/4);y=10*sin(j*pi/4)
        nex=nex.union(facet([(x,y,3,3.5,6),(x,y,12,3.4,6),(x,y,18,.8,6)]))
    yield (nex,'Map/Nexus')
    h=tower(0,0,0,9,3,8).union(facet([(0,0,2,6,8),(0,0,6,7,8),(0,0,11,3,8)]))
    yield (h,'Map/Hatchling')
