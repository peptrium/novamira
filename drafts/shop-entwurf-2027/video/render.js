const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
const PREV=process.argv[2]==='preview',DIR='/tmp/claude-0/s/664244663591/scratchpad/film';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:960}});
await p.goto('http://127.0.0.1:8765/video/film.html',{waitUntil:'networkidle'});await p.waitForTimeout(600);
fs.rmSync(DIR,{recursive:true,force:true});fs.mkdirSync(DIR,{recursive:true});
const times=PREV?[1,2.5,4.2,5.2,7,8.5]:Array.from({length:270},(_,i)=>i/30);let i=0;
for(const t of times){await p.evaluate(t=>document.getAnimations().forEach(a=>{a.pause();const d=a.effect.getTiming().duration;const dl=a.effect.getTiming().delay||0;a.currentTime=t*1000}),t);await p.screenshot({path:`${DIR}/${String(i++).padStart(4,'0')}.jpg`,type:'jpeg',quality:93})}
await b.close();
if(!PREV){const o='/home/user/novamira/drafts/shop-entwurf-2027/video';execSync(`ffmpeg -y -loglevel error -framerate 30 -i ${DIR}/%04d.jpg -c:v libx264 -profile:v main -pix_fmt yuv420p -crf 26 -preset slow -movflags +faststart -an ${o}/hero-film2.mp4`);execSync(`cp ${DIR}/0030.jpg ${o}/hero-poster2.jpg`)}
console.log('ok')})().catch(e=>{console.error(e.message);process.exit(1)});
