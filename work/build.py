import sys,os;sys.path.insert(0,os.getcwd())
from parameters import *
import bpy as B, bmesh, numpy as np, os, sys, json, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
B.ops.wm.read_factory_settings(use_empty=True)
sc=B.context.scene
sc.unit_settings.system='METRIC'
def mat(name,rgb,rough=.88):
 m=B.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough
 return m
earth=mat('Alluvial earth',(.42,.178,.085))
n=earth.node_tree.nodes
tex=n.new('ShaderNodeTexImage');tex.image=B.data.images.load(os.path.abspath('loam.jpg'))
earth.node_tree.links.new(tex.outputs[0],n.get('Principled BSDF').inputs[0])
sand=mat('Aeolian sand',(.61,.352,.169))
water=mat('Obsidian water',(.004,.006,.007),.078)
coal=mat('Burnished earth',(.091,.039,.022))
cloth=mat('Flax',(.54,.375,.235))
black=mat('Umber linen',(.025,.013,.009))
skin=mat('Bronze',(.18,.065,.028))
def mesh(name,v,f,m=earth,smooth=False):
 me=B.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
 o=B.data.objects.new(name,me);sc.collection.objects.link(o)
 if m:me.materials.append(m)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 if smooth:
  for p in me.polygons:p.use_smooth=True
 return o
def loft(name,rings,m=earth,smooth=False):
 k=len(rings[0]);f=[list(reversed(range(k))),list(range(k*(len(rings)-1),k*len(rings)))]
 for j in range(len(rings)-1):
  for i in range(k):
   a=j*k+i;b=j*k+(i+1)%k
   f.append((a,b,b+k,a+k))
 return mesh(name,sum(rings,[]),f,m,smooth)
def box(name,x1,x2,y1,y2,z1,z2,m=earth):
 return loft(name,[[(x,y,z) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]] for z in [z1,z2]],m)
def ring(x,y,r,z,k=160,ry=None):
 return [(x+cos(2*pi*i/k)*r,y+sin(2*pi*i/k)*(ry or r),z) for i in range(k)]
def drum(name,x,y,r,z1,z2,m=earth,k=160):
 return loft(name,[ring(x,y,r,z,k) for z in [z1,z2]],m)
def apply(o,mod):
 B.context.view_layer.objects.active=o
 B.ops.object.modifier_apply(modifier=mod.name)
def cut(tool):
 mo=mass.modifiers.new('Excavate','BOOLEAN');mo.operation='DIFFERENCE';mo.solver='MANIFOLD';mo.object=tool
 apply(mass,mo);B.data.objects.remove(tool,do_unlink=True)
 assert len(mass.data.vertices)>10
def rect(*a):cut(box('cut',*a))
def rotate(o,a):
 o.data.transform(Matrix.Rotation(a,4,'Z'));return o
def arc(a,b,z,r1,r2):
 return [(r*cos(radians(t)),r*sin(radians(t)),z) for r,seq in [(r1,np.linspace(a,b,24)),(r2,np.linspace(b,a,24))] for t in seq]
# Continuous battered wedge. Roof and outer walls share every boundary vertex.
rings=[]
for i in range(81):
 t=i/80
 xb=START+(LENGTH-.06)*t;xt=xb+1.6*(1-t)
 pts=[]
 for j in range(13):
  s=j/12; x=xt+.063*sin(t*13+s*6)*sin(pi*t)
  y=(2*s-1)*(WIDTH/2-1.42*(1-t**1.45))
  z=roof(x,y)+(.04*sin(19*t+7*s)+.047*cos(23*t-4*s))*sin(pi*t)
  pts.append((x,y,z))
 rings.append([(xb,-WIDTH/2,F-.65)]+pts+[(xb,WIDTH/2,F-.65)])
