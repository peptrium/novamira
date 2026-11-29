const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:360,height:640},deviceScaleFactor:3});
for(const f of ['TikTok-1-Teaser','TikTok-2-Frueher-Zugang','TikTok-3-Jetzt-live','TikTok-4-Pens','TikTok-5-Nikolaus']){await p.goto('file://'+process.cwd()+'/'+f+'.html');await p.waitForTimeout(1500);await p.screenshot({path:f+'.png'});}
await b.close();})();
