import os,sys;sys.path.insert(0,os.getcwd())
from parameters import *
import bpy as b,bmesh
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=os.path.abspath('release/Desert House - Study.glb'))
obs=list(b.context.scene.objects); trees={}
def obj(key):return next(o for o in obs if o.name.startswith(key))
mass=obj('01');dunes=obj('09')
for o in obs:
 bm=bmesh.new();bm.from_mesh(o.data);bm.transform(Matrix.Rotation(-ROT-radians(154),4,'Z')@o.matrix_world)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000009)
 bad=sum(not e.is_manifold for e in bm.edges)
 if bad and o!=dunes: print('open',o.name,bad)
 trees[o]=BVHTree.FromBMesh(bm);bm.to_mesh(o.data);bm.free()
def hit(p,d,o=mass):return trees[o].ray_cast(V(p),V(d))[3] or 1e5
def size(key,actual,target,tol=.01):
 print(key,round(actual,5),'OK' if abs(actual-target)<tol else 'CHECK')
def span(p,d):return hit(p,d)+hit(p,-V(d))
size('length',max(v.co.x for v in mass.data.vertices)-min(v.co.x for v in mass.data.vertices),LENGTH,.08)
size('tip',max(v.co.z for v in mass.data.vertices),HEIGHT,.06)
size('entry width',span((ENTRY_X,-14.5,4),(1,0,0)),CRACK)
size('entry rise',span((ENTRY_X,-14,4),(0,0,1)),HCRACK)
size('court',span((0,0,5),(1,0,0)),COURT*2)
size('oculus',span((DOME_X,0,F+RISE+.1),(0,1,0)),2*EYE)
size('oculus throat',3-hit((DOME_X+1.62,0,F+RISE+3),(0,0,-1)),1.8)
size('dome',hit((DOME_X+EYE+.001,0,F+.2),(0,0,1))+.2,RISE)
size('slit',span((12*cos(BEARING),12*sin(BEARING),1),(-sin(BEARING),cos(BEARING),0)),SLOT)
for t in [10.5,12,13.5,18.3,18.48,18.58,18.62,18.66]:
 ray=V(sun(t));lines=[]
 if t<15:
  for i in range(-600,601):
   if hit((DOME_X+i/100,0,F+.001),ray)>80:lines.append(i/100)
 else:
  for i in range(-200,201):
   p=V((-cos(BEARING)*7.97-sin(BEARING)*i/100,-sin(BEARING)*7.97+cos(BEARING)*i/100,F+.58))
   if hit(p,ray)>80 and hit(p,ray,dunes)>80:lines.append(i/100)
 if t>=18 and lines:
  center=sum(lines)/len(lines)
  heights=[]
  for j in range(1,300):
   p=V((-cos(BEARING)*7.97-sin(BEARING)*center,-sin(BEARING)*7.97+cos(BEARING)*center,F+j/100))
   if hit(p,ray)>80 and hit(p,ray,dunes)>80:heights.append(j/100)
  print('Pier, illuminated width and highest point (m)', t,round(len(lines)/100,3),max(heights or [0]))
 else:print('Ray transect (solar hour, first and last lit points in m)',t,lines[:1],lines[-1:])
# Check contacts with the slab and with other solids after GLB round trip
fixtures=[o for o in obs if o not in [mass,dunes] and not o.name.startswith(('Hand','Sleeve','Leg','08','Head wrap'))]
bounds={o:[(min(v.co[i] for v in o.data.vertices),max(v.co[i] for v in o.data.vertices)) for i in range(3)] for o in fixtures}
for i,o in enumerate(fixtures):
 bnd=bounds[o];z=bnd[2][0]
 if min(abs(z-F),abs(z-F+.105))>.001:
  supports=[q for q in fixtures if abs(bounds[q][2][1]-z)<.001 and all(min(bounds[q][k][1],bnd[k][1])-max(bounds[q][k][0],bnd[k][0])>0 for k in range(2))]
  if not supports and not (o.name.startswith('Sandals') and hit((*[sum(t)/2 for t in bnd[:2]],.01),(0,0,-1),dunes)<.012):print('unsupported',o.name)
 for q in fixtures[:i]:
  if all(min(bounds[q][k][1],bnd[k][1])-max(bounds[q][k][0],bnd[k][0])>.001 for k in range(3)) and trees[o].overlap(trees[q]):print('overlap',o.name,q.name)
 if not o.name.startswith(('02','Sandals')):
  for x in bnd[0]:
   for y in bnd[1]:
    if hit((x,y,F+.001),(0,0,1))+F<bnd[2][1]-.001:print('intrusion',o.name)
# Test the sand seam with paired vertical rays looking for exposed sky below
for t in range(721):
 a=2*pi*t/720
 for r in range(140,430):
  p=(cos(a)*r/10,sin(a)*r/10,20)
  if -32.7<p[0]<36 and -25<p[1]<23.5 and min(hit(p,(0,0,-1)),hit(p,(0,0,-1),dunes))>22.29:
   print('ground gap',p);break
print('finished')
for o in fixtures:
 if o.name.startswith('Sandals'):print(o.name,bounds[o],hit((*[sum(t)/2 for t in bounds[o][:2]],.01),(0,0,-1),dunes))