mass=loft('01   |   The blade',rings)
# Sky court, reflecting pool, covered circulation ring and deep radial piers
cut(drum('void',0,0,COURT,F,22))
cut(drum('bowl',0,0,POOL,F-.105,F+.1))
drum('02   |   Still water',0,0,POOL-.007,F-.105,F-.012,water)
for a,b in [(-147,-130),(-120,-82),(-74,-45),(-37,36.3),(45,100),(126,140),(149,205.32)]:
 cut(loft('gallery',[arc(a,b,z,COURT-.45,COURT+WALK-.25) for z in [F,F+SOFFIT]]))
# A continuous covered passage behind the arcades
outer=drum('ambit',0,0,COURT+WALK,F,F+SOFFIT-.04)
mo=outer.modifiers.new('annulus','BOOLEAN');mo.operation='DIFFERENCE';mo.solver='MANIFOLD'
inner=drum('hub',0,0,COURT+.69,F-1,F+SOFFIT+1);mo.object=inner;apply(outer,mo);B.data.objects.remove(inner,do_unlink=True);cut(outer)
# A true, raked bore through the crown follows the solar-noon vector
dz=RISE-2.45
rim=[]
for j in range(49):
 t=j/48*acos(EYE/R)
 z=F+2.45+dz*sin(t)/sqrt(1-(EYE/R)**2)
 rim.append(ring(DOME_X,0,R*cos(t),z))
rim.append(ring(DOME_X+(19-F-RISE)*noon[0]/noon[2],(19-F-RISE)*noon[1]/noon[2],EYE,19))
cut(loft('vault',[ring(DOME_X,0,R,F)]+rim))
# Shallow wind-scoop above the crown, leaving a 1.8 m throat
cut(loft('wind scoop',[ring(DOME_X,0,2.4,F+RISE+1.8),ring(DOME_X,0,7.6,13.85),ring(DOME_X,0,7.6,18)]))
rect(DOME_X+R-.5,-8.7,-1.45,1.45,F,F+3.16)
# 12m fissure and descending dogleg
Y=-WIDTH/2
rect(ENTRY_X-CRACK/2,ENTRY_X+CRACK/2,Y-1,Y+3.10,0,HCRACK)
x1=ENTRY_X;x2=-6.1
slope=[[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,3.55),(x-w/2,y,3.55)] for x,y,z,w in [(x1,Y+2.12,0,CRACK),(x1,Y+3.1,0,2.1),(x2,-8.15,F,2.1),(x2,-6.2,F,CRACK)]]
cut(loft('ramp',slope))
# solar reveal
cut(rotate(box('slot',COURT-.35,WIDTH,-SLOT/2,SLOT/2,F,F+SLOT_HEIGHT),BEARING))
# Kitchen and table, private chambers, baths
rect(-13,-.45,10.48,14.48,F,F+3.32)
rect(-3.45,-1.03,8.35,11,F,F+3.02)
for j,y in enumerate([-6.25,0,6.25]):
 rect(11,18.3,y-2.85,y+2.85,F,F+3.12)
 h=y*.82
 rect(7.7 if j else 7.72,11.3,h-.72,h+.72,F,F+2.58)
for i in [1,-1]:
 y1,y2=(10.55,14.4) if i==1 else (-14.4,-10.55)
 rect(-.01,3.6,y1,y2,F,F+2.98)
 rect(.56,1.74,8.65 if i==1 else -11.2,11.2 if i==1 else -8.65,F,F+2.47)
