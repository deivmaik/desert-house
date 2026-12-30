from parameters import *
import json
paths,stuff=json.load(open('lines.json'))
section=' '.join('M'+' '.join('%g,%g'%pt for pt in map(tuple,pts))+' Z' for pts in paths)
s=f'''<svg viewBox="-28 -21 62 42" width="2480" height="1680" xmlns="http://www.w3.org/2000/svg"><rect x="-28" y="-21" width="62" height="42" fill="#efe9dd"/>
<path fill-rule="evenodd" fill="#432a20" d="{section}"/>
<circle r="{COURT}" fill="none" stroke="#95816c" stroke-dasharray=".15 .12" stroke-width=".04"/>
<circle r="{POOL}" fill="#24211d"/>
<circle cx="{DOME_X}" r="{EYE}" stroke="#b65d33" fill="none" stroke-dasharray=".18 .12" stroke-width=".05"/>'''
for name,((x,u),(v,y),(z,k)) in sorted(stuff,key=lambda r:r[1][2]):
 w=u-x;h=y-v
 if name.startswith(('WC','Hob','Hearth','Wash','Basin recess','Inset')):s+=f'<circle cx="{(x+u)/2}" cy="{-(v+y)/2}" r="{w/2}" stroke="#644b37" stroke-width=".04" fill="#d2c2aa"/>'
 else:s+=f'<rect x="{x}" y="{-y}" width="{w}" height="{h}" rx=".063" stroke="#644b37" stroke-width=".036" fill="#d2c2aa"/>'
s=s.replace('-28 -21 62 42','-29 -22.5 77 46').replace('width="2480" height="1680"','width="3080" height="1840"').replace('<rect x="-28" y="-21" width="62" height="42"','<rect x="-29" y="-22.5" width="77" height="46"')
s+='<defs><pattern id="screen" patternUnits="userSpaceOnUse" width=".23" height=".23" patternTransform="rotate(32)"><path d="M0 0V.23" stroke="#a18b75" stroke-width=".054"/></pattern></defs>'
for pts in paths:
 x,y=zip(*pts)
 if 4<max(x)-min(x)<16:
  d='M'+' '.join('%g,%g'%pt for pt in map(tuple,pts))+' Z'
  s+=f'<path fill="url(#screen)" d="{d}"/>'
def label(x,y,t,k=.59,c='#392116',a='start',font='Helvetica Neue,Arial,sans-serif',space=0):
 global s
 s+=f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="{font}" font-size="{k}" fill="{c}" letter-spacing="{space}">{t}</text>'
def rule(x,y,u,v,col='#7f6d59',weight=.03):
 global s
 s+=f'<path d="M{x},{y} L{u},{v}" stroke="{col}" stroke-width="{weight}"/>'
cl='#ac4823'
s+=f'<g transform="rotate({-degrees(BEARING)})"><path d="M18.4 0 H-8" stroke="#e78045" stroke-width=".1" stroke-dasharray=".21 .13"/><path d="M-8 0l.6 -.21v.42Z" fill="#e78045"/></g>'
label(-25.8,-18.48,'Desert House',2.24,font='Georgia,serif',space=-.08)
label(45,-18.57,'GROUND PLAN     /     24° N     •     24 JUNE',.65,a='end',space=.079)
rule(-25.8,-17.35,45,-17.35)
rule(33,-15.86,33,15.86)
label(35,-14.85,'ROOMS',.56,cl,space=.14)
for i,(x,y,t) in enumerate([(-9.45,10.86,'Entrance ramp'),(-7.23,-1.92,'Open court'),(-.72,1.22,'Reflecting pool'),(DOME_X,0,'Living room'),(-9.53,-12.62,'Kitchen'),(-1.78,-12.26,'Dining room'),(13.23,-6.25,'Bedroom 1'),(13.23,0,'Bedroom 2'),(13.23,6.25,'Bedroom 3'),(1.38,-11.44,'Bath 1'),(1.38,11.44,'Bath 2')]):
 key='%02d'%(i+1)
 label(x,y+.2,key,.59,('#fff5e0' if i==2 else '#3f261c'),'middle')
 label(35,-13.02+1.40*i,key,.59,cl)
 label(36.76,-13.02+1.40*i,t,.68)
rule(35,2.52,45,2.52)
label(35,4.23,'SECTION KEY',.56,cl,space=.14)
for i,(t,f) in enumerate([('Rammed earth','#432a20'),('Enclosed void','url(#screen)'),('Water','#24211d')]):
 y=5.98+1.35*i
 s+=f'<rect x="35" y="{y-.53}" width="1" height=".59" fill="{f}"/>'
 label(36.76,y,t,.62)
rule(35,9.84,36,9.84,'#e78045',.1)
label(36.76,10.06,'Sunset axis',.62)
s+=f'<g transform="translate(36.2,13.8) rotate({degrees(ROT)})"><path d="M0,1.32 V-1.42 M-.25,-.66 L0,-1.42 .25,-.66" stroke="#422b1f" fill="none" stroke-width=".08"/></g>'
label(35.11,15.43,'N',.55,a='middle')
label(38.1,13.79,'True north',.62)
rule(-25.8,17.4,45,17.4)
label(-25.8,19.36,'Solar alignment',.91,font='Georgia,serif')
label(-25.8,20.72,'The 3 m oculus admits the noon sun. A 640 mm slit faces the last light at 296.19°.',.63)
label(16.2,19.35,'Cut at 1.40 m above the floor',.64)
label(16.2,20.7,'Roof and dunes omitted',.59,cl)
for x,t in [(35,'0'),(40,'5'),(45,'10 m')]:
 label(x,19.77,t,.55,a='middle');rule(x,20.16,x,20.76)
rule(35,20.46,40,20.46,'#392116',.22);rule(40,20.46,45,20.46,'#392116',.05)
s+='</svg>'
open('plate.svg','w').write(s)
