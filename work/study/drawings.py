from parameters import *
import json, random, os, sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
for f,n in [('r','Arial'),('b','Arial Bold'),('n','Arial Narrow'),('m','Courier New')]:
 pdfmetrics.registerFont(TTFont(f,'/System/Library/Fonts/Supplemental/'+n+'.ttf'))
doc=json.load(open('cuts.json'));cut=doc['cut'];stuff=doc['stuff'];pr=json.load(open('projected.json'))
outfile='release/Desert House - Drawing Set.pdf'
c=Canvas(outfile,pagesize=(841*mm,594*mm),pageCompression=1)
c.setTitle('Desert House   /   02     Architectural study');c.setAuthor('Desert House')
rand=random.Random(243)
def setup(s=1,x=0,y=0):
 global S,O,T
 S=s;O=x;T=y
def pt(x,y):return O+x*S,T+y*S
def style(w,g=0,ds=None):
 c.setLineWidth(w);c.setStrokeGray(g);c.setDash(ds or [])
def stroke(a,b,d,e,w=.2,g=.04,ds=None):
 style(w,g,ds);c.line(*pt(a,b),*pt(d,e))
def paths(lines,close=False):
 p=c.beginPath()
 for a in lines:
  if len(a)<2:continue
  p.moveTo(*pt(*a[0]))
  for b in a[1:]:p.lineTo(*pt(*b))
  if close:p.close()
 return p
def draw(p,w=.2,g=.04,fill=None,ds=None):
 style(w,g,ds)
 if fill!=None:c.setFillGray(fill)
 c.drawPath(p,stroke=int(w>0),fill=int(fill!=None),fillMode=0)
def line(a,w=.2,g=.04,fill=None,ds=None):draw(paths([a],fill!=None),w,g,fill,ds)
def rect(x,y,u,v,w=.2,g=.04,fill=None,ds=None):
 draw(paths([[(x,y),(u,y),(u,v),(x,v)]],True),w,g,fill,ds)
def circle(x,y,r,w=.2,g=.04,fill=None,ds=None):
 style(w,g,ds)
 if fill!=None:c.setFillGray(fill)
 c.circle(*pt(x,y),S*r,stroke=int(w>0),fill=int(fill!=None))
def label(x,y,t,k=2.7,f='r',a='center',g=.06,angle=0,pad=0):
 c.saveState();c.translate(*pt(x,y));c.rotate(angle)
 sz=pdfmetrics.stringWidth(str(t),f,k);off={'left':0,'center':-sz/2,'right':-sz}[a]
 if pad:
  c.setFillGray(1);c.rect(off-pad,-k*.5,sz+2*pad,k*1.1,fill=1,stroke=0)
 c.setFont(f,k);c.setFillGray(g);c.drawString(off,-.342*k,str(t));c.restoreState()
def hatch(p,bounds,kind='earth',scale=1):
 a,b,u,v=bounds;w=(u-a)*S;h=(v-b)*S
 c.saveState();c.clipPath(p,stroke=0,fill=0,fillMode=0);c.translate(*pt(a,b))
 def run(lines,sw,g):
  style(sw,g);c.lines(lines)
 if kind=='earth':
  run([(i*1.32*scale,0,i*1.32*scale+h*.56,h) for i in range(-int(h/scale),int(w/1.32/scale)+1)],.135,.24)
  run([(0,i*2.7*scale,w,i*2.7*scale) for i in range(1,int(h/2.7/scale)+1)],.12,.25)
  run([(x,y,x+.29,y+.1) for x,y in [(rand.random()*w,rand.random()*h) for i in range(int(w*h*.3))]],.2,.27)
 if kind=='fill':
  for j in range(0,int(h)+1,4):
   run([(x,j,x+1,j+1.6) for x in range(-1,int(w)+1,4)]+[(x+1,j+1.6,x+2,j+.2) for x in range(-1,int(w)+1,4)],.12,.43)
 if kind=='sand':
  run([(x,y,x+.18,y) for x,y in [(rand.random()*w,rand.random()*h) for i in range(int(w*h*.36))]],.21,.36)
 if kind=='void':
  run([(i*3.,0,i*3.-h,h) for i in range(0,int((w+h)/3)+1)],.095,.57)
 if kind=='water':
  run([(0,i*1.09,w,i*1.09) for i in range(1,int(h/1.09)+1)],.13,.37)
  run([(x,y,x+rand.uniform(.6,6),y) for x,y in [(rand.random()*w,rand.random()*h) for i in range(int(w*h*.045))]],.21,.18)
 c.restoreState()
def wall(key,bounds):
 p=paths(cut[key],True);draw(p,0,0,.92);hatch(p,bounds);draw(p,.56,.035)
def bar(x,y,s):
 setup()
 for i in range(5):rect(x+s*i,y,x+s*(i+1),y+1.65,.18,0,i%2)
 for i in [0,1,5]:label(x+i*s,y+4.5,str(i)+(' m' if i==5 else ''),2.42,'m')
def page(num,name,ref,scale=100):
 global sheet
 sheet=num
 c.scale(mm,mm);c.setLineJoin(1);c.setLineCap(1);setup()
 rect(12,12,829,582,.29)
 label(23,568,'DESERT HOUSE',7.9,'b','left')
 stroke(102,563,102,574,.26)
 label(110,568,name,6.6,'r','left')
 label(818,569,'24° N    /    24 JUNE     +     SOLAR TIME',3.24,'m','right')
 stroke(12,556,829,556,.22);stroke(12,42,829,42,.35)
 label(23,31,'D H   /   0 2       •       D E S I G N   S T U D Y',3.18,'b','left')
 label(23,21,'ORIGINAL RAMMED EARTH RESIDENCE     /     CONCEPT DESIGN',2.55,'r','left',.32)
 label(222,31,ref.upper(),3.17,'b','left')
 label(222,21,'DIMENSIONS  mm      /      LEVELS  m      /      FLOOR  ±0.000',2.55,'r','left',.32)
 label(497,31,'1 : %d     AT A1'%scale if scale else 'AS NOTED     AT A1',3.24,'b','left')
 label(497,21,'FOR DESIGN REVIEW ONLY',2.53,'r','left',.32)
 if scale:bar(582,24,1000/scale)
 else:label(623,26,'ENLARGED SECTIONS',2.9,'m')
 for x in [210,482,694,758]:stroke(x,12,x,42,.18)
 label(726,32,'REV   02',3.1,'m');label(726,22,'SHEET   %02d / 07'%num,2.7,'m')
 label(793,27,'A.%02d'%num,10.3,'b')
