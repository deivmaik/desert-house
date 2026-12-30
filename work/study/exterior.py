"""Exterior photo study. Run in work/study with the saved, unrotated house.blend."""
import os,sys,ast
sys.path.insert(0,os.getcwd())
from parameters import *
import bpy as b, numpy as np
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
label,width,samples=args[:3]
s=b.context.scene
# Continue the same sand field around the presentation base for photography.
Y=-WIDTH/2
src=ast.parse(Path('build.py').read_text())
terrain_def=next(f for f in src.body if isinstance(f,ast.FunctionDef) and f.name=='terrain')
exec(compile(ast.Module(body=[terrain_def],type_ignores=[]),'terrain','exec'))
def axis(lo,hi):
 return np.r_[np.linspace(-390,lo,430,endpoint=False),np.linspace(lo,hi,183),np.linspace(hi,390,431)[1:]]
x,y=np.meshgrid(axis(START+.54,END-7.7),axis(Y+.39,-Y-1.23))
z=terrain(x,y)
blend=np.clip(np.maximum(x-(END-7.7),y-(-Y-1.23))/3.6,0,1)
z=np.where((x>14)&(x<31),np.minimum(z,roof(x,y)-.44+4.8*blend),z)
v=np.stack([x,y,z],axis=-1).reshape(-1,3)
k=len(x)
i=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
i=i[~((i//k>=430)&(i//k<612)&(i%k>=430)&(i%k<612))]
faces=np.stack([i,i+1,i+1+k,i+k],axis=1).astype(np.int32)
me=b.data.meshes.new('Continuous dunes')
me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel())
me.loops.add(4*len(i));me.loops.foreach_set('vertex_index',faces.ravel())
me.polygons.add(len(i));me.polygons.foreach_set('loop_start',4*np.arange(len(i),dtype=np.int32))
me.materials.append(b.data.materials['Aeolian sand'])
me.polygons.foreach_set('use_smooth',np.ones(len(i),bool))
me.update()
b.data.objects['09   |   Ergs'].data=me
s.render.engine='CYCLES';s.cycles.samples=int(samples);s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.render.resolution_x=int(width);s.render.resolution_y=int(width)*5//8
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU'
s.world=b.data.worlds.new('Atmosphere');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
b.ops.object.light_add(type='SUN');light=b.context.object;light.data.angle=radians(.525)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.clip_end=900
views={'f':((-54,-72,4.7),(-7.3,-7,6.12),41,18.28),
       'g':((-50,-70,3.8),(-7,-7,6.35),39.5,18.3),
       'd':((-55,-72,3.8),(-5.3,-7,6.12),41,18.22),
       'e':((-62,-65,2.7),(-6.3,-7,6.3),40,18.19),
       'a':((-48,-77,4.4),(-5,-6,6),40,18.3),
       'b':((-34,-73,2.4),(-5,-9,6.1),37,18.35),
       'c':((-60,-71,5.5),(-6,-5,6.1),40,18.24)}
for nm,strength,dist in [('Alluvial earth',.45,.043),('Aeolian sand',.35,.025)]:
 m=b.data.materials[nm];nt=m.node_tree; nodes=nt.nodes;links=nt.links
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
 noi=nodes.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=31;noi.inputs['Detail'].default_value=4
 coord=nodes.new('ShaderNodeTexCoord');links.new(coord.outputs['Object'],noi.inputs[0]);links.new(noi.outputs[0],bump.inputs['Height'])
 links.new(bump.outputs[0],nodes.get('Principled BSDF').inputs['Normal'])
for o in s.objects:
 if o.name.startswith(('Hand','Sleeve','Head wrap','Sandals','Leg','08 ')):
  x,y=ENTRY_X+1.6,Y-7.7
  o.location=(x,y,float(terrain(x,y))-.024)
  o.rotation_euler.z=-.42
# Keep the sky pale without washing out the shadows
nt=s.world.node_tree
path=nt.nodes.new('ShaderNodeLightPath')
mix=nt.nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value=(.53,.61,.71,1)
mix.inputs[2].default_value=(3.1,2.8,2.32,1)
nt.links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
nt.links.new(mix.outputs[0],bg.inputs[0])
for name in args[3:]:
 eye,tar,lens,t=views[name]
 cam.location=eye;cam.rotation_euler=(Vector(tar)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 light.rotation_euler=Vector(sun(t)).to_track_quat('Z','Y').to_euler()
 print('Sun',sun(t),'altitude',degrees(asin(sun(t)[2])))
 light.data.energy=7
 light.data.color=(1,.63,.34)
 bg.inputs[0].default_value=(.56,.68,.86,1)
 bg.inputs[1].default_value=.65
 s.view_settings.exposure=-.63
 s.render.filepath=os.path.abspath(label+name+'.png');b.ops.render.render(write_still=True)
