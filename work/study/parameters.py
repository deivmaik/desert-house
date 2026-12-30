from math import *
from datetime import date
DAY=date(2026,6,24)
LAT=24
LENGTH,HEIGHT,WIDTH=60,14,32
START=-26
F=-.82
COURT,WALK,SOFFIT=8,2,3.55
POOL=4.75
DOME_X,R,RISE,EYE=-16.1,6.35,10,1.5
CRACK,HCRACK=1.2,12
SLOT,SLOT_HEIGHT=.64,2.85
BEARING=radians(-67)
ENTRY_X=-12.2
LATERAL=5.9
END=START+LENGTH
SEED=2491
def declination():
 t=(date.toordinal(DAY)-date(2000,1,1).toordinal())/36525
 l=(280.46646+t*(36000.76983+t*.0003032))%360
 m=radians(357.52911+t*(35999.05029-.0001537*t))
 c=sin(m)*(1.914602-t*(.004817+.000014*t))+sin(2*m)*(.019993-.000101*t)+sin(3*m)*.000289
 w=radians(125.04-1934.136*t)
 return asin(sin(radians(23.439291-.013004*t+.00256*cos(w)))*sin(radians(l+c-.00569-.00478*sin(w))))
dec=declination()
lat=radians(LAT)
H=acos((sin(radians(-.833))-sin(lat)*sin(dec))/(cos(lat)*cos(dec)))
def enu(h):
 return (-cos(dec)*sin(h),cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(h),sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(h))
a,b,_=enu(H)
AZ=atan2(a,b)%(2*pi)
ROT=atan2(b,a)-BEARING
def sun(t):
 a,b,c=enu(radians(15*(t-12)))
 return a*cos(ROT)+b*sin(ROT),-a*sin(ROT)+b*cos(ROT),c
noon=sun(12)
HALF=degrees(H)/15
def roof(x,y):
 u=(x-START-1.6)/(LENGTH-2)
 return HEIGHT*(1-.228*u-.805*u*u)-.029*(y+WIDTH/2)*(1-u)
if __name__=='__main__': print(degrees(dec),degrees(AZ),HALF,degrees(ROT),noon,roof(-12,-15),roof(-16,0),sun(18.5))
