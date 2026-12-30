varying vec3 w,n;
varying vec2 st;
uniform vec3 sun,albedo;
uniform mat4 lightVP,reflectVP;
uniform sampler2D depths,loam,mirrorTex;
uniform float cut,table;
uniform float kind,reflected,eyeZ,stepSize;
uniform vec2 size;
float hash(vec2 p){
 vec3 p3=fract(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float noise2(vec2 x){
 vec2 i=floor(x),u=fract(x);u=u*u*(3.-2.*u);
 return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+1.),u.x),u.y);
}
vec3 shadowUV(vec3 p){return (lightVP*vec4(p,1.)).xyz*.5+.5;}
float vis(vec3 s){
 if(any(greaterThan(abs(s.xy-.5),vec2(.5))))return 1.;
 return step(s.z,texture2D(depths,s.xy).r);
}
float daylight(vec3 p,vec3 norm){
 vec3 u=shadowUV(p+norm*stepSize*1.2+sun*.013);
 float a=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)a+=vis(u+vec3(float(i),float(j),0.)/3072.);
 return a/9.;
}
void main(){
 if(cut>.5 && kind!=9.){
  if(kind==2.||kind==4.)discard;
  if(cut>1.5 ? w.y<.003 : w.z>.58)discard;
 }
 if(reflected>.5 && w.z<eyeZ-.0001)discard;
 vec3 N=normalize(n),V=w-cameraPosition;
 float d=length(V);V/=d;
 float noon=smoothstep(.02,.42,sun.z);
 float grain=hash(gl_FragCoord.xy)-.5;
 float flatness=max(dot(V,sun),0.);
 vec3 horizon=mix(vec3(1.,.79,.6),vec3(.99,.935,.84),noon);
 vec3 sky=mix(horizon,mix(vec3(.52,.535,.57),vec3(.36,.59,.73),noon),pow(clamp(V.z,0.,1.),.58));
 sky+=pow(flatness,14.)*vec3(.24,.18,.11)+smoothstep(.999984,.999995,flatness)*.85;
 if(kind==9. && table>.5){gl_FragColor=vec4(vec3(.862,.839,.799)-V.z*.13+grain*.009,1.);return;}
 if(kind==9.){gl_FragColor=vec4(mix(sky,vec3(1.,.98,.93),.94*(1.-smoothstep(6.6,8.5,length(cameraPosition.xy-vec2(DOMEX,0)))))+grain*.015,1.);return;}
 bool earth=kind==1.,sand=kind==2.,water=kind==3.;
 float rad=length(w.xy),room=length(w.xy-vec2(DOMEX,0.));
 float inside=1.-smoothstep(.0,1.3,max(max(abs(w.y)-14.,w.x-21.),-w.x-24.));
 if(sand||w.z>11.|| (w.z>4.&&N.z>.85))inside=0.;
 float dom=(1.-smoothstep(6.5,7.85,room))*inside;
 float court=(1.-smoothstep(8.,10.,rad))*inside;
 vec3 col=albedo;
 if(earth){
  vec3 clay=texture2D(loam,st).rgb;
  vec2 q=vec2(w.x+.8*w.y,w.z);
  float rugged=noise2(q*vec2(11.,45.))-.5;
  float pits=noise2(q*vec2(4.,12.));
  col=pow(clay,vec3(.46))*vec3(.97,1.04,1.05);
  col*=.98+.13*rugged-.32*smoothstep(.80,.98,pits);
  col*=.74+.26*smoothstep(.0,.63,w.z-eyeZ+abs(N.z)*.62);
 }
 if(sand){
  float t=dot(w.xy,vec2(.71,.55))+.28*sin(.9*w.x+.31*w.y)+noise2(w.xy*.47)*.42;
  float ripple=sin(t*29.)*.017*(1.-smoothstep(16.,61.,d));
  N=normalize(N+vec3(ripple,ripple*.54,0.));
  col=vec3(.91,.735,.557)*(.94+noise2(w.xy*.31)*.08+ripple*.46);
 }
 float nd=max(dot(N,sun),0.);
 float l=daylight(w,N)*smoothstep(-.0145,.013,sun.z);
 float h=clamp(sun.z*3.,0.,1.);
 vec3 beam=mix(vec3(1.,.48,.19),vec3(1.,.94,.83),smoothstep(.0,.31,sun.z));
 vec3 ambient=mix(vec3(.36,.31,.31),vec3(.53,.53,.56),noon)*(.9+.12*N.z);
 vec3 shade=mix(vec3(.19,.132,.11),vec3(.40,.296,.233),noon);
 shade*=.64+.55*court+dom*.32+.11*N.z;
 shade*=.75+.25*smoothstep(0.,2.8,w.z-eyeZ+max(N.z,0.)*.83);
 ambient=mix(ambient,shade,inside);
 float gain=mix(.96,.82,noon)+dom*1.67+court*1.55*(1.-noon);
 vec3 c=col*(ambient+gain*beam*l*pow(nd,.58));
 if(sand){
  c=col*(ambient*.91+beam*l*(.105+.76*pow(nd,.62))*(1.-.52*noon));
  c+=vec3(.058,.046,.039)*noon*l;
 }
 if(earth && dom>.01)c*=vec3(1.,.88,.8);
 if(earth && court>.01)c+=.045*court*col;
 if(earth && inside<.1)c=mix(c,vec3(dot(c,vec3(.4,.4,.2))),.14);

 if(water){
  vec4 a=reflectVP*vec4(w,1.);
  vec3 reflectedLight=texture2D(mirrorTex,.5+.5*a.xy/a.w).rgb;
  c=vec3(.012,.012,.014)+reflectedLight*(.31+.52*pow(1.-abs(V.z),2.6));
 }
 // Integrate light scattering along the view ray against this frame's sun depth map.
 if(cut<.5 && reflected<.5 && length(cameraPosition.xy)<24.&&cameraPosition.z<12.){
  float len=min(d,24.),sum=0.;
  vec3 start=shadowUV(cameraPosition),delta=shadowUV(cameraPosition+V*len)-start;
  for(int i=0;i<56;i++){
   float t=(float(i)+.5+grain)/56.;
   vec3 pos=cameraPosition+V*len*t;
   float density=0.;
   if(length(pos.xy-vec2(DOMEX,0))<6.45&&pos.z<10.98)density=.069;
   if(length(pos.xy)<8.7&&pos.z<2.1&&sun.z<.115)density=.235*smoothstep(-.0145,.013,sun.z);
   if(density>0.)sum+=density*vis(start+delta*t);
  }
  c+=sum*len/56.*beam;
 }
 if(cut>.5){
   vec3 L=normalize(vec3(.4,-.54,.8));
   float ao=1.-.19*exp(-abs(w.z-eyeZ)*1.8);
   c=col*(.48+.55*max(dot(N,L),0.))*mix(ao,1.,max(N.z,0.));
   if(cut<1.5 && (w.x>19.4 || (w.x<-13.8 && room>7.5) || (w.x>4.65 && abs(w.y)>9.7 && abs(-w.x*sin(-1.16937)+w.y*cos(-1.16937))>1.2) || (w.y<-10.&&w.x<-1.&&w.x>-10.&&w.y<.78*w.x-5.8)))c*=.46;
  }
 if(table>.5)c=mix(c,vec3(dot(c,vec3(.4,.4,.2))),.18);
 if(table<.5)c=mix(c,horizon,1.-exp(-max(0.,d-30.)*.0028));
 c=1.01*pow(max(c,vec3(.002)),vec3(.99));
 gl_FragColor=vec4(c+grain*.027,1.);
}
