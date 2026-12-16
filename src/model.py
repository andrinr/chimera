import cadquery as cq
from math import sin,cos,pi
from pathlib import Path
import sys
from clean import clean
root=Path('parts')
W=cq.Workplane
def slot(h,x=0):
    # Short lead, straight throat and a ramp into the detent.
    a=[(4.65,h+1),(4.65,h),(4.15,h-.5),(4.15,h-8.6),(4.85,h-9.30),(4.85,h-12.8)]
    return W('XZ').polyline(a+[(-b,c) for b,c in a[::-1]]).close().extrude(1.8,both=True).translate((x,0,0))
def stem(d):
    # planar flexures. Adjust bump width only, leaving the shaft and seat unchanged.
    tip=4.15+d
    a=[(5.9,2.6),(6.6,1.8),(6.6,.55),(6.05,0),(3.88,0),(3.88,-8.65),(tip,-9.65),(tip,-10.3),(3.55,-11.9),(2.43,-11.9),(2.43,-.65)]
    w=W().polyline(a).threePointArc((0,1.78),(-2.43,-.65)).polyline([(-x,y) for x,y in a[-2::-1]],includeCurrent=True).close().extrude(3.1)
    return w

def block(x,y,z,w,d,h,r=0):
    a=W().box(w,d,h,centered=(True,True,False))
    if r:a=a.edges('|Z').chamfer(r)
    return a.translate((x,y,z))
def poly(p,t,z=0):
    return W().polyline(p).close().extrude(t).translate((0,0,z))
def front(p,y,t):
    return W('XZ').polyline(p).close().extrude(t).translate((0,y,0))
def disk(r,z,h):
    return W().circle(r).extrude(h).translate((0,0,z))
def axle():
    floor=disk(16,0,2.4).edges('<Z').chamfer(.45)
    pointer=poly([(-2.8,-15),(0,-18),(2.8,-15)],2.4)
    post=disk(5.35,2.2,13.4)
    key=block(0,0,15.4,6.4,6.4,4.2,.45).edges('>Z').chamfer(.45)
    return floor.union(pointer).union(post).union(key)
def wheel():
    # Ten indexed flats. Recessed seven-segment numerals always read from the front.
    s=W().polygon(10,32).extrude(6.4).edges('|Z').chamfer(.45).edges('>Z or <Z').chamfer(.35)
    s=s.cut(disk(5.65,-1,9))
    sets=['abcdef','bc','abged','abgcd','fgbc','afgcd','afgecd','abc','abcdefg','abcdfg']
    for i,segs in enumerate(sets):
        cut=None
        for l,(x,z) in zip('abcdefg',[(0,2),(1.32,1),(1.32,-1),(0,-2),(-1.32,-1),(-1.32,1),(0,0)]):
            if l not in segs:continue
            if i==1:x=0
            w,h=(3.4,.75) if l in 'adg' else (.76,2.35)
            p=block(x,-15.35,z+3.2-h/2,w,1.6,h)
            cut=cut.union(p) if cut else p
        s=s.cut(cut.rotate((0,0,0),(0,0,1),i*36))
    return s
def plate():
    s=disk(16,0,3).edges('>Z').chamfer(.6)
    s=s.union(poly([(-2.8,-15),(0,-18),(2.8,-15)],2.5))
    s=s.union(disk(12.5,2.9,3).edges('>Z').chamfer(.7))
    return s
def finish(s,z,ys):
    s=s.cut(block(0,0,-1,6.9,6.9,5.4))
    for y in ys:s=s.cut(slot(z).translate((0,y,0)))
    return s
def core(y,d,z,w=15):
    return block(0,y,4.8,w,d,z-4.8,1.7)
def tower(x,y,z,r,h,n=8):
    return W().polygon(n,2*r).extrude(h).translate((x,y,z))
def facet(st):
    return W().newObject([cq.Solid.makeLoft([W().workplane(offset=z).center(x,y).polygon(n,2*r).val() for x,y,z,r,n in st],ruled=True)])
def stripe(p,v,w):
    return front(p,v,w).edges('<Y').chamfer(.22)
sites={'Oracle':(31,[-1,5,11]),'Architect':(23,[1,7]),'Colossus':(27,[3])}
def oracle():
    s=plate().union(core(5,18.8,31))
    # A ridged mantle, a hollow-eyed mask and a forked crown
    s=s.union(facet([(0,-1,5,12.3,10),(0,-1,20,8.4,10),(0,-1,27,11,10),(0,-1,30,8,10)]))
    for i in (-1,1):
        for j in range(3):
            s=s.union(facet([(i*(2.35+3.05*j),-11.3+1.32*j,3,2.26,6),(i*(1.7+1.83*j),-8+.72*j,22,1.63,6),(i*(1.6+1.73*j),-8+.61*j,26,1.66,6)]))
        # Y-shaped prongs over the shoulders
        p=[(2.5,31),(8,32),(11.4,36),(11.4,40),(13,41.4),(13,37.8),(14.7,40),(15.5,39.2),(14.1,35.1),(10.4,31),(6,29)]
        s=s.union(stripe([(i*x,z) for x,z in p],-6.9,2.9))
        p=[(4.25,30.6),(6.8,39),(5.5,42),(6.6,44.2),(8.9,39.5),(7.4,30.7)]
        s=s.union(stripe([(i*x,z) for x,z in p],-7.1,2.5))
        s=s.union(facet([(i*7,-3.3,17.5,3.1,6),(i*10,-4.25,26,5.6,6),(i*9,-4.5,30,3.1,6)]))
    mask=[(0,22),(-3.5,27),(-5.6,35),(-2.9,36.1),(0,34.5),(2.9,36.1),(5.6,35),(3.5,27)]
    head=front(mask,-5.3,7.9).edges('<Y').chamfer(1.2)
    for i in (-1,1):
        head=head.cut(front([(i*1.1,29.4),(i*3.85,32.1),(i*3.4,29.8),(i*1.2,28.3)],-11,3))
    s=s.union(head).union(stripe([(0,24),(-.84,31),(0,33),(.84,31)],-12.7,1.4))
    s=s.union(stripe([(0,12),(-2.5,19),(0,21.9),(2.5,19)],-8.8,3))
    return finish(s,*sites['Oracle'])