def end():c.showPage()
def north(x,y):
 setup()
 c.saveState();c.translate(x,y);c.rotate(degrees(ROT));circle(0,0,8.5,.18)
 line([(-1.6,-7.2),(0,12.4),(1.6,-7.2),(0,-4),(-1.6,-7.2)],.3,0)
 line([(-1.6,-7.2),(0,12.4),(0,-4)],0,0,0)
 c.restoreState()
 label(x+15.2,y,'N',3.4,'b')
def dim(a,b,h,vert=False,txt='',base=None,fs=3.12):
 p=lambda u,v:(v,u) if vert else (u,v)
 stroke(*p(a,h),*p(b,h),.145,.2)
 for i in [a,b]:
  stroke(*p(i,h-1.6/S),*p(i,h+1.6/S),.15,.22)
  stroke(*p(i-1.03/S,h-1.03/S),*p(i+1.03/S,h+1.03/S),.31)
  if base!=None:stroke(*p(i,base),*p(i,h),.09,.46)
 label(*p((a+b)/2,h+2.55/S),txt or ('%d'%round(abs(a-b)*1000)),fs,'r',angle=90 if vert else 0,pad=.34)
def chain(seq,h,vert=False,base=None):
 for a,b in zip(seq,seq[1:]):dim(a,b,h,vert,base=base)
def level(x,z,d=1,t=None):
 w=1/S
 line([(x,z),(x+d*2.1*w,z+3.1*w),(x-d*2.1*w,z+3.1*w),(x,z)],.2,.07,1)
 stroke(x-d*3*w,z,x+d*17*w,z,.17)
 label(x+d*9*w,z+2*w,t or ('%+.3f'%(z-F) if abs(z-F)>.001 else '±0.000'),2.78,'m',pad=.34)
def marker(x,y,t,diam=6.9):
 circle(x,y,diam*.5/S,.22,.02,1);label(x,y,t,2.8,'b')
def key(x,y,t):
 label(x,y,t,2.96,'b',pad=.7)
def notes(x,y,title,rows,w=109):
 setup();stroke(x,y,x+w,y,.32);label(x,y-6.1,title,3.14,'b','left')
 for i,(l,r) in enumerate(rows):
  y-=9.5
  label(x,y-6,l,3.02,'m','left',.25);label(x+18,y-6,r,3.31,'r','left')
 return y-15.5
def caption(x,y,n,t,info=''):
 setup();stroke(x,y-4,x+10,y-4,.74);label(x,y,n,3.61,'b','left');label(x+14,y,t,4.2,'b','left')
 if info:label(x+14,y-7,info,2.85,'r','left',.29)
def sectionline(x,y,u,v,a,num,offset=0):
 dx=u-x;dy=v-y;l=hypot(dx,dy);dx/=l;dy/=l
 for xx,yy,sg in [(x,y,1),(u,v,-1)]:
  stroke(xx,yy,xx+dx*sg*1.5,yy+dy*sg*1.5,.46)
  circle(xx,yy,.516,.32,0,1);stroke(xx-.516,yy,xx+.516,yy,.13)
  label(xx,yy+.218,a,2.87,'b');label(xx,yy-.23,'A.%02d'%num,2.21,'n')
  xx+=dx*sg*.9;yy+=dy*sg*.9
  line([(xx-dx*.29,yy-dy*.29),(xx+dx*.29,yy+dy*.29),(xx-dy*.54,yy+dx*.54)],0,0,.04)
 stroke(x+1.5*dx,y+1.5*dy,u-1.5*dx,v-1.5*dy,.125,.35,[9,1.8,1.2,1.8])
def lead(x,y,u,v,txt,side=1):
 circle(x,y,.5/S,0,0,.04);line([(x,y),(u,v),(u+side*7/S,v)],.16)
 label(u+side*8.6/S,v,txt,2.83,'r','left' if side>0 else 'right',pad=.64)
def body(x,z,h=1.77):
 def p(a,b):return (x+a*h,z+b*h)
 circle(*p(.007,.936),.056*h,.13,0,.12)
 line([p(u,v)for u,v in [(-.071,0),(-.057,.34),(-.116,.36),(-.083,.83),(-.035,.887),(.018,.888),(.08,.81),(.124,.46),(.09,.43),(.05,.63),(.092,.34),(.068,.33),(.107,.01),(.052,0),(0,.31),(-.035,0)]],.12,.03,.13)
def swatches(x,y,rows):
 setup()
 for i,(tag,name) in enumerate(rows):
  a=y-i*10
  p=paths([[(x,a),(x+13,a),(x+13,a+6),(x,a+6)]],True);draw(p,.22,0,.92 if tag=='earth' else 1);hatch(p,(x,a,x+13,a+6),tag)
  label(x+18,a+3,name,2.95,'r','left')
