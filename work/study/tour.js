import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import world from './world.glsl'
const $=s=>document.querySelector(s),el=$('canvas'),veil=$('#veil'),slider=$('#slider'),buttons=[...document.querySelectorAll('button')]
const vec=(...a)=>new T.Vector3(...a),up=vec(0,0,1),rad=Math.PI/180
const renderer=new T.WebGLRenderer({canvas:el,antialias:true,powerPreference:'high-performance'})
const scene=new T.Scene(),camera=new T.PerspectiveCamera(42,1,.008,860),mirrorCam=camera.clone()
camera.up.copy(up)
const RT=(x,y)=>new T.WebGLRenderTarget(x,y),shadow=RT(3072,3072),reflection=RT(864,540)
shadow.depthTexture=new T.DepthTexture(3072,3072,T.UnsignedIntType)
const depth=new T.MeshBasicMaterial({side:T.DoubleSide,colorWrite:false})
const sunCam=new T.OrthographicCamera(-39,39,39,-39,1,450)
sunCam.up.set(0,1,0)
const U=value=>({value})
const uniforms={cut:U(0),table:U(1),sun:U(vec()),lightVP:U(new T.Matrix4()),reflectVP:U(new T.Matrix4()),depths:U(shadow.depthTexture),mirrorTex:U(reflection.texture),loam:U(null),reflected:U(0),eyeZ:U(P.floor-.012),stepSize:U(78/3072)}
const vertexShader=`
varying vec3 w,n;
varying vec2 st;
void main(){
 vec4 p=modelMatrix*vec4(position,1.);
 w=p.xyz;n=mat3(modelMatrix)*normal;st=uv;
 gl_Position=projectionMatrix*viewMatrix*p;
}`
function material(kind,c=new T.Color()){
 return new T.ShaderMaterial({uniforms:{...uniforms,kind:U(kind),albedo:U(c)},vertexShader,fragmentShader:world.replaceAll('DOMEX',P.dome.toFixed(5)),side:kind===9?T.BackSide:T.FrontSide})
}
const sky=new T.Mesh(new T.SphereGeometry(640,36,26),material(9))
scene.add(sky)
let water,person=[],view=0,time=16.78,dirty=true,sunDirty=true,ready=false,intro=0,yaw=0,pitch=0,baseFov=0,transition=0
let views=[
 [[-37,-66,34],[.4,-2.8,3.0],37.2],
 [[.22,-7.55,2.1],[-2.31,4.7,1.25],57],
 [[-9.93,0,1.29],[P.dome,0,3.05],91.14],
 [[-16.3,-37.4,4.2],[P.entry,-18,6.85],56],
 [[0,-24,67],[0,-1,.16],38],
 [[-8,-61,13],[0,0,5.12],37.2]
]
let pivot=vec(),orbit=true,cap,slice,solids=[],caster=new T.Raycaster()
function makeCap(loops,vertical=false){
 const shapes=loops.map(r=>new T.Shape(r.map(([x,y])=>new T.Vector2(x,y))))
 let keep=[]
 for(let i=0;i<shapes.length;i++){
  const [x,y]=loops[i][0]
  let parent=-1
  loops.forEach((r,j)=>{
   if(i===j)return
   let c=false
   for(let k=1;k<r.length;k++){
    const [x0,y0]=r[k-1],[x1,y1]=r[k]
    if((y0>y)!=(y1>y)&&x<(x1-x0)*(y-y0)/(y1-y0)+x0)c=!c
   }
   if(c)parent=j
  })
  if(parent<0)keep.push(shapes[i]);else shapes[parent].holes.push(shapes[i])
 }
 let part=new T.Mesh(new T.ShapeGeometry(keep),new T.MeshBasicMaterial({color:0x492f20,side:T.DoubleSide}))
 if(vertical){part.rotation.x=Math.PI/2;part.position.y=.003}else part.position.z=P.floor+1.4
 scene.add(part);return part
}
let floor=P.floor-.012
function clock(t){let n=Math.round(t*60);return String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0')}
slider.min=12-P.half;slider.max=12+P.half;slider.step='any'
$('#rise').textContent=clock(+slider.min);$('#set').textContent=clock(+slider.max)
function setSun(t){
 time=t;slider.value=time
 let a=(t-12)*15*rad,{sin,cos,atan2,asin}=Math,{dec,lat,rotation:r}=P
 let e=-cos(dec)*sin(a),n=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(a),z=sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(a)
 let az=(atan2(e,n)/rad+360)%360,alt=asin(z)/rad
 uniforms.sun.value.set(e*cos(r)+n*sin(r),-e*sin(r)+n*cos(r),z).normalize()
 $('#az').textContent='Az '+az.toFixed(1)+'°   /   Alt '+alt.toFixed(1)+'°'
 $('#time').textContent=clock(t)+'  Solar'
 slider.setAttribute('aria-valuetext',clock(t)+' local solar time')
 slider.style.setProperty('--pct',(t-slider.min)/(slider.max-slider.min)*100+'%')
 buttons.forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.v===view && (!b.dataset.t||Math.abs(+b.dataset.t-time)<.001))))
 dirty=sunDirty=true
}
function drawShadow(){
 let size=orbit?42:24
 uniforms.stepSize.value=2*size/3072
 sunCam.left=-size;sunCam.right=size;sunCam.top=size;sunCam.bottom=-size;sunCam.updateProjectionMatrix()
 let center=vec(view===2?-10:0,0,3)
 sunCam.position.copy(center).addScaledVector(uniforms.sun.value,220)
 sunCam.lookAt(center);sunCam.updateMatrixWorld()
 uniforms.lightVP.value.multiplyMatrices(sunCam.projectionMatrix,sunCam.matrixWorldInverse)
 scene.overrideMaterial=depth;sky.visible=false
 renderer.setRenderTarget(shadow);renderer.render(scene,sunCam)
 sky.visible=true;scene.overrideMaterial=null;renderer.setRenderTarget(null)
 sunDirty=false
}
function direction(){return vec(Math.cos(yaw)*Math.cos(pitch),Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch))}
function aim(){
 camera.lookAt(camera.position.clone().add(direction()))
 camera.fov=Math.max(baseFov,Math.atan(Math.tan(baseFov*rad/2)*Math.min(2.6,1.56/camera.aspect))*2/rad)
 camera.updateProjectionMatrix();dirty=true
}
function pose(v){
 view=v
 let [eye,at,f]=views[v]
 orbit=v==0||v>=3;uniforms.table.value=orbit?1:0;uniforms.cut.value=v===5?2:v===4?1:0;cap.visible=v===4;slice.visible=v===5
 $('aside span').textContent=orbit?'Drag to orbit · Scroll to zoom · Shift + drag to pan · Double-click to focus':'Drag to look · Scroll to move · WASD to walk · Q / E to rise or descend'
 pivot.set(...at);baseFov=f;camera.position.set(...eye)
 let a=vec(...at).sub(camera.position).normalize()
 pitch=Math.asin(a.z);yaw=Math.atan2(a.y,a.x)
 for(let o of person){
  o.visible=view!==4

  if(view===2){
   o.position.set(P.dome-.12,-1.77,P.floor)
   o.quaternion.setFromAxisAngle(up,-1.1).multiply(o.homeQ)
  }else{o.position.copy(o.home);o.quaternion.copy(o.homeQ)}
 }
 aim();setSun(time)
}
function resize(){
 let x=el.clientWidth,y=el.clientHeight
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.45,Math.sqrt(2350000/(x*y))))
 renderer.setSize(x,y,false);camera.aspect=x/y;aim()
}
function draw(){
 if(sunDirty)drawShadow()
 sky.position.copy(camera.position)
 if(view<4 && camera.position.length()<30 && camera.position.z>floor && (view!==2 || camera.position.x>-9.8)){
  mirrorCam.copy(camera);mirrorCam.position.z=2*floor-camera.position.z
  let dir=direction();dir.z*=-1;mirrorCam.up.copy(up)
  mirrorCam.lookAt(mirrorCam.position.clone().add(dir));mirrorCam.updateMatrixWorld()
  uniforms.reflectVP.value.multiplyMatrices(mirrorCam.projectionMatrix,mirrorCam.matrixWorldInverse)
  water.visible=false;uniforms.mirrorTex.value=null;uniforms.reflected.value=1;renderer.setRenderTarget(reflection)
  renderer.render(scene,mirrorCam);renderer.setRenderTarget(null)
  uniforms.reflected.value=0;uniforms.mirrorTex.value=reflection.texture;water.visible=true
 }
 renderer.render(scene,camera);dirty=false
}
let keys=new Set(),last=0
function frame(now){
 let dt=Math.min(.06,(now-last)/1000);last=now
 if(intro){
  let k=Math.min(1,Math.max(0,(now-intro)/4000))
  camera.position.set(...views[0][0]).addScaledVector(vec(-2,-4,1.3),(1-k)**2)
  camera.lookAt(vec(...views[0][1]));dirty=true
  if(k>=1)intro=0
 }
 if(keys.size){let before=camera.position.clone()
  let key=(a,b)=>Number(keys.has(a))-Number(keys.has(b)),v=key('w','s'),u=key('d','a')
  let speed=dt*(camera.position.length()>30?12:2.9)*(keys.has('shift')?2:1)
  camera.position.addScaledVector(vec(v*Math.cos(yaw)+u*Math.sin(yaw),v*Math.sin(yaw)-u*Math.cos(yaw),key('q','e')),speed)
  if(orbit)pivot.add(camera.position.clone().sub(before));dirty=true
 }
 if(dirty)draw()
 requestAnimationFrame(frame)
}
function aimAtPivot(){
 const v=pivot.clone().sub(camera.position).normalize();yaw=Math.atan2(v.y,v.x);pitch=Math.asin(v.z);aim()
}
function stop(){if(intro){intro=0;aimAtPivot()}}
function dolly(x){
 stop()
 let offset=camera.position.clone().sub(pivot)
 let d=T.MathUtils.clamp(offset.length()*Math.exp(x),.055,260)
 camera.position.copy(pivot).add(offset.setLength(d));aimAtPivot()
}
function focus(e){
 if(!orbit)return
 stop()
 let r=el.getBoundingClientRect()
 caster.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),camera)
 let hit=caster.intersectObjects(solids,false).find(a=>(view!==4||a.point.z<.581)&&(view!==5||a.point.y>=.003))
 if(!hit)return
 pivot.copy(hit.point)
 let v=camera.position.clone().sub(pivot)
 camera.position.copy(pivot).addScaledVector(v,.42);aimAtPivot()
}
el.ondblclick=focus;el.oncontextmenu=e=>e.preventDefault()

