const {chromium}=require('playwright-core'),path=require('path')
;(async()=>{
let b=await chromium.launch({channel:'chrome',headless:true,args:['--enable-webgl','--enable-unsafe-swiftshader']})
try{
let p=await b.newPage({viewport:{width:1360,height:960}})
let rev=process.argv[2]||'v1'
await p.route(/desert-house\.glb(\?.*)?$/i,route=>{console.log('substituting locally');return route.fulfill({path:path.resolve(rev==='v1'?'release/Desert House.glb':'release/Desert House - Study.glb'),contentType:'model/gltf-binary',headers:{'Access-Control-Allow-Origin':'*'}})})
await p.goto('https://grid.sc/qmmpk6/desert-house',{waitUntil:'domcontentloaded'})
await p.waitForTimeout(3600)
await p.getByText('3D',{exact:true}).first().click({timeout:4000})
await p.locator('canvas').first().waitFor({timeout:19000}).catch(()=>{});await p.waitForTimeout(2500)
console.log((await p.locator('body').innerText()).slice(0,460))
console.log(await p.locator('canvas').count())
await p.screenshot({path:rev+'-grid.png'})
await p.mouse.move(520,360);for(let i=0;i<9;i++)await p.mouse.wheel(0,-401);await p.waitForTimeout(1450)
await p.screenshot({path:rev+'-zoom.png'})
}finally{await b.close()}})()
