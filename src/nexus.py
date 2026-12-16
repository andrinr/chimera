"""Lantern Nexus. Keep the square key, channel floors, twin pins and 30 mm seat."""
from style import *
def lantern(master):
    # Keep the full plinth and all functional interior faces. Carve a thinner sleeve above it.
    wall=master.intersect(disk(15.2,-.3,3.6).union(disk(10.95,3.2,19.3)))
    def radial(profile,thickness,outer):
        return front(profile,-outer+thickness,thickness)
    # Cut pointed windows down to the white moving drum. 45° shoulders close the openings.
    window=radial([(-3.12,14.75),(0,11.62),(3.12,14.75),(3.12,16.2),(0,19.32),(-3.12,16.2)],6,14)
    for i in range(8):
        wall=wall.cut(turn(window,i*45))
    # Buttresses grow from broad octagonal feet to a double point.
    for i in range(8):
        tall=(i%2==0)
        top=24.55 if tall else 21.6
        f=cq.Workplane()
        last=0
        for z,rad,w,d in [(2.38,11.84,5.85,4.65),(6.6,11.8,5.65,4.9),(10.4,11.25,4.55,3.85),(15.2,11.48,3.6,4),(19.5,12.1,4.1,4.3),(top-1.7,13.23,2.66,2.32),(top,13.75,1.15,1.15)]:
            h=w/2;b=d/2
            pts=[(-h*.62,-rad-b),(-h,-rad-.24*b),(-h*.7,-rad+b),(h*.7,-rad+b),(h,-rad-.24*b),(h*.62,-rad-b),(0,-rad-b-.34)]
            f=f.workplane(offset=z-last).polyline(pts).close();last=z
        fin=f.loft(ruled=True)
        wall=wall.union(turn(fin,22.5+i*45))
    # Four structural diamonds under the windows, with recessed centers.
    for angle in (0,90,180,270):
        relief=radial([(0,3.12),(3.85,7.35),(0,11.9),(-3.85,7.35)],3.1,13.13)
        well=radial([(0,5.24),(1.9,7.48),(0,9.78),(-1.9,7.48)],1.82,13.5)
        wall=wall.union(turn(relief.cut(well),angle))
    return wall
def rosette():
    cap=cq.importers.importStep(str(BASE/'src/masters/Crown.step'))
    # Scallop the rim for a positive fingertip purchase. Do not touch the drum.
    for i in range(12):
        cap=cap.cut(turn(disk(1.58,-1,5).translate((0,-12.35,0)),15+30*i))
    for i in range(4):
        ray=poly([(-1.22,-4.68),(0,-9.38),(1.22,-4.68),(0,-3.5)],1,-.28)
        cap=cap.cut(turn(ray,45+i*90))
    return cap
