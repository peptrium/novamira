const {chromium}=require('playwright');
const u=new URL(process.env.https_proxy||process.env.HTTPS_PROXY);
(async()=>{const b=await chromium.launch({proxy:{server:u.protocol+'//'+u.host,username:decodeURIComponent(u.username),password:decodeURIComponent(u.password)}});
const p=await b.newPage({viewport:{width:390,height:800},deviceScaleFactor:2});
for(const k of process.argv.slice(2)){await p.goto('file://'+process.cwd()+'/'+k+'.html');await p.waitForTimeout(1500);await p.screenshot({path:'entwurf-'+k+'.png',fullPage:true});console.log(k);}
await b.close();})();
