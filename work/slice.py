import os,sys;sys.path.insert(0,os.getcwd())
from parameters import *
import bpy as b,bmesh,json
data=[]
for o in b.context.scene.objects:
 if not o.name.startswith(('01','09','02','Hand','Sleeve','Leg','08','Head wrap','Sandals')):
  vs=[tuple(v.co) for v in o.data.vertices]
  data.append((o.name,[(min(t),max(t)) for t in zip(*vs)]))
bm=bmesh.new();bm.from_mesh(next(o for o in b.context.scene.objects if o.name.startswith('01')).data)
section=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,0,F+1.4),plane_no=(0,0,1))
edges=[e for e in section['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
paths=[]
while edges:
 e=edges.pop();a,z=e.verts;path=[a,z]
 while z!=a:
  match=next((k for k in z.link_edges if k in edges),None)
  if not match:print('open contour');break
  z=match.other_vert(z);edges.remove(match);path.append(z)
 paths.append([(v.co.x,-v.co.y) for v in path])
json.dump([paths,data],open('lines.json','w'))
