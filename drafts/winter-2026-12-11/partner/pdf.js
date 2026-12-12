const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:540,height:900}});
await p.goto('file://'+process.cwd()+'/info.html');await p.addStyleTag({content:'.ice,.gold{background:none!important;-webkit-background-clip:border-box!important;background-clip:border-box!important;-webkit-text-fill-color:currentColor!important}.ice{color:#BFD6FF!important}.gold{color:#F2D08A!important}'});await p.waitForTimeout(1800);
const h=await p.evaluate(()=>document.body.scrollHeight);
await p.pdf({path:'Peptrium-Partner-Info-Winter-2026.pdf',width:'540px',height:(h+2)+'px',printBackground:true,pageRanges:'1'});await b.close();})();