function move(step){
 stop();camera.position.addScaledVector(direction(),step)
 dirty=true
}
let pts=new Map(),dist=()=>{let [a,b]=[...pts.values()];return Math.hypot(a[0]-b[0],a[1]-b[1])}
el.onpointerdown=e=>{stop();el.setPointerCapture(e.pointerId);pts.set(e.pointerId,[e.clientX,e.clientY])}
el.onpointermove=e=>{
 if(!pts.has(e.pointerId))return
 let [x,y]=pts.get(e.pointerId),s=pts.size===2?dist():0
 pts.set(e.pointerId,[e.clientX,e.clientY])
 if(s){if(orbit)dolly(Math.log(s/Math.max(1,dist())));else move((dist()-s)*.013);return}
 let rate=camera.fov*rad/el.clientHeight
 if(orbit){
  let d=camera.position.distanceTo(pivot)
  if(e.shiftKey||e.buttons===2){
   let a=vec(x-e.clientX,e.clientY-y,0).multiplyScalar(rate*d).applyQuaternion(camera.quaternion)
   camera.position.add(a);pivot.add(a)
  }else{
   yaw-=(e.clientX-x)*rate*2.35;pitch=T.MathUtils.clamp(pitch-(e.clientY-y)*rate*2.35,-1.57,.14)
   if(view===5)yaw=T.MathUtils.clamp(yaw,.035,Math.PI-.035);camera.position.copy(pivot).addScaledVector(direction(),-d)
  }
  aim();return
 }
 yaw+=(e.clientX-x)*rate;pitch=Math.max(-1.54,Math.min(1.54,pitch+(e.clientY-y)*rate));aim()
}
el.onpointerup=el.onpointercancel=e=>pts.delete(e.pointerId)
el.onwheel=e=>{e.preventDefault();if(orbit)return dolly(T.MathUtils.clamp(e.deltaY*(e.ctrlKey?.009:.00155),-.48,.48));move(-Math.sign(e.deltaY)*Math.min(1,Math.abs(e.deltaY)/90)*(camera.position.length()>30?2.45:.61))}
window.onkeydown=e=>{if(['a','d','w','s','q','e','shift'].includes(e.key.toLowerCase())){stop();keys.add(e.key.toLowerCase())}}
window.onkeyup=e=>keys.delete(e.key.toLowerCase());window.onblur=()=>keys.clear()
window.onresize=resize
slider.oninput=()=>{stop();setSun(+slider.value)}
for(let b of buttons)b.onclick=()=>{
 if(!ready)return
 stop();clearTimeout(transition);veil.style.opacity=1
 transition=setTimeout(()=>{if(b.dataset.t)time=+b.dataset.t;pose(+b.dataset.v);draw();veil.style.opacity=0},320)
}
async function init(){
 const bytes=Uint8Array.from(atob(glb),c=>c.charCodeAt(0))
 const result=await new GLTFLoader().parseAsync(bytes.buffer,'')
 const root=new T.Group();root.rotation.order='ZXY';root.rotation.x=Math.PI/2;root.rotation.z=-P.rotation-P.display
 root.add(result.scene);root.updateMatrixWorld(true)
 const meshes=[];root.traverse(o=>{if(o.isMesh)meshes.push(o)})
 const mats={}
 for(let o of meshes){
  scene.attach(o)
  let m=o.material,id=m.name
  if(m.map){uniforms.loam.value=m.map;m.map.anisotropy=6}
  if(id.includes('Obsidian'))water=o
  if(/^(08|Sleeve|Leg|Sandals|Hand|Head_wrap)/.test(o.name)){person.push(o);o.home=o.position.clone();o.homeQ=o.quaternion.clone()}
  let kind=o.name.startsWith("09")&&!id.includes("Aeolian")?4:m.map?1:id.includes('Aeolian')?2:o===water?3:0
  o.material=mats[id]??=material(kind,m.color.clone().convertLinearToSRGB())
 }
 solids=meshes;cap=makeCap(P.cut);slice=makeCap(P.longCut,true);pose(0);resize();draw()
 ready=true;veil.textContent='';veil.style.opacity=0
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches)intro=performance.now()
 requestAnimationFrame(frame)
}
init().catch(err=>{veil.textContent='Unable to open the model. '+err.message;console.error(err)})
