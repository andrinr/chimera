"""Horizontal side coupling. The shoe prints roller face down. Local +Z enters the socket."""
from model import *
def carrier(detent=.23):
    # Two in-plane springs. Round the closed ends of the relief cuts.
    plate=block(0,0,0,10,10,1.8,.32)
    for sign in (-1,1):
        slit=block(sign*3.35,1.35,-1,1.20,9,4).union(disk(.6,-1,4).translate((sign*3.35,-3.15,0)))
        plate=plate.cut(slit)
        bump=5.20+detent
        tooth=[(3.95,1.4),(5,1.4),(5,3.30),(bump,4.08),(bump,4.36),(4.72,5.58),(3.95,5.58)]
        tab=front([(sign*x,z) for x,z in tooth],4.64,1.85)
        plate=plate.union(tab)
    boss=block(0,0,1.4,5.18,5.18,4.18,.45).edges('>Z').chamfer(.29)
    return plate.union(boss).cut(disk(1.72,-1,8))
def receiver(s,az,z):
    # Preserve the wheel plane, spindle and existing case stops.
    def tr(q):return q.translate((0,0,z)).rotate((0,0,0),(0,0,1),az)
    # Flat seat and sweep relief.
    s=s.cut(tr(block(0,-20.6,-5.4,12,18.8,10.8)))
    s=s.cut(tr(block(0,-23.44,-9.66,30,20,19.32)))
    s=s.cut(tr(block(0,-10.6,-2.88,5.78,6.4,5.76,.18)))
    # Ramped retainers lie below the central bearing. Hooks relax into these pockets.
    for sign in (-1,1):
        p=[(3.27,1.2),(5.58,1.2),(5.58,2.20),(5.2,2.65),(5.2,3.08),(5.75,3.72),(5.75,5.98),(3.27,5.98)]
        s=s.cut(tr(poly([(sign*x,y-13.4) for x,y in p],2.54,-4.99)))
    return s
def sample():
    # Upright coupon in the same orientation as the body.
    return receiver(block(0,-7.9,0,15,6.6,15,.35).union(block(0,-6,0,19,14,1.8,.6)),0,8.0)
