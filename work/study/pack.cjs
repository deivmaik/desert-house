const fs=require('fs'),esbuild=require('esbuild'),read=p=>fs.readFileSync(p,'utf8');
let source=esbuild.buildSync({entryPoints:['tour.js'],bundle:true,format:'iife',minify:true,write:false,loader:{'.glsl':'text'}}).outputFiles[0].text
let page=read('page.html').replace('/* LICENSE */','/* '+read('node_modules/three/LICENSE')+' */').replace('SURVEY_DATA',read('survey.json')).replace('BUNDLED_JS',()=>source.replace(/<\/script/gi,'<\\/script')).replace('GLB_BYTES',fs.readFileSync('release/Desert House - Study.glb').toString('base64'))
fs.writeFileSync('release/Desert House - Study.html',page)
