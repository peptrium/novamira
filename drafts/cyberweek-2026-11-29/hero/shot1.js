const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:700},deviceScaleFactor:3});
await p.goto('file://'+process.cwd()+'/letzte2.html');await p.waitForTimeout(1500);
const h=await p.evaluate(()=>document.querySelector('.m').offsetHeight);await p.screenshot({path:'letzte2.png',clip:{x:0,y:0,width:390,height:h}});await b.close();})();
