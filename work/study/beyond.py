import os,sys;sys.path.insert(0,os.getcwd())
from parameters import *
import bpy as b,bmesh,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as Tree
def tree(key):
 o=next(o for o in b.context.scene.objects if o.name.startswith(key));m=bmesh.new();m.from_mesh(o.data);return Tree.FromBMesh(m)
rock=tree('01');sand=tree('09');out={}
for key,rot,x0,y0,lo,hi in [('a',0,0,.003,-32.75,36),('b',pi/2,DOME_X,0,-25,23.5),('c',BEARING,0,0,-25.5,27),('e',pi/2,13.45,0,-25,23.5)]:
 u=V((cos(rot),sin(rot),0));d=V((-sin(rot),cos(rot),0));o=V((x0,y0,0));z=V((0,0,1))
 grade=[];l=[];ss=[]
 for j in range(int((hi-lo)/.043)+1):
  x=lo+j*.043;p=o+x*u
  t=sand.ray_cast(p+20*z,-z)[0];g=t.z if t and t.z>-2 else -1.48
  grade.append((x,g))
 for j in range(72):
  h=-1+j*.21;a=[];last=0
  for x,g in grade:
   p=o+x*u+h*z
   hit,normal,idx,dist=rock.ray_cast(p,d)
   ok=hit and normal.dot(d)<-.001 and h>=g
   if not ok or abs(dist-last)>.52:
    if len(a)>1:l.append([a[0],a[-1],round(h,4),round(last,2)])
    a=[]
   if ok:a.append(round(x,4));last=dist
  if len(a)>1:l.append([a[0],a[-1],round(h,4),round(last,2)])
 out[key]=[grade,l]
 print(key,len(l),flush=True)
json.dump(out,open('bg.json','w'))
