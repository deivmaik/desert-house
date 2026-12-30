import os,sys;sys.path.insert(0,os.getcwd())
from parameters import *
import bpy as b
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
label,width,samples=args[:3]
s=b.context.scene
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
views={
 'out':((-44,-71,6.6),(-1,-6,5.75),38.5,18.30),
 'in':((-9.93,0,1.29),(DOME_X,0,3.05),11.03,12),
 'court':((-5.95,-4.2,1.51),(-2.45,3.8,1.86),19,18.58),
 'air':((45,-62,61),(3,0,2),43,15),
 'plan':((0,0,76),(0,.001,0),37,12)}
for nm,strength,dist in [('Alluvial earth',.45,.043),('Aeolian sand',.35,.025)]:
 m=b.data.materials[nm];nt=m.node_tree; nodes=nt.nodes;links=nt.links
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
 noi=nodes.new('ShaderNodeTexNoise');noi.inputs['Scale'].default_value=31;noi.inputs['Detail'].default_value=4
 coord=nodes.new('ShaderNodeTexCoord');links.new(coord.outputs['Object'],noi.inputs[0]);links.new(noi.outputs[0],bump.inputs['Height'])
 links.new(bump.outputs[0],nodes.get('Principled BSDF').inputs['Normal'])
b.ops.mesh.primitive_cube_add(size=2,location=(DOME_X,0,4))
dust=b.context.object;dust.scale=(6.6,6.6,5.5)
mist=b.data.materials.new('Fines');mist.use_nodes=True
vol=mist.node_tree.nodes.new('ShaderNodeVolumeScatter');vol.inputs['Density'].default_value=.011
mist.node_tree.links.new(vol.outputs[0],mist.node_tree.nodes.get('Material Output').inputs['Volume'])
mist.node_tree.nodes.remove(mist.node_tree.nodes.get('Principled BSDF'))
dust.data.materials.append(mist)
for name in args[3:]:
 dust.hide_render=name!='in'
 eye,tar,lens,t=views[name]
 cam.location=eye;cam.rotation_euler=(Vector(tar)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens
 light.rotation_euler=Vector(sun(t)).to_track_quat('Z','Y').to_euler()
 light.data.energy=11 if t>18 else 8
 light.data.color=(1,.46,.165) if t>18 else (1,.87,.68)
 bg.inputs[0].default_value=(.82,.73,.60,1) if t>18 else (.68,.83,1,1)
 bg.inputs[1].default_value=.65 if t>18 else 1.16
 s.view_settings.exposure=2.1 if name=='in' else .45 if name=='court' else -.63
 for o in s.objects:
  if o.name.startswith(('Hand','Sleeve','Head wrap','Sandals','Leg','08 ')):
   o.location=(DOME_X-.12,-1.77,F) if name=='in' else (ENTRY_X-1.43,-WIDTH/2-1.1,0)
   o.rotation_euler.z=-1.1 if name=='in' else 0
 s.render.filepath=os.path.abspath(label+name+'.png');b.ops.render.render(write_still=True)
