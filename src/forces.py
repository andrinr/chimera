"""The top clip uses an alignment tooth and four affinity shoulders."""
labels=['Fire','Nature','Stone','Wind']
F,N,S,W=1,2,4,8
affinity=[N|S,F|W,N|S|W,F|N|W,N|W,F|S,F|N,S|W,F|N,F|S|W,N|S,N|W,N|S,F|W,S|W,F|S]
needs=[W,0,S|W,W,S,W|N, 0,S,N,F|N,S,S|W, 0,F|N,F|S,F,F|S,F, F,N|W,S|N,0,N,N]
def words(m):return ' + '.join(n for i,n in enumerate(labels) if m&(1<<i)) or 'Common'
def fits(i,j):return (j not in side or i in stations) and not (needs[j-1]&~affinity[i-1])

side=[1,11,19,24]
stations={1:(90,14),2:(-90,19),3:(90,13.2),5:(180,15),6:(-90,17),7:(180,15),8:(90,18),9:(180,20),10:(-90,12.95),11:(90,18),13:(-90,18),14:(90,14),15:(180,18),16:(-90,17)}

# The dominant anatomical feature selects the main filament. No mixed spools.
body_force=[N,F,S,N,N,S,F,W,F,W,S,W,N,W,S,F]
assert all(b&m for b,m in zip(body_force,affinity))
