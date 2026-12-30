"""Verify artifacts directly from one Git revision. No network or uploads."""
import base64, hashlib, json, os, re, subprocess, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2])
def git(*a):
 return subprocess.check_output(['git',*a])
rev=git('rev-parse',sys.argv[1] if len(sys.argv)>1 else 'HEAD').decode().strip()
inputs={'cover.png':'outputs/Desert House - Study.png',
        'index.html':'outputs/Desert House - Study.html',
        'desert-house.glb':'outputs/Desert House - Study.glb',
        'desert-house-drawings.pdf':'outputs/Desert House - Drawing Set.pdf'}
records=[]
out=Path('work/study/snapshot')/rev
out.mkdir(exist_ok=True,parents=True)
for path,name in inputs.items():
 data=git('show',rev+':'+name)
 assert data==Path(name).read_bytes(),name+' differs from Git'
 digest=hashlib.sha256(data).hexdigest()
 records.append({'git_path':name,'path':path,'size':len(data),'sha256':digest})
 (out/path).write_bytes(data)
page=(out/'index.html').read_bytes()
assert base64.b64decode(re.search(rb'glb="([^"]+)"',page)[1],validate=True)==(out/'desert-house.glb').read_bytes()
manifest={'git_revision':rev,'files':records,'embedded_model_identical':True}
print(json.dumps(manifest,indent=2))
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