def architect():
    s=plate().union(core(4,14.3,23))
    s=s.union(facet([(0,0,4,8,10),(0,0,12,11.8,10),(0,0,20,10.3,10),(0,0,22,8,10)]))
    for i in (-1,1):
        for j,y in enumerate([-7,.3,7.6]):
            foot=i*(12-1.4*abs(1-j))
            s=s.union(facet([(foot,y,2.8,2.6,6),(foot*1.16,y,9,2.4,6),(i*9,y*.8,15,3.3,6)]))
            s=s.union(facet([(i*8,y*.71,10.5,3.5,6),(i*(10.4 if j==1 else 9.6),y*.83,16.6,4.3,6),(i*7.1,y*.78,22.6,2.6,6)]))
            s=s.union(facet([(i*8,y*.71,13.5,3.8,6),(i*(10.8 if j==1 else 10),y*.83,16.45,4.36,6),(i*10,y*.83,17.4,4.18,6)]))
        p=[(6,15),(10.6,11),(9.8,6),(6.4,3),(3.3,3),(3.1,5),(6.8,7.6),(6.8,11),(3.8,13)]
        s=s.union(stripe([(i*x,z) for x,z in p],-9,4))
    head=front([(0,7),(-6,11),(-7.3,16),(-4.3,20),(4.3,20),(7.3,16),(6,11)],-5,9.6).edges('<Y').chamfer(1.95)
    for i in (-1,1):
        head=head.cut(front([(i*1,13.1),(i*5.65,16.5),(i*4.6,13.6),(i*1,11.9)],-12.9,3))
    s=s.union(head).union(stripe([(0,10),(-1.6,16),(0,23.6),(1.6,16)],-13,2.8))
    return finish(s,*sites['Architect'])
def colossus():
    s=plate().union(core(2,18.2,27,17))
    for i in [-1,1]:
        for y in [-6.15,6.4]:
            for z,w,h in [(2.9,9.5,5.1),(7.9,8.0,5.8),(12,9.2,6.8)]:
                s=s.union(block(i*8.8,y,z,w,w,h,1.5).edges('>Z').chamfer(.72))
            s=s.union(block(i*9.3,y,16.5,10.7,10.7,6.3,2.4).edges('>Z').chamfer(1.65))
            for j in range(2):
                s=s.union(block(i*9.2,y,15.2+3.4*j,11.25,10.3,1.16,2.0))
        s=s.union(tower(i*10.3,4.3,19,2.8,10).edges('>Z').chamfer(.4))
        s=s.union(tower(i*10.3,4.3,25.6,3.35,1.6))
        s=s.cut(disk(1.39,24,7).translate((i*10.3,4.3,0)))
    s=s.union(block(0,-8.3,6,14.5,12,15.3,2.3).edges('>Z').chamfer(2))
    s=s.union(block(0,-8.6,19,15.4,10.5,6,2.4).edges('>Z').chamfer(2))
    for x in [-4,-2,0,2,4]:
        s=s.cut(block(x,-14.1,8.4,1.17,3,7.3))
    s=s.union(stripe([(0,14.5),(-2.9,20),(0,29),(2.9,20)],-12,3.8))
    for i in (-1,1):
        s=s.cut(front([(i*1.74,17.3),(i*6.5,19.6),(i*6.7,18.1),(i*2.2,15.9)],-12,3))
    return finish(s,*sites['Colossus'])
def wings():
    s=poly([(-4,2),(4,2),(3,5),(0,11),(-3,5)],3.1)
    for i in [-1,1]:
        def fin(p,t,z=0):return poly([(i*x,y) for x,y in p],t,z)
        s=s.union(fin([(1,3),(5,2.3),(10.5,4),(12.2,9),(9.3,8.3),(12.4,11.5),(13.6,18.4),(12.4,19.2),(5,14),(1,6)],3.1))
        for p in [[(2,4.5),(5,11.7),(12,17.3),(11.6,15.4),(5.95,10.2)],[(3.7,5.6),(10.6,12.6),(10.8,11),(5.4,5.5)],[(4,3.8),(9.8,7.0),(9.8,5.6),(6,3.6)]]:
            s=s.union(fin(p,1.08,3))
    return s
def armor():
    s=poly([(-4,2),(-10,5),(-11,12),(-6,11),(0,15),(6,11),(11,12),(10,5),(4,2)],3.1).edges('>Z').chamfer(.52)
    for i in range(3):
        w=7.8-1.5*i;y=3.9+2.55*i
        s=s.union(poly([(-w,y),(-w,y+1.2),(0,y+3.55),(w,y+1.2),(w,y),(0,y+2)],1.2,3))
    return s
def beacon():
    s=poly([(-5,2),(5,2),(7,4.8),(3,4.8),(0,7),(-3,4.8),(-7,4.8)],3.1)
    s=s.union(W().center(0,11).circle(7.75).circle(5.9).extrude(3.1))
    s=s.union(poly([(0,3.2),(-3.8,10),(0,19.9),(3.8,10)],4.25).edges('>Z').chamfer(.65))
    return s
