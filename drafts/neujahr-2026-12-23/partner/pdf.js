const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:540,height:900}});
await p.goto('file://'+process.cwd()+'/info-pdf.html');await p.waitForTimeout(1500);const h=await p.evaluate(()=>document.documentElement.scrollHeight);
await p.pdf({path:'Peptrium-Partner-Info-Neujahr-2026.pdf',width:'540px',height:(h+2)+'px',printBackground:true,pageRanges:'1'});await b.close();})();