def planfurn():
 for name,((x,u),(v,y),(z,k)) in sorted(stuff,key=lambda r:r[1][2]):
  w=u-x;h=y-v;cx=(x+u)/2;cy=(v+y)/2
  if name.startswith(('WC','Hob','Hearth','Wash','Basin recess','Inset')):
   circle(cx,cy,w/2,.21,.08,1)
   if name.startswith(('Hob','Hearth','Basin recess')):circle(cx,cy,w*.36,.12,.19)
  elif name.startswith(('Back','Bath lip','Sliding','Bath screen')):rect(x,v,u,y,.25,.04,.68)
  else:
   rect(x,v,u,y,.21,.06,1)
   if name.startswith(('Linen','Seat','Bench','Bolster','Chest','Kitchen','Preparation','Bath','Sink','07','06')):
    rect(x+.053,v+.053,u-.053,y-.053,.11,.24)
   if name.startswith('Linen'):
    stroke(u-.81,v,u-.81,y,.14);stroke(u-.89,v,u-.89,y,.12);stroke(x,v,x+.33,v+.28,.14)
   if name.startswith(('Chest','06')):
    for j in range(1,round(w/.64)):stroke(x+w*j/round(w/.64),v,x+w*j/round(w/.64),y,.13,.2)
   if name.startswith('Bath') and h>2:circle(cx,y-.34,.058,.18)
 for y in [-6.25,0,6.25]:
  circle(13.45,y,.54,.15,.25,None,[1.7,1])
  stroke(10.63,y*.82-.7,10.63,y*.82+.72,.13,.26,[1,.85])
 for x,y,r in [(0,0,8),(DOME_X,0,1.5),(-7.23,12.7,.47)]:
  circle(x,y,r,.16,.28,None,[2.1,1.1])
 for a,b in [(-147,-130),(-120,-82),(-74,-45),(-37,36.3),(45,100),(126,140),(149,205)]:
  for i in range(1,int((b-a)/6)):
   t=radians(a+i*(b-a)/int((b-a)/6));stroke(8*cos(t),8*sin(t),9.98*cos(t),9.98*sin(t),.082,.69)
 for r in [4.75,4.87]:circle(0,0,r,.26)
 p=c.beginPath();p.circle(*pt(0,0),4.73*S);hatch(p,(-5,-5,5,5),'water')
 for a,b in [((ENTRY_X,-22),(ENTRY_X,-13.02)),((ENTRY_X,-13.02),(-6.1,-8.17))]:
  stroke(*a,*b,.2,.2)
 line([(-6.87,-8.38),(-6.1,-8.17),(-6.53,-8.81)],.23)
 label(-9.45,-11.12,'DN',2.4,'b',angle=38,pad=.5)
def plan():
 page(1,'Ground floor','Plan   /   domestic level')
 setup(10,348,298)
 # chain lines and section references
 chain([-26,-16.1,-8,0,8,11,18.3,25.9,30.16],22.32,base=20.94)
 dim(-29.84,30.16,23.72,txt='60 000    /    EXTENT ABOVE',base=20.89)
 chain([-16,-9.1,-3.4,0,3.4,9.1,16],-30.03,True,-27.7)
 dim(-16,16,-31.15,True,'32 000   CORE',base=-29.89)
 chain([-9.1,-3.4,-2.85,2.85,3.4,9.1],32,True,30.51)
 chain([-26,-12.8,-11.6,0,6.79,18.3,30.16],-23.24,base=-21.8)
 # projected high-level prow
 line([(-29.77,-20.2),(-21,-21.5),(-13.07,-22.55)],.15,.22,None,[2,1.1])
 line([(-11.33,-22.55),(-5.5,-21.92),(2.9,-20.63),(12.5,-19.24),(23.72,-16.88)],.15,.22,None,[2,1.1])
 for i,p in enumerate(cut['plan']):
  xs,ys=zip(*p)
  if min(xs)>-25 and 4<max(xs)-min(xs)<16 and not (-14<min(xs)<-12):
   hatch(paths([p],True),(min(xs),min(ys),max(xs),max(ys)),'void')
 wall('plan',(-30,-23,31,22))
 planfurn()
 sectionline(-32.68,0,33.18,0,'A',3)
 sectionline(-16.1,-21.13,-16.1,20.95,'B',3)
 sectionline(-8.51,20.05,9,-21.2,'C',4)
 sectionline(13.45,-21.05,13.45,20.99,'D',4)
 dim(-8,8,5.51,txt='Ø16 000    COURT')
 dim(-4.75,4.75,1.93,txt='Ø9 500    WATER')
 dim(DOME_X-R,DOME_X+R,2.59,txt='Ø12 700')
 dim(DOME_X-1.5,DOME_X+1.5,-2.2,txt='Ø3 000')
 dim(11,18.3,7.6,txt='7 300')
 dim(-13,-.45,15.48)
 dim(-12.8,-11.6,-17.8)
 dim(18.3,19.46,-5.95,fs=2.28)
 for x,y,t in [(-12.2,-19.64,'01'),(-7.23,1.71,'02'),(-1,-1.23,'03'),(-17.03,-.83,'04'),(-10,-12.91,'05'),(-9.73,12.6,'06'),(-1.64,12.36,'07'),(14.55,5.44,'08'),(14.55,-.84,'09'),(14.55,-7.11,'10'),(1.38,11.55,'11'),(1.38,-11.47,'12'),(-7.23,8.52,'13')]:
  if t!='05':marker(x,y,t)
 marker(-6.3,-8.41,'05')
 key(-7.23,12.7,'L2')
 label(-19.1,1.05,'LIVING',3.3,'b',pad=.49)
 label(2.06,-5.95,'COURT',3.3,'b',pad=.68)

 for y in [-6.25,0,6.25]:
  label(12.12,y-.8,'41.6 m²',2.81,'r',pad=.6)
 for x,y,a in [(-14.65,-15.86,'04 / A.07'),(4.44,3.8,'02 / A.07')]:
  label(x,y,a,2.7,'b',pad=.8)
 circle(-12.2,-15.47,1.336,.2,.13,None,[3,1])
 circle(4.69,.06,.65,.18,.13,None,[3,1])
 line([(4.7,.72),(4.43,3.45)],.158,.23)
 line([(-14.24,-15.65),(-13.53,-15.47)],.158,.23)
 level(-21.05,-1.96,t='±0.000');level(5.5,2.8,t='±0.000')
 for x,y in [(-19.1,10.49),(-18.72,-10.65),(22.58,2.46),(13.28,-12.59),(13.7,12.59),(-4.27,-12.97)]:
  label(x,y,'VOID',2.52,'m',pad=.61)
 key(6.16,-14.49,'S1')
 key(13.45,0,'L1')
 setup();stroke(690,53,690,544,.17)
 north(785,525)
 notes(702,504,'01     ROOM INDEX',[(str(i+1).zfill(2),r) for i,r in enumerate(['Fissure entry','Shaded gallery','Reflecting pool','Domed living room','Ramp landing','Kitchen','Dining','Sleeping chamber 1','Sleeping chamber 2','Sleeping chamber 3','Bath 1','Bath 2','Pantry'])])
 notes(702,348,'02     OPENINGS',[('S1','Solar slit     640 × 2 850'),('L1','Sleeping room well     Ø1 080'),('L2','Kitchen well     Ø940'),('O1','Crown oculus     Ø3 000'),('E1','Entry throat     1 200 × 12 000')])
 notes(702,264,'03     DATUMS',[('±0.00','Internal floor'),('+0.82','Arrival level'),('-0.012','Water surface'),('+1.40','Horizontal cut')])
 swatches(702,188,[('earth','Rammed earth in section'),('void','Unoccupied cavity'),('water','Still water'),('sand','Dune sand')])
 notes(702,136,'04     DRAWING REGISTER',[('A.02','Roof and contours'),('A.03','Long and transverse sections'),('A.04','Solar and bedroom sections'),('A.05','Long elevations'),('A.06','End elevations'),('A.07','Material details')])
 end()
