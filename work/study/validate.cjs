const b=require('fs').readFileSync('release/Desert House - Study.glb');
require('gltf-validator').validateBytes(b,{maxIssues:12}).then(r=>{console.log(JSON.stringify(r.issues,null,1));console.log(r.info.totalTriangleCount)});
