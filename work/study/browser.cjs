const {chromium}=require('playwright-core'),path=require('path'),fs=require('fs')
;(async()=>{
let browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-webgl','--enable-unsafe-swiftshader','--allow-file-access-from-files']})
try{
let page=await browser.newPage({viewport:{width:1280,height:804}})
page.on('pageerror',e=>console.log('Error',e));page.on('console',e=>console.log(e.type(),e.text().slice(0,2000)))
page.on('request',req=>{if(/^https?:/.test(req.url()))console.log('External',req.url())})
await page.goto('file://'+path.resolve('release/Desert House - Study.html'))
await page.waitForFunction(()=>document.querySelector('#veil').textContent==='',null,{timeout:25000})
const wait=ms=>page.waitForTimeout(ms)
async function shot(name){
 await wait(650)
 console.log(name,await page.locator('#time').innerText(),await page.locator('#az').innerText())
 await page.screenshot({path:name+'.png',timeout:15000})
}
const click=async(i,name)=>{await page.locator('button').nth(i).click();await wait(340);await shot(name)}
const slider=async f=>{let b=await page.locator('#slider').boundingBox();await page.mouse.move(b.x+f*b.width,b.y+b.height/2);await page.mouse.down();await page.mouse.move(b.x+(f+.002)*b.width,b.y+b.height/2,{steps:2});await page.mouse.up()}
await shot('start');await click(0,'outer');await page.mouse.move(640,362);await page.mouse.wheel(0,-510);await shot('closer')
await page.mouse.dblclick(624,345);await shot('focus')
await click(1,'entry');await click(2,'cut');await click(3,'section');await click(7,'blade');await click(6,'noon')
await slider(.556);await shot('later')
await click(4,'patio');await click(5,'living')
await page.mouse.move(600,300);await page.mouse.down();await page.mouse.move(720,350,{steps:6});await page.mouse.up();await page.mouse.wheel(0,-95);await page.keyboard.press('w');await shot('walk')
await click(0,'day');await slider(0);await shot('dawn');await slider(.998);await shot('dusk')
await page.setViewportSize({width:390,height:820});await click(0,'narrow');await click(6,'phone')
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)})