# Relieving chambers and a double roof. Solid ribs isolate the entry and the solar slit.
def exclude(shell,tool):
 mod=shell.modifiers.new('Core','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='MANIFOLD';mod.object=tool
 apply(shell,mod);B.data.objects.remove(tool,do_unlink=True)
def core(xa,xb,ya,yb,lo,hi):return box('Core',xa,xb,ya,yb,lo,hi)
wall=1.65
bo=F+.04;to=F+3.16
ww=core(START+wall,-13.93,-WIDTH/2+wall,WIDTH/2-wall,bo,to)
exclude(ww,drum('vault clearance',DOME_X,0,R+1.19,F-1,16))
cut(ww)
# Dry stores adjacent to kitchen and entry
nn=core(-13,-3.96,5.1,9.52,bo,to)
exclude(nn,drum('vault clearance',DOME_X,0,R+1.19,F-1,16))
exclude(nn,drum('gallery clearance',0,0,COURT+WALK+.92,F-1,16))
cut(nn)
ss=core(-10,-1.05,-14.35,-7.3,bo,to)
exclude(ss,drum('gallery clearance',0,0,COURT+WALK+.92,F-1,16))
exclude(ss,loft('passage clearance',[[(-15,-14.4,z),(-11.29,-14.4,z),(-2.2,-7.15,z),(-15,-7.15,z)] for z in [F-1,16]]))
cut(ss)
# Low insulated return around the three sleeping bays
eas=core(19.46,25.9,-14.35,14.35,bo,F+2.30)
cut(eas)
for i in [-1,1]:
 ya,yb=(6.98,14.35) if i==1 else (-14.35,-6.98)
 q=core(4.7,18.48,ya,yb,bo,to)
 exclude(q,drum('gallery clearance',0,0,COURT+WALK+1,F-1,16))
 exclude(q,core(10,21,-10.04,10.04,F-1,16))
 if i<0:exclude(q,rotate(core(7,22,-1.31,1.31,F-1,16),BEARING))
 cut(q)
# Continuous roof void under the battered cap, held off all open-to-sky cuts.
plenum=[]
for x in np.linspace(START+3,17.21,56):
 y=WIDTH/2-2.74
 plenum.append([(x,-y,3.98),(x,-y,roof(x,-y)-1.44),(x,y,roof(x,y)-1.44),(x,y,3.98)])
q=loft('buffer',plenum)
exclude(q,drum('Court skin',0,0,COURT+1.55,3,19))
exclude(q,drum('Dome skin',DOME_X,0,R+1.19,3,19))
exclude(q,core(ENTRY_X-1.92,ENTRY_X+1.92,-20,-11.33,3,19))
cut(q)

# Furniture is made in local floor heights
def block(name,x,y,w,d,z,h,m=coal,bevel=.035):
 o=box(name,x-w/2,x+w/2,y-d/2,y+d/2,F+z,F+z+h,m)
 if bevel:
  mod=o.modifiers.new('Worn arris','BEVEL');mod.width=bevel;mod.segments=3;apply(o,mod)
 return o
for j,y in enumerate([-6.25,0,6.25]):
 s='0'+str(j+3)+'   |   Sleeping chamber'
 block(s,16.3,y,2.7,2.4,0,.26)
 block('Linen',16.28,y,2.35,2.1,.26,.23,cloth,.09)
 for dy in [-.5,.5]:block('Bolster',17.03,y+dy,.5,.82,.49,.15,cloth,.07)
 block('Chest',13.1,y+2.34,2,.75,0,.84)
for i in [-1,1]:
 block('Bath',2.79,12.5*i,1.32,2.84,0,.135)
 block('Basin',.8,13.8*i,1.2,.78,0,.8)
 block('Cistern',.23,12.4*i,.27,.68,0,.76)
 drum('WC',.7,12.4*i,.32,F,F+.4,cloth,48)
 drum('Inset',.7,12.4*i,.215,F+.4,F+.407,black,48)
 drum('Wash bowl',.8,13.8*i,.303,F+.8,F+.896,cloth,64)
 drum('Basin recess',.8,13.8*i,.264,F+.896,F+.9,coal,64)
 block('Spout',1.22,13.8*i,.065,.065,.8,.29,black,.012)
 block('Tap',1.10,13.8*i,.31,.065,1.09,.05,black,.01)
 for x,y,w,d in [(2.19,12.5,.12,2.84),(3.39,12.5,.12,2.84),(2.79,13.86,1.08,.12),(2.79,11.14,1.08,.12)]:
  block('Bath lip',x,y*i,w,d,.135,.38)
block('06   |   Kitchen',-9.9,13.93,5.87,.9,0,.9)
block('Sink',-8.31,13.92,1.04,.59,.9,.03,black)
block('Mixer',-8.96,13.95,.069,.069,.9,.32,black,.015)
block('Spout',-8.81,13.95,.37,.069,1.22,.058,black,.012)
block('Preparation island',-10.14,11.45,4.32,.94,0,.84)
for x in [-11,-10.46,-9.92]:drum('Hob',x,13.93,.212,F+.9,F+.92,black,32)
for x in [-5.7,-3.15]:block('Trestle',x,12.46,.42,.89,0,.62)
block('07   |   Refectory',-4.425,12.46,3.8,1.14,.62,.135)
for y in [11.36,13.56]:block('Bench',-4.425,y,3.6,.47,0,.435)
for i in [-1,1]:
 block('Divan plinth',DOME_X-.25,i*4.29,5.28,1.17,0,.25)
 block('Seat',DOME_X-.25,i*4.18,5.1,.89,.25,.18,cloth,.08)
 block('Back',DOME_X-.25,i*4.75,5.15,.22,.25,.61,coal,.075)
drum('Hearth table',DOME_X-2.97,.35,1.03,F,F+.31,coal,96)
# Grounded figure in a wind-wrapped tunic
people=[]
def tailor(name,sections,m):
 people.append(loft(name,[ring(x,y,r,z,24,ry) for z,x,y,r,ry in sections],m,True))
for i in [-1,1]:
 x=.108*i
 tailor('Sandals',[(0,x,.04*i,.059,.125),(.07,x,.04*i,.058,.103),(.12,x,.04*i,.05,.058)],black)
 tailor('Leg',[(.12,x,.04*i,.05,.058),(.22,x,.04*i,.056,.075),(.54,x,.02*i,.074,.09)],black)
tailor('08   |   Traveller',[(.28,0,0,.247,.18),(.66,0,0,.19,.14),(1,0,0,.151,.104),(1.32,0,.01,.193,.12),(1.43,0,.02,.203,.124),(1.51,0,.02,.087,.078)],black)
for i in [-1,1]:
 tailor('Sleeve',[(.9,.215*i,.06,.05,.05),(1.13,.205*i,-.005,.059,.052),(1.35,.17*i,.02,.072,.089),(1.436,.155*i,.019,.052,.065)],black)
 tailor('Hand',[(.774,.21*i,.08,.019,.026),(.846,.218*i,.074,.033,.048),(.90,.215*i,.06,.038,.045)],skin)
tailor('Head wrap',[(1.51,0,.02,.086,.078),(1.57,0,.036,.087,.103),(1.69,0,.027,.099,.11),(1.754,0,.022,.073,.085),(1.78,0,.022,.025,.039)],black)
def place(x,y,z,theta):
 for o in people:o.location=(x,y,z);o.rotation_euler.z=theta
place(ENTRY_X-1.43,Y-1.1,0,0)
# Wind field on graded grid. Low saddle protects horizon along the bore.
def terrain(x,y):
 s=np.sin;c=np.cos;ex=np.exp
 u=.86*x+.51*y;v=.86*y-.51*x
 a=.19*s(.31*u+1.6*s(v*.14))+.11*s(.61*u+.8*c(.25*v))+.05*c(.91*v+.9*c(u*.55))
 d=np.hypot(x,y)
 far=np.clip((d-24)/70,0,1)
 h=.14+a+far*(3.4*s(.139*u+.8*s(v*.082))+2.6*c(.075*v+.8*c(.081*u))+1.64*s(.21*v-.048*u)+2)
 h+=6.4*ex(-((y-19+.9*c(x*.3))/10)**2-((x-8)/28)**2)
 h+=3.8*ex(-((y+15-.25*(x-26))/7)**2-((x-31)/12)**2)
 h+=1.38*ex(-((x+23+.73*(y+16))/7)**2-((y+16)/6)**2)
 h+=.8*ex(-((x-2+.83*(y+27))/9)**2-((y+26)/6)**2)
 cutdist=np.abs(-x*sin(BEARING)+y*cos(BEARING))
 h=np.where(y<0,h-(h+1.06)*ex(-(cutdist/4.5)**2),h)
 # wind-scoured apron
 valley=ex(-((x-ENTRY_X+.46*(y-Y))/6.15)**2)*np.clip((-y-15)/4,0,1)
 h=h*(1-valley)-.34*valley
 h-=1.3*ex(-((x+18)/9)**2-((y+27)/7)**2)
 return (h-6.2*ex(-((x+44)/25)**2-((y+70)/24)**2))*np.clip((np.hypot(x-ENTRY_X,y-Y)-3.1)/2.8,0,1)
def grid(a,b):
 return np.r_[np.linspace(-330,-95,46,endpoint=False),np.linspace(-95,a,125,endpoint=False),np.linspace(a,b,141,endpoint=False),np.linspace(b,95,125,endpoint=False),np.linspace(95,330,46)]
x,y=np.meshgrid(grid(START+.54,END-7.7),grid(Y+.39,-Y-1.23))
z=terrain(x,y)
# The inner edge of the sand grid terminates within solid earth.
seam=np.maximum(x-(END-7.7),y-(-Y-1.23))
blend=np.clip(seam/3.6,0,1)
z=np.where((x>15)&(x<31)&(y>0),np.minimum(z,roof(x,y)-.25+9*blend),z)
verts=np.stack([x,y,z],axis=-1).reshape(-1,3)
idx=np.arange(x.size).reshape(x.shape)[:-1,:-1];k=len(x)
idx=idx[~((idx//k>=171)&(idx//k<312)&(idx%k>=171)&(idx%k<312))]
faces=np.stack([idx,idx+1,idx+1+k,idx+k],axis=1)
me=B.data.meshes.new('Dunes')
me.from_pydata(verts.tolist(),[],faces.tolist());me.materials.append(sand)
dunes=B.data.objects.new('09   |   Ergs',me);sc.collection.objects.link(dunes)
me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool));me.update()
# Continuous world-space lift registration and pitched floor mapping
me=mass.data
uv=me.uv_layers.new(name='Compaction')
for p in me.polygons:
 for li in p.loop_indices:
  x,y,z=me.vertices[me.loops[li].vertex_index].co
  uv.data[li].uv=((x+.73*y+36)/87,(z+2)/18) if abs(p.normal.z)<.88 else ((x+38)/86,(y+18)/38)
 if abs(p.center.z-F)>.01 and p.center.z>F+2.42 and p.center.z<F+RISE-.05 and abs(hypot(p.center.x-DOME_X,p.center.y)-R*sqrt(max(0,1-((p.center.z-F-2.45)/dz)**2*(1-(EYE/R)**2))))<.05:p.use_smooth=True
# mesh diagnostics
for o in list(sc.objects):
 bm=bmesh.new();bm.from_mesh(o.data)
 if o!=dunes:
  bad=[e for e in bm.edges if not e.is_manifold]
  if bad:print('NONMANIFOLD',o.name,len(bad))
 bm.free()
print('shell',len(me.vertices),len(me.polygons))
data={'lat':lat,'dec':dec,'half':HALF,'az':degrees(AZ),'rotation':ROT,'floor':F,'bearing':BEARING,'dome':DOME_X,'entry':ENTRY_X,'width':WIDTH,'radius':R,'rise':RISE,'eye':EYE,'pool':POOL,'court':COURT,'slot':SLOT,'height':SLOT_HEIGHT}
json.dump(data,open('survey.json','w'))
B.ops.wm.save_as_mainfile(filepath=os.path.abspath('house.blend'))
if 'export' in sys.argv:
 for o in sc.objects:o.matrix_world=Matrix.Rotation(ROT,4,'Z')@o.matrix_world
 B.ops.export_scene.gltf(filepath=os.path.abspath('../outputs/Desert House.glb'),export_format='GLB',export_yup=True,export_extras=True)
