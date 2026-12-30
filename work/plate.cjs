const {chromium}=require('playwright-core')
;(async()=>{let b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:3080,height:1840}})
await p.goto('file://'+process.cwd()+'/plate.svg');await p.screenshot({path:'plan.png'});await b.close()})()