def roofplan():
 page(2,'Roof and landform','Plan   /   apertures and solar alignment')
 setup(10,350,304)
 draw(paths(pr['roof']['grade']),.11,.54)
 draw(paths(pr['roof']['edges']),.255,.05)
 for x,y,r in [(DOME_X,0,1.5),(13.45,0,.54),(13.45,-6.25,.54),(13.45,6.25,.54),(-7.23,12.7,.47)]:
  circle(x,y,r,.26,.02,.22)
  stroke(x-r-.55,y,x+r+.55,y,.125,.11,[2,1]);stroke(x,y-r-.55,x,y+r+.55,.125,.11,[2,1])
 circle(0,0,POOL,.24,.14)
 cpath=c.beginPath();cpath.circle(*pt(0,0),POOL*S);hatch(cpath,(-5,-5,5,5),'water')
 for i in range(0,360,5):
  a=radians(i);p=cos(a);q=sin(a)
  stroke(7.43*p,7.43*q,7.59*p,7.59*q,.16)
 stroke(-8,0,8,0,.16,.26,[4,1,1,1])
 stroke(0,-8,0,8,.16,.26,[4,1,1,1])
 u,v=cos(BEARING),sin(BEARING)
 for i in [-.32,.32]:stroke(25*u-i*v,25*v+i*u,-8*u-i*v,-8*v+i*u,.14,.12,[2,1])
 stroke(25*u,25*v,-8*u,-8*v,.28)
 line([(-7.53*u-.2*v,-7.53*v+.2*u),(-8*u,-8*v),(-7.53*u+.2*v,-7.53*v-.2*u)],.19,0,0)
 label(8.43,-18.62,'296.19°',3.24,'b',angle=-67,pad=1)
 for a in range(-4,5):stroke(-29.84+.68*abs(a),a*3.35,-31.75,a*3.35,.105,.27)
 chain([i*3.35 for i in range(-4,5)],-31.59,True)
 dim(-29.84,30.16,23,txt='60 000    /    BLADE',base=21.93)
 chain([-16.1,0,13.45],21.87,base=21.23)
 chain([-6.25,0,6.25],18.06,True,14.4)
 dim(-9.44,9.44,10.76,txt='Ø18 880    UPPER REBATE',base=9.54)
 dim(-17.6,-14.6,-7.8,txt='Ø3 000',base=-6.93)
 for a in [(-14.86,1,-11,7.52,'O1   NOON OCULUS',-1),(-7.23,12.7,-9.56,15.38,'L2   KITCHEN',-1),(13.45,6.25,16.3,12.46,'L1   LIGHT WELLS',1),(-27.26,-6.7,-25,-11,'F1   RAKED FINS',1),(-12.36,-20.7,-17,-23.48,'E1   ENTRANCE',-1),(4.13,-9.95,8.33,-13.38,'S1   SUNSET AXIS',1),(3,-7.52,10.32,-9.8,'C1   COURT LEDGES',1)]:
  lead(*a)
 setup();stroke(720,51,720,542,.19);north(786,524)
 notes(732,502,'01     SOLAR GEOMETRY',[('SITE','24° N'),('DATE','24 June 2026'),('05:12','Sunrise   /   63.81°'),('12:00','Altitude   /   89.40°'),('18:37','Pier illuminated'),('18:48','Sunset   /   296.19°')],83)
 notes(732,406,'02     ROOF CUTS',[('O1','Seven rings'),('C1','Six outward steps'),('L1','Three light wells'),('L2','One light well'),('F1','Nine windward fins')],83)
 notes(732,328,'03     TERRAIN',[('0.30 m','Contour interval'),('68.9 m','Model length'),('48.7 m','Model width')],83)
 setup();stroke(732,258,815,258,.24);label(732,251,'04     SOLAR PATH',3.14,'b','left')
 setup(1,773.5,197)
 for radius in [11,22,33]:circle(0,0,radius,.16,.5)
 for ang in range(0,360,30):
  x=cos(radians(ang));y=sin(radians(ang));stroke(0,0,33*x,33*y,.12,.53)
 for a,x,y in [('N',0,37),('S',0,-37),('E',37,0),('W',-37,0)]:label(x,y,a,2.9,'b')
 def coord(t):
  e,n,z=enu(radians(15*(t-12)));d=33*(90-degrees(asin(z)))/90/hypot(e,n);return e*d,n*d
 line([coord(12+HALF*(i/60-1)) for i in range(121)],.45)
 for t in range(6,19,2):
  x,y=coord(t);circle(x,y,.76,.1,0,0);label(x,y-3.6,str(t).zfill(2),2.44,'m',pad=.36)
 setup();label(732,143,'Diagram oriented to true north',2.75,'r','left')
 label(732,136,'Local apparent solar time',2.75,'r','left')
 end()
