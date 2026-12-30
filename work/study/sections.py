import os,sys;sys.path.insert(0,os.getcwd())
from parameters import *
import bpy as b,bmesh,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as Tree
obs=b.context.scene.objects
def obj(key):return next(o for o in obs if o.name.startswith(key))
mass=obj('01');sand=obj('09')
def bm(o):
 m=bmesh.new();m.from_mesh(o.data);return m
base=bm(mass);land=bm(sand)
rock=Tree.FromBMesh(base);dune=Tree.FromBMesh(land)
def section(co,no,xdir,ydir):
 co,no,u,v=map(V,[co,no,xdir,ydir])
 m=base.copy()
 q=bmesh.ops.bisect_plane(m,geom=list(m.verts)+list(m.edges)+list(m.faces),dist=.000004,plane_co=co,plane_no=no)
 edges={e for e in q['geom_cut'] if isinstance(e,bmesh.types.BMEdge)}
 paths=[]
 while edges:
  e=edges.pop();a,z=e.verts;path=[a,z]
  while z!=a:
   match=next((k for k in z.link_edges if k in edges),None)
   if not match:print('open contour');break
   z=match.other_vert(z);edges.remove(match);path.append(z)
  paths.append([(round(w.co.dot(u),5),round(w.co.dot(v),5)) for w in path])
 m.free();return sorted(paths,key=lambda p:-len(p))
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);sr=(cos(BEARING),sin(BEARING),0);sn=(-sin(BEARING),cos(BEARING),0)
cuts={'plan':section((0,0,F+1.4),Z,X,Y),'a':section((0,.003,0),Y,X,Z),'b':section((DOME_X,0,0),X,Y,Z),'c':section((0,0,0),sn,sr,Z),'d':section((ENTRY_X,0,0),X,Y,Z),'e':section((13.45,0,0),X,Y,Z),'f':section((0,-18.445,0),Y,X,Z)}
stuff=[]
for o in obs:
 if o==mass or o==sand or o.name.startswith(('02','Hand','Sleeve','Leg','08','Head wrap','Sandals')):continue
 pts=[o.matrix_world@v.co for v in o.data.vertices]
 stuff.append((o.name,[(round(min(t),5),round(max(t),5)) for t in zip(*pts)]))
json.dump({'cut':cuts,'stuff':stuff},open('cuts.json','w'))
data=json.load(open('survey.json'));data['cut']=cuts['plan'];data['longCut']=cuts['a'];json.dump(data,open('survey.json','w'))
def point(x,y):
 h=dune.ray_cast(V((x,y,25)),V((0,0,-1)))[0]
 return h.z if h and h.z>-2 else None
def profile(vec,ctr=(0,0),limits=(-32.6,36),step=.064):
 u=V(vec);p=V((ctr[0],ctr[1],0));profile=[]
 for i in range(ceil((limits[1]-limits[0])/step)):
  a=limits[0]+step*i;v=p+u*a;z=point(v.x,v.y)
  if z!=None:profile.append((round(a,4),round(z,4)))
 return profile
profiles={'a':profile(X),'b':profile(Y,(DOME_X,0),(-25,23.5)),'c':profile(sr,(0,0),(-25.5,27.1)),'d':profile(Y,(ENTRY_X,0),(-25,23.5)),'e':profile(Y,(13.45,0),(-25,23.5))}
for k,(u,v,n) in {'front':(X,Z,(0,-1,0)),'back':((-1,0,0),Z,Y),'left':((0,-1,0),Z,(-1,0,0)),'right':(Y,Z,X),'roof':(X,Y,Z)}.items():
 u,v,n=map(V,[u,v,n]);edges=[]
 for e in base.edges:
  if len(e.link_faces)!=2:continue
  p,q=[f.normal for f in e.link_faces]
  if max(p.dot(n),q.dot(n))<-.00001:continue
  if p.dot(q)>.993 and p.dot(n)*q.dot(n)>.0000001:continue
  a,c=[w.co.copy() for w in e.verts]
  if (a-c).length<.012:continue
  if abs((a-c).normalized().dot(n))>.9999999:continue
  seg=[];num=ceil((a-c).length/.055)
  for i in range(num+1):
   w=a.lerp(c,i/num);ray=w+n*.014
   ok=rock.ray_cast(ray,n)[0] is None and dune.ray_cast(ray,n)[0] is None
   if ok:seg.append((round(w.dot(u),4),round(w.dot(v),4)))
   if not ok or i==num:
    if len(seg)>1:edges.append([seg[0],seg[-1]])
    seg=[]
 # Grade contacts seen along face and joint lines traced with parallel rays
 hatches=[];grade=[]
 if k!='roof':
  start,end=((-32.7,36) if k=='front' else (-36,32.7)) if abs(u.x)>.5 else (-23.5,23.5)
  for i in range(ceil((end-start)/.05)):
   x=start+i*.05;gp=u*x+n*({'front':22.95,'back':21.48,'left':30.1,'right':31.2}[k])
   z=point(gp.x,gp.y)
   if z!=None:grade.append([x,z])
  for j in range(70):
   z=-1.05+j*.224;seg=[];last=None
   for i in range(ceil((end-start)/.064)):
    x=start+i*.064;ray=u*x+n*45+v*z;loc,normal,idx,d=rock.ray_cast(ray,-n)
    ok=loc and not dune.ray_cast(ray,-n,d-.002)[0]
    if not ok or (last and abs(d-last)>.29):
     if len(seg)>1:hatches.append((seg[0][0],seg[-1][0],round(z,4),seg[0][1]))
     seg=[]
    if ok:seg.append((round(x,4),round(normal.dot(n),2)));last=d
    else:last=None
   if len(seg)>1:hatches.append((seg[0][0],seg[-1][0],round(z,4),seg[0][1]))
 else:
  import numpy as np
  contour=[]
  for j in range(-4,24):
   m=land.copy();h=j*.3+.004
   q=bmesh.ops.bisect_plane(m,geom=list(m.verts)+list(m.edges)+list(m.faces),dist=.00001,plane_co=(0,0,h),plane_no=Z)
   for e in q['geom_cut']:
    if isinstance(e,bmesh.types.BMEdge):
     a,c=[g.co for g in e.verts];mid=(a+c)*.5
     if (a-c).length<.95 and mid.z> -1.5 and rock.ray_cast(mid,V(Z))[0]==None:contour.append([(round(g.x,4),round(g.y,4)) for g in [a,c]])
   m.free()
  grade=contour
 print(k,len(edges),len(hatches),len(grade),flush=True)
 profiles[k]=dict(edges=edges,hatches=hatches,grade=grade)
json.dump(profiles,open('projected.json','w'))
