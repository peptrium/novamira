const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const q=await b.newPage({viewport:{width:540,height:900},deviceScaleFactor:2});await q.goto('file://'+process.cwd()+'/info.html');await q.waitForTimeout(1800);await q.screenshot({path:'Partner-Info-Winter.png',fullPage:true});
await b.close();})();