def ground(seq,low=-3.18):
 if len(seq)<2:return
 x=seq[0][0];u=seq[-1][0];p=paths([[*seq,(u,low),(x,low)]],True)
 draw(p,0,0,1);hatch(p,(x,low,u,7),'sand')
 line(seq,.49,.02);stroke(x,low,u,low,.17,.22)
def backdrop(x1,x2,z1,z2,g=.965,sw=.22):
 rect(x1,z1,x2,z2,0,0,g)
 for i in range(1,int((z2-z1)/sw)+1):stroke(x1,z1+i*sw,x2,z1+i*sw,.089,.63)
background=json.load(open('bg.json'))
def sec(k,limits):
 lo,hi=limits
 seq=pr[k]
 # Ground cut below slab. Section through the earth banks stops at the building.
 a={'a':(-26.2,30.16),'b':(-19.42,18.11),'c':(-17.96,17.1),'e':(-16.1,16.3)}[k]
 def height(x):
  if a[0]<x<a[1]:return -1.46
  return min(seq,key=lambda p:abs(p[0]-x))[1]
 grade,hatchlines=background[k]
 rows=[(x,z) for x,z in grade if lo<=x<=hi]
 ground(rows)
 for a,b,z,d in hatchlines:
  if a<hi and b>lo and d<23:stroke(max(a,lo),z,min(b,hi),z,.101,.48 if d<14 else .69)
 if k in ['a','b']:
  x=DOME_X if k=='a' else 0
  backdrop(x-R,x+R,F,F+RISE,.982)
  for m in range(1,8):
   dx=m*.85
   for side in [-1,1]:
    line([(x+side*dx*cos(pi*.5*i/38),F+2.45+(RISE-2.45)*sin(pi*.5*i/38)) for i in range(39)],.084,.72)
  for u in [-1,1]:
   if k=='b':
    q=x+u*4.29;rect(q-.585,F,q+.585,F+.25,.32,.05,.79);rect(q-.45,F+.25,q+.43,F+.43,.27,.15,1);rect(q+u*.36,F+.25,q+u*.56,F+.86,.31,.05,.8)
  if k=='a':
   rect(x-2.89,F,x+2.39,F+.86,.22,.21,.9)
   stroke(x-2.89,F+.43,x+2.39,F+.43,.14);stroke(x-2.89,F+.25,x+2.39,F+.25,.14)
   rect(x-4,F,x-1.94,F+.31,.29,.12,.7)
  body(x-1.92 if k=='b' else x+1.97,F)
  for d in [-EYE,EYE]:
   dx=(noon[0] if k=='a' else noon[1])/noon[2]
   stroke(x+d+dx*4, F+14,x+d-dx*RISE,F,.17,.14,[3,1])
  stroke(x-1.57,F+.018,x+1.43,F+.018,.51)
 if k in ['a','c']:
  backdrop(-8,8,2.73,5.5,.99)
  for i in range(4):
   z=5.51+i*.65;rr=8.24+i*.24
   backdrop(-rr,rr,z,z+.65,.98)
   stroke(-rr,z,rr,z,.14,.42)
  for l,r in [(-7.98,-6.41),(-5.41,-2.14),(.14,5.20),(6.13,8)]:
   backdrop(l,r,F,2.73,.865);rect(l,F,r,2.73,.15,.23)
  for x in [-3.35,2.02]:rect(x-.47,F,x+.47,1.66,.14,.2,.72)
  rect(-4.75,F-.105,4.75,F-.012,.16,0,.4)
  level(.7,F-.012,1,'-0.012')
 if k=='a':
  backdrop(10,18.32,F,2.3,.96)
  rect(14.95,F,17.65,F+.26,.33,.06,.7);rect(15.1,F+.26,17.46,F+.49,.28,0,1)
  rect(16.79,F+.49,17.27,F+.64,.18,0,1)
  body(5.5,F)
 if k=='e':
  for y in [-6.25,0,6.25]:
   backdrop(y-2.85,y+2.85,F,F+3.12)
   rect(y-1.2,F,y+1.2,F+.26,.24,.1,.76)
   rect(y-1.05,F+.26,y+1.05,F+.49,.2,.13,1)
   for xx in [y-.5,y+.5]:rect(xx-.4,F+.49,xx+.4,F+.64,.21,.2,1)
   rect(y+1.965,F,y+2.715,F+.84,.32,.1,.87)
 if k=='c':
  body(-6.31,F)
  for i in range(5):
   z=F+.32+i*.622
   stroke(18.64,z,-7.999,max(F,z-.702),.18 if i in (0,4) else .108,.22,[4,.93])
  stroke(-8,F,-8,F+2.16,.65)
 wall(k,(-31,-1.6,31,14))
 for z in [F,0]:
  if z==F:stroke(lo,z,hi,z,.11,.41,[6,1,1,1])
