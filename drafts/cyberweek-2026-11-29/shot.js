const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:800},deviceScaleFactor:2});
for(const k of ['frueh','live','nachkauf','erinnerung','nikolaus']){await p.goto('file://'+process.cwd()+'/m-'+k+'.html');await p.waitForTimeout(800);await p.screenshot({path:'entwurf-'+k+'.png',fullPage:true});}
await b.close();})();
