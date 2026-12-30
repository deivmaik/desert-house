import xml.etree.ElementTree as ET,subprocess
s=subprocess.check_output(['pdftotext','-bbox','release/Desert House - Drawing Set.pdf','-'])
for i,p in enumerate(ET.fromstring(s).iter('{*}page')):pass
for i,p in enumerate(ET.fromstring(s).findall('.//{*}page')):
 arr=[]
 for w in p.findall('.//{*}word'):
  a,b,d,e=[float(w.get(k)) for k in ['xMin','yMin','xMax','yMax']]
  if not w.text:continue
  for x,y,u,v,t in arr:
   if min(u,d)-max(a,x)>1.9 and min(e,v)-max(y,b)>1.9:print(i+1,t,w.text,round(a/2.83),594-round(b/2.83))
  arr.append((a,b,d,e,w.text))
