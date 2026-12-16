"""The same vector outlines cut the medallions and draw the field guide."""
from forces import *
shapes={
 F:[(-.9,-.25),(-.66,.55),(-.24,.1),(.25,1),(.88,-.24),(.45,-.92),(-.45,-.92)],
 N:[(-.87,-.84),(-.88,.04),(-.41,.64),(.94,.99),(.75,-.25),(.25,-.81),(-.25,-.85),(.26,.22)],
 S:[(-1,0),(-.56,.85),(.56,.85),(1,0),(.56,-.85),(-.56,-.85)],
 W:[(-1,-.83),(-.35,0),(-1,.83),(.05,.83),(.98,0),(.05,-.83)]}
def marks(mask,y,r,pitch):
 bits=[bit for bit in shapes if bit&mask]
 for k,bit in enumerate(bits):
  yield [((k-(len(bits)-1)/2)*pitch+r*x,y+r*z) for x,z in shapes[bit]]
def spool(mask):
 return 2 if mask&F else 1 if mask&N else 0 if mask&S else 3