def sections():
 page(3,'Longitudinal and transverse sections','Sections   /   dome and court')
 caption(35,537,'A','LONGITUDINAL CUT','Through the oculus, pool and middle sleeping chamber')
 setup(10,355,354)
 sec('a',(-32.8,36))
 dim(-29.84,30.16,16.58,txt='60 000',base=14.85)
 chain([-26,-22.45,-9.75,-8,8,11,18.3,25.9,30.16],-5.22,base=-3.48)
 dim(F,F+RISE,-18.54,True,'10 000')
 dim(DOME_X-1.5,DOME_X+1.5,14.26,txt='3 000',base=11.39)
 dim(-4.75,4.75,.95,txt='9 500')
 circle(-14.34,10.06,1.76,.18,.09,None,[2,1])
 lead(-13,11.21,-10.07,14.57,'01 / A.07')
 level(-23.3,F);level(-14.3,10.98);level(18.3,2.3);level(-29.52,13.97,1)
 lead(13.45,7.99,16.01,12.32,'L1   LIGHT WELL')
 lead(8.84,7.58,6.22,11.86,'C1   STEPPED RIM',-1)
 lead(22.7,1.48,24.33,8.74,'SEALED VOID')
 lead(-25.96,6.04,-29.4,8.6,'F1',-1)
 for xx,zz,t in [(DOME_X,4.88,'04'),(0,4.05,'02'),(13.48,.65,'09')]:marker(xx,zz,t)
 setup();stroke(23,283,818,283,.21)
 caption(35,266,'B','DOME CROSS SECTION','Court-side view through the crown and built-in seating')
 setup(10,345,115)
 sec('b',(-25,23.5))
 dim(-6.35,6.35,-4.88,base=-3.41);dim(-1.5,1.5,14.62,base=12.4)
 dim(F,F+RISE,2.31,True,'10 000');dim(F,F+3.16,11,True)
 level(-6.02,F);level(1.71,10.98);level(7.7,3.98)
 for x in [-10.47,10.47]:
  label(x,6.3,'ROOF VOID',2.92,'m');label(x,.74,'VOID',2.6,'m')
 for i in [-1,1]:
  lead(i*4.3,F+.4,i*6.79,-4.95,'DIVAN   +0.430',i)
 lead(-2.87,11.41,-4.43,14.3,'O1   CONCENTRIC REBATES',-1)
 lead(-20.24,6.93,-23.32,10.66,'WINDWARD FOLD',-1)
 setup();stroke(631,53,631,264,.21)
 notes(653,250,'01     LEVELS ABOVE FINISHED FLOOR',[('+14.79','Centre fin at section A'),('+11.80','Sill at top of oculus'),('+10.00','Underside of dome at throat'),('+3.55','Court soffit'),('+0.82','Arrival level'),('±0.00','Finished earth floor'),('-0.012','Water surface'),('-0.105','Pool base')],145)
 swatches(653,132,[('earth','Cut earth and integral floor'),('water','Reflecting pool'),('sand','Dune in section')])
 notes(653,91,'02     REFER TO A.07',[('01','Crown aperture'),('02','Court edge and water line')],145)
 end()
 page(4,'Solar and sleeping chamber sections','Sections   /   light paths')
 caption(35,535,'C','SUNSET AXIS     /     296.19°','A cut through the opposed wall, courtyard, solar slit and sand apron')
 setup(10,343,357);sec('c',(-25.5,26.8))
 dim(-8,8,13.87,base=11.87,txt='16 000    CLEAR')
 chain([-8,-4.75,4.75,8,18.64],-5.2,base=-3.55)
 dim(F,F+2.85,20.28,True,base=18.9)
 level(-7.94,F);level(8.86,F+SLOT_HEIGHT)
 lead(-8,1.34,-5.24,7.4,'18:37    +2.16')
 circle(16.74,.94,2.03,.22,.07,None,[3,1])
 lead(17.92,2.64,20.43,6.86,'03 / A.07')
 lead(11.62,1.85,15.92,11.15,'S1    SOLAR SLIT')
 lead(-12.15,7.77,-16.3,13.04,'ROOF VOID',-1)
 for xx,zz,t in [(-13.19,.88,'06'),(6.6,1.57,'02')]:marker(xx,zz,t)
 setup();stroke(23,282,819,282,.2)
 caption(35,263,'D','SLEEPING CHAMBERS','Three vertical wells above the private rooms')
 setup(10,343,137);sec('e',(-25,23.5))
 chain([-9.1,-3.4,-2.85,2.85,3.4,9.1],-5.1,base=-3.54)
 chain([-6.25,0,6.25],10.25,base=8.08);dim(-6.79,-5.71,8.92)
 dim(F,2.30,-1.73,True,base=-1.24);level(6.84,F)
 for j,y in enumerate([-6.25,0,6.25]):
  marker(y+.97,.88,['10','09','08'][j]);stroke(y,2.36,y,9.78,.11,.12,[4,1,1,1])
 lead(6.25,7.07,8.87,10.66,'L1    Ø1 080')
 lead(-12.2,4.97,-15.08,9.98,'EARTH CAP',-1)
 for x in [-12.05,12.05]:label(x,.72,'VOID',2.66,'m')
 setup();stroke(639,54,639,538,.2)
 notes(656,531,'01     SLIT GEOMETRY',[('640','Clear width, normal to axis'),('2 850','Head above floor'),('296.19°','True bearing at sunset'),('18:37','Selected view in the model')],149)
 notes(656,453,'02     FAR PIER   /   MEASURED RAY HEIGHT',[('18:29','+1.36 m     /     90 mm lit width'),('18:35','+1.94 m     /     360 mm lit width'),('18:37','+2.16 m     /     470 mm lit width'),('18:40','+2.39 m     /     510 mm lit width')],149)
 for j,(width,height) in enumerate([(.09,1.36),(.36,1.94),(.47,2.16),(.51,2.39)]):
  x=674+j*36;y=326
  rect(x-12,y,x+12,y+49,.16,.03,.19)
  rect(x-width*7,y,x+width*7,y+height*14,0,1,1)
  label(x,319,['18:29','18:35','18:37','18:40'][j],2.96,'m')
 label(656,300,'Projection on the receiving pier. Times rounded to the nearest minute.',2.84,'r','left')
 notes(656,247,'03     PRIVATE ROOMS',[('3','Sleeping chambers'),('7 300','Inside length'),('5 700','Inside width'),('550','Earth partition'),('3 120','Clear room height'),('1 080','Light well diameter'),('1 440','Doorway before sliding screen')],149)
 swatches(656,130,[('earth','Rammed earth'),('sand','Sand bank')])
 end()
