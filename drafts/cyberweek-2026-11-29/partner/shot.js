const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:360,height:640},deviceScaleFactor:3});
for(const f of ['Story-1-Frueher-Zugang','Story-2-Jetzt-live','Story-3-Pens','Story-4-Nikolaus']){await p.goto('file://'+process.cwd()+'/'+f+'.html');await p.waitForTimeout(1500);await p.screenshot({path:f+'.png'});}
const q=await b.newPage({viewport:{width:540,height:900},deviceScaleFactor:2});await q.goto('file://'+process.cwd()+'/info.html');await q.waitForTimeout(1500);await q.screenshot({path:'Partner-Info-Cyber-Week.png',fullPage:true});
await b.close();})();
