"""Chimera. X is left/right, Y points to the rear, Z is up. Units mm.
New species use an armoured socket block and faceted, mirrored ornaments.
Tuples below are (top, waist radius, shoulder radius, face height, face width).
"""
from model import *
from roster import units
forms={
 1:(24,12,11,15,6), 2:(30,8,10,25,6), 4:(21,10,11,15,8),
 5:(23,7,9,18,5), 7:(19,9,8,13,5), 8:(28,9,10,22,6),
 9:(26,8,9,22,5), 10:(21,11,9,15,7),11:(29,12,12,22,7),
 13:(27,9,10,21,6),14:(24,7,8,19,5),15:(30,10,8,26,5),16:(25,8,10,21,6)}
def site(i):
    if i in (3,6,12): return sites[{3:'Architect',6:'Colossus',12:'Oracle'}[i]]
    return forms[i][0],{1:[3],2:[1,7],3:[-1,5,11]}[units[i-1][3]]
def body(i):
    if i in (3,6,12): return {3:architect,6:colossus,12:oracle}[i]()
    h,ys=site(i)
    _,w,r,z,b=forms[i]
    def rise(*rows,n=8):
        return facet([(x,y,a,q,n) for x,y,a,q in rows])
    # Modest bevels at all the load-bearing transitions.
    parts=[plate(),core((ys[0]+ys[-1])/2,ys[-1]-ys[0]+7,h),
           rise((0,0,4,10),(0,0,h*.49,w),(0,0,h-3,r),(0,0,h-.3,7)),
           rise((0,-5,5,6),(0,-6,z-3,b+1),(0,-6,z+2,b))]
    def ornament(points,back=-5.4,thick=3):
        for k in (-1,1):
            parts.append(front([(x*k,a) for x,a in points],back,thick).edges('<Y').chamfer(.27))
    for k in (-1,1):
        def limb(*rows):
            parts.append(rise(*[(x*k,y,a,q) for x,y,a,q in rows],n=6))
        if i in (1,7,10):
            for j in (-1,0,1):
                limb((11,6*j,2.7,2.1),(13,6.3*j,9,2.35),(8,4.8*j,h-3,3.5))
        elif i in (9,14):
            limb((5,-6,2.6,3.3),(4,-4,10,2.3),(5,-3,z-2,3.2))
        elif i in (5,11,15):
            for j in range(3):
                a=5+j*5.1
                limb((8,0,a-2,3.2),(10,0,a+2,5),(7,0,a+6,3))
        else:
            limb((8,-5,2.7,4),(8,-4,9,3.3),(6,-3,h-6,4.1))
            limb((8,-3,11,3),(11,-3,h-6,4.6),(7,-3,h-.4,2.7))
    if i==1: # egg sacs and mandibles
        for k in (-1,1):
            for j in range(3):
                x,y=9.6*k,5.3*j-5
                parts.append(rise((x,y,12,2.7),(x,y,19,3.3),(x,y,23+(j==1)*2,1.15)))
        ornament([(4,15),(10,12),(9,6),(4,4),(7,9)],-8,3.5)
    if i==2: # crown and feathered cloak
        ornament([(1,27),(3,39),(6,33),(12,38),(10,29),(6,24)])
        for x in (7,10,13):
            ornament([(x-4,23),(x,26),(x+2,21),(x+1,7),(x-2,14)],-4,3)
    if i==4: # grinning chest
        parts.append(block(0,-6,6,23,11,11,1.4))
        parts.append(block(0,-5,16.5,24,12,4,1.2))
        for x in range(-9,10,3):
            parts.append(front([(x-1.25,12),(x,8),(x+1.25,12)],-10.5,2.3))
        ornament([(3,18),(7,27),(11,25),(9,17)])
    if i==5: # paired embracing tendrils
        ornament([(4,9),(11,16),(10,24),(6,27),(5,33),(10,30),(14,23),(14,14),(8,6)])
        ornament([(1,14),(5,11),(6,7),(2,4),(3,9)],-9,2.5)
    if i==7: # grasping hooks
        ornament([(5,10),(11,14),(12,21),(9,26),(14,23),(16,16),(13,9),(7,6)])
        ornament([(1,12),(5,6),(3,4),(6,5),(7,12)],-9.8,2.2)
    if i==8: # shepherd's curled horns
        ornament([(3,23),(6,30),(12,32),(16,28),(15,22),(10,20),(9,25),(12,24),(12,28),(8,27),(6,22)])
        ornament([(2,16),(9.4,19.4),(9,16),(3,12)],-7.7,3)
    if i==9: # flame pinions
        ornament([(3,17),(10,23),(15,38),(16,25),(13,21),(16,22),(14,16),(8,12),(4,11)])
        ornament([(1,22),(2,35),(6,28),(5,22)],-7,2.8)
    if i==10: # scavenger hunched over twin scoops
        ornament([(5,16),(12,10),(12,5),(4,4),(6,7),(4,10)],-8.2,3)
        ornament([(4,18),(13,25),(11,17),(7,14)])
    if i==11: # layered gills and tusks
        for a in (9,14,19):
            ornament([(4,a),(13,a+2),(16,a+8),(6,a+5)],-5.1,3.7)
        ornament([(4,16),(9,12),(11,19),(9,26),(8,18)],-8.6,2.6)
    if i==13: # spreading forked branches
        ornament([(3,21),(9,25),(10,35),(12,37),(13,31),(16,34),(15,28),(10,23),(7,19)])
        ornament([(2,18),(7,12),(12,8),(9,15),(5,19)],-7,3)
        for k in (-1,1):
            for x,a in ((7,28),(12,33)):
                parts.append(rise((x*k,-6,a-4,1.7),(x*k,-6,a,3.6),(x*k,-6,a+5,.85),n=6))
    if i==14: # cut crystal wings
        ornament([(3,14),(8,26),(15,33),(16,22),(12,16),(16,14),(12,7),(6,10)])
        ornament([(5,16),(10,25),(14,29),(11,20)],-8,1.6)
        ornament([(5,14),(12,14),(10,10)],-8,1.6)
    if i==15:
        ornament([(2,26),(7,35),(13,37),(9,33),(6,25)])
        ornament([(4,26),(12,29),(10,22),(6,19)])
        for j in range(3):
            a=6+j*5
            parts.append(front([(-8,a+4),(0,a),(8,a+4),(7,a+6),(0,a+3),(-7,a+6)],-6,5))
    if i==16: # solar ruff, jackal ears
        ornament([(1,22),(8,35),(7,21)])
        ornament([(4,14),(9,24),(15,26),(12,21),(16,19),(11,16),(14,12),(7,13)])
        ornament([(4,22),(7,30),(6,22)],-8,1.7)
    # Front masks. Eyes recessed into the last facet, center ridge raised.
    nose=8 if i in (2,9,10,16) else 5
    outline=[(0,z-nose),(-b,z-2),(-b-0.6,z+2),(-b*.58,z+4.5),(0,z+3.5),(b*.58,z+4.5),(b+.6,z+2),(b,z-2)]
    mask=front(outline,-5.2,8.2).edges('<Y').chamfer(.95)
    parts.append(mask)
    parts.append(front([(0,z-nose+.3),(-1.55,z+.6),(0,z+3.8),(1.55,z+.6)],-12.2,3.2).edges('<Y').chamfer(.32))
    s=parts[0]
    for p in parts[1:]: s=s.union(p)
    for k in (-1,1):
        s=s.cut(front([(k*x,z+a) for x,a in [(1.45,-1.6),(b-.7,-.25),(b-.65,1.8),(1.45,-.1)]],-11.9,3))
    # Discard fully enclosed voids between intersecting shoulder facets.
    if len(s.shells().vals())>1:
        s=W().newObject([cq.Solid.makeSolid(max(s.shells().vals(),key=lambda q:q.Area()))])
    return finish(s,h,ys)