def elevation(k):
 p=pr[k];r=random.Random(3107)
 for a,b,z,nd in p['hatches']:
  nd=abs(nd)
  # Fine horizontal lift joints on convex faces. Doubled lines mark the major beds.
  s=.145 if int((z+1.06)/.224)%4==0 else .094
  stroke(a,z,b,z,s,.17+max(0,nd)*.34)
  if .32<nd<.82:stroke(a,z-.098,b,z-.098,.12,.17+.24*nd)
  if nd<.47:stroke(a,z+.08,b,z+.08,.122,.39)
  d=a
  while d<b-.041:
   ln=min(r.expovariate(.9),b-d)
   if ln>0:
    zz=z+r.uniform(-.079,.077)
    stroke(d,zz,d+ln,zz+r.uniform(-.021,.021),r.uniform(.062,.164),r.uniform(.29,.64))
   d+=ln+r.uniform(.2,.8)
  style(.121,.3);c.lines([(*pt(x,y),*pt(x+r.uniform(.01,.065),y+.009))for x,y in [(r.uniform(a,b),z+r.uniform(-.11,.106)) for _ in range(round(1.3*(b-a)))]])
 draw(paths(p['edges']),.305,.03)
 grade=json.load(open('grades.json'))[k]
 ground(grade,-2.36)
 for h in range(5):
  seq=[(x,z-.32*(h+1)+.07*sin(x*.93+h)) for x,z in grade if z-.32*(h+1)>-2.21]
  for a,b in zip(seq,seq[1:]):
   if b[0]-a[0]<.071:stroke(*a,*b,.089,.42)
def elevations():
 page(5,'Long elevations','Elevations   /   approach and dune')
 for k,yy,t in [('front',356,538),('back',102,275)]:
  front=k=='front'
  caption(35,t,'01' if front else '02','ARRIVAL FACE' if front else 'DUNE FACE','Wall returns frame the 1 200 mm entrance.' if front else 'The high sand bank conceals the service side.')
  setup(10,408,yy);elevation(k)
  if front:
   dim(-29.84,30.16,16.14,txt='60 000',base=14.32)
   dim(0,14,-31.06,True,'14 000')
   dim(0,12,-10.07,True,base=-11.63)
   level(-12.2,0,-1);level(-27.37,14)
   lead(6.76,1.89,10.56,11.21,'S1    SUNSET SLIT')
   lead(-12.17,11.86,-9.41,14.48,'E1    12 m HIGH THROAT')
   chain([-29.84,-12.8,-11.6,6.79,30.16],-3.88,base=-2.72)
   body(ENTRY_X-.27,0)
  else:
   dim(-30.16,29.84,15.92,base=14.22)
   level(28.95,13.45,-1);level(-30,0,-1,'+0.820')
   lead(7.81,10.7,3.54,14.1,'RECESSED SEAM',-1)
   lead(-11.82,5.25,-15.86,11.81,'DUNE BANK',-1)
   lead(25.71,7.87,32.33,10.83,'RIBBED RETURN')
  setup()
  if front:stroke(23,294,818,294,.24)
 end()
 page(6,'End elevations','Elevations   /   fin array and buried toe')
 caption(35,535,'03','HIGH END','Nine projecting fins shield the dome wall.')
 setup(10,325,351);elevation('left')
 chain([i*3.35 for i in range(-4,5)],15.44,base=14.45)
 dim(0,13.97,-24.86,True,'13 970')
 level(0,13.97);level(19.45,0)
 lead(7.03,8.35,12.83,13.25,'F1   FIN')
 setup();stroke(23,292,818,292,.2)
 caption(35,272,'04','LOW END','The roof runs down into a windward bank of sand.')
 setup(10,325,107);elevation('right')
 dim(-16,16,-3.95,base=-2.46,txt='32 000   CORE WIDTH')
 level(-18,0,-1)
 setup();stroke(618,57,618,538,.2)
 notes(641,526,'01     FIN ARRAY     /     PLAN AT HIGH LEVEL',[('9','Raked buttresses'),('3 350','Axis spacing'),('26 800','First to last axis'),('13 970','Crown of centre fin above arrival')],158)
 # Fin construction stripped to its controlling stations
 setup(5,708,376)
 rect(-.06,-14,2.1,14,.32,.12,.96)
 for i in range(-4,5):
  x=-(29.84-.68*abs(i)-25);y=i*3.35;w=.65*(1.18-.08*abs(i))
  rect(x,y-w,-.06,y+w,.25,.04,.86)
  stroke(x-.66,y,2.41,y,.111,.16,[3,1])
 dim(-13.4,13.4,4.4,True,base=2.37)
 setup();label(749,378,'1 : 200',2.92,'m','left')
 notes(641,237,'02     FACE INDEX   /   DIAGRAM',[('01','Arrival face     A.05'),('02','Dune face     A.05'),('03','High end     A.06'),('04','Low end     A.06')],154)
 setup(1.7,712,122);draw(paths(pr['roof']['edges']),.13,.05)
 for x,y,t in [(0,-28,'01'),(0,28,'02'),(-37,0,'03'),(37,0,'04')]:marker(x,y,t)
 end()
