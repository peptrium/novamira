const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:800},deviceScaleFactor:2});
for(const k of process.argv.slice(2)){await p.goto('file://'+process.cwd()+'/m-'+k+'.html');await p.waitForTimeout(900);await p.screenshot({path:'Mail-'+k+'.png',fullPage:true});}
await b.close();})();
