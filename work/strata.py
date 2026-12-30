import numpy as np
from scipy.ndimage import map_coordinates,zoom
from PIL import Image,ImageDraw
from parameters import SEED
rng=np.random.default_rng(SEED)
def field(h,w):
 return zoom(rng.normal(size=(h,w)).astype('f'),(H/h,W/w),order=3)
W,H=4096,2048
y=np.arange(H)[:,None]+field(10,9)*3+field(38,28)*1.5+field(80,98)*.7+field(230,520)*.6+field(H,W)*.32
bed=np.zeros((H,3))
i=0
while i<H:
 n=int(rng.uniform(9,43))
 level=rng.normal(0,10)
 bed[i:i+n]=level+np.array([2,4,5])*rng.normal()
 bed[i:i+2]-=rng.uniform(4,17)
 bed[i+2:i+3]+=6
 for j in range(2):
  k=i+int(n*rng.random())
  bed[k:k+1]+=rng.uniform(-13,6)
 i+=n
v=field(8,12)*5+field(29,38)*4+field(110,93)*4+field(230,310)*5+field(780,1140)*7+field(H,W)*11
v-=np.maximum(0,-field(H,W)-1.4)*34
img=Image.fromarray(np.uint8(np.clip([171,112,78]+bed[np.int32(np.clip(y,0,H-1))]+v[:,:,None],10,246)))
d=ImageDraw.Draw(img,'RGBA')
for i in range(540):
 x,y=rng.uniform([0,0],[W,H]);dx=rng.normal()
 for j in range(rng.integers(3,27)):
  nx=x+rng.normal()+dx;ny=y+rng.random()*3
  d.line((x,y,nx,ny),(45,23,11,int(rng.uniform(24,118))))
  x,y=nx,ny
img.save('loam.jpg',quality=92)