def zoom(x,y,w,h,centrex,centrez,s,k):
 setup();c.saveState()
 p=c.beginPath();p.rect(x,y,w,h);c.clipPath(p,stroke=0)
 setup(s,x+w/2-centrex*s,y+h/2-centrez*s)
 l=centrex-w/(2*s);r=centrex+w/(2*s);a=centrez-h/(2*s);d=centrez+h/(2*s)
 p=paths(cut[k],True)
 draw(p,0,0,.955)
 c.saveState();c.clipPath(p,stroke=0,fill=0,fillMode=0)
 rng=random.Random(110)
 for j in range(floor((a-F)/.15),ceil((d-F)/.15)):
  z=F+j*.15
  line([(l+(r-l)*i/46,z+.003*sin(i*.3+j*4)+rng.uniform(-.002,.002))for i in range(47)],.22 if j%4 else .41,.24)
  for i in range(round(w*.69)):
   u=rng.uniform(l,r);v=z+rng.uniform(.005,.145);rr=rng.uniform(.0008,.0068)
   line([(u-rr,v),(u,v+rr*.46),(u+rr*1.53,v+.21*rr),(u+.33*rr,v-rr*.61)],.08,.27,.54 if i%4==0 else 1)
  for i in range(round(w*.15)):
   u=rng.uniform(l,r);v=z+rng.uniform(.005,.145)
   stroke(u,v,u+rng.random()*.09,v+.003,.1,.4)
 c.restoreState();draw(p,.67,.03)
 return l,r,a,d
def closezoom(x,y,w,h):
 c.restoreState();setup();rect(x,y,x+w,y+h,.138,.38)
def details():
 page(7,'Rammed earth details','Sections   /   crown, basin, slit and jamb',0)
 caption(28,539,'01','DOME CROWN     /     1 : 20','Right half of the throat. The shaft follows the noon vector.')
 x,y,w,h=27,314,366,204
 zoom(x,y,w,h,-13.75,10.51,50,'a')
 stroke(DOME_X,8.2,DOME_X,12.7,.16,.13,[5,1.2,1,1.2])
 dim(DOME_X-1.5,DOME_X+1.5,12.03,base=11.39,txt='Ø3 000')
 dim(9.18,10.98,-15.01,True,base=-14.63)
 dim(-13.68,-13.09,12.21,base=11.34)
 lead(-14.59,9.78,-13.64,9.22,'Raked bore')
 lead(-13.38,11.34,-12.54,12.21,'Stepped collar')
 level(-14.33,10.98);level(-14.42,9.18)
 label(-16.43,8.91,'AXIS',2.58,'m',angle=90)
 closezoom(x,y,w,h)
 caption(422,539,'02','POOL PERIMETER     /     1 : 5','A shallow recess leaves a 12 mm freeboard at the floor edge.')
 x,y,w,h=420,314,392,204
 zoom(x,y,w,h,4.63,-.965,200,'a')
 rect(3.21,F-.105,4.743,F-.012,.16,.04,.977)
 wp=paths([[(3.2,F-.105),(4.743,F-.105),(4.743,F-.012),(3.2,F-.012)]],True)
 hatch(wp,(3.2,F-.105,4.745,F-.012),'water')
 stroke(3.3,F-.012,4.743,F-.012,.4)
 dim(F-.105,F,4.91,True,base=4.75)
 dim(F-.105,F-.012,4.33,True)
 level(5.25,F,-1);level(4.01,F-.012)
 lead(4.747,F-.013,4.58,-.638,'Recessed water line',-1)
 lead(5.27,-1.13,5.08,-1.23,'Earth in section',-1)
 closezoom(x,y,w,h)
 caption(28,286,'03','SUNSET SLIT     /     1 : 20','Sloping ray shown at 18:37 solar time, projected along the cut.')
 x,y,w,h=27,66,366,201
 zoom(x,y,w,h,16.49,.99,50,'c')
 dim(F,F+SLOT_HEIGHT,15.73,True,base=17.4)
 for z in [.07,.26,.45]:
  stroke(12.74,z-.12,19.5,z+.058,.18,.16,[3.2,1.5])
 level(14.03,F);level(14.1,F+SLOT_HEIGHT)
 lead(17.86,2.04,18.19,2.55,'Slit head',-1)
 lead(17.16,-.81,17.41,-.43,'Sill at floor level')
 closezoom(x,y,w,h)
 caption(422,286,'04','ENTRY JAMB     /     1 : 20','Horizontal section. The splayed approach contracts to a 1 200 mm passage.')
 x,y,w,h=420,66,392,201
 zoom(x,y,w,h,ENTRY_X,-15.47,50,'plan')
 dim(-12.8,-11.6,-14.5,base=-15.25)
 stroke(ENTRY_X,-17.42,ENTRY_X,-13.59,.18,.1,[3,1.2,1,1.2])
 line([(ENTRY_X-.07,-14.09),(ENTRY_X,-13.83),(ENTRY_X+.07,-14.09)],.21)
 lead(-12.8,-15.43,-13.37,-15.13,'Compacted return',-1)
 lead(-10.17,-16.71,-9.91,-16.32,'Flared cheek')
 closezoom(x,y,w,h)
 setup();label(27,54,'MATERIAL STUDY      /      Aggregate and compacted lifts are indicative. Joint design, structure, drainage and waterproofing require engineering review.',2.93,'r','left')
 end()

if __name__=='__main__':
 plan()
 roofplan()
 sections()
 elevations()
 details()
 c.save()
