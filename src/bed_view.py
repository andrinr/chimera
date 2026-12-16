from PIL import Image,ImageDraw
import numpy as np
palette=dict(White='#f1f4f8',Gold='#edb844',Teal='#50b5a2',Ivory='#ffe5b8',Slate='#82a5c5',Copper='#f18b56')
def render(data,path,color):
    tri=np.frombuffer(data,offset=84,dtype=[('n','<f4',3),('v','<f4',(3,3)),('extra','<u2')])['v']
    norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    select=norm[:,2]>0
    tri=tri[select]
    normals=norm[select]/np.linalg.norm(norm[select],axis=1)[:,None]
    img=Image.new('RGB',(1100,1100),'#15272b')
    draw=ImageDraw.Draw(img)
    for i in range(0,1101,50):
        c='#405859' if i%250==50 else '#253c40'
        draw.line((i,0,i,1100),fill=c,width=2)
        draw.line((0,i,1100,i),fill=c,width=2)
    ink=np.array(tuple(bytes.fromhex(palette[color][1:])))
    tone=.59+.43*(normals@[-.32,.4,.85])
    rgb=(tone[:,None]*ink).clip(0,255).astype('uint8').tolist()
    corners=(tri[:,:,:2]*[5,-5]+550).round().astype('int32').reshape(-1,6).tolist()
    for i in tri[:,:,2].mean(axis=1).argsort():
        draw.polygon(corners[i],fill=tuple(rgb[i]))
    img.resize((550,550),Image.Resampling.LANCZOS).save(path)
