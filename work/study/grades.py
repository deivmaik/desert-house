exec(open('beyond.py').read().split('for key,rot,')[0])
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
for k,u,n,limits in [('front',X,-Y,(-32.8,36.1)),('back',-X,Y,(-36.1,32.8)),('left',-Y,-X,(-23.6,25.1)),('right',Y,X,(-25.1,23.6))]:
 grade=[];shade=[]
 for i in range(ceil((limits[1]-limits[0])/.046)):
  x=limits[0]+i*.046+.012
  p=u*x+n*45
  def state(h):
   start=p+Z*h
   b=rock.ray_cast(start,-n)[3] or 1e4
   a=sand.ray_cast(start,-n)[3] or 1e4
   if min(a,b)==1e4:return 0
   return 1 if a<b else 2
  h=-1.24
  while h<9 and state(h)==1:h+=.20
  for j in range(7):
   if state(h-.1/2**j)!=1:h-=.1/2**j
  grade.append((round(x,4),round(h,4)))
 out[k]=grade
 print(k,len(grade),flush=True)
json.dump(out,open('grades.json','w'))
