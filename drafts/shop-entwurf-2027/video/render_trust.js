const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
const PREV=process.argv[2]==='preview',DIR='/tmp/claude-0/s/664244663591/scratchpad/trust';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:1280}});
await p.goto('http://127.0.0.1:8765/video/trust.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
fs.rmSync(DIR,{recursive:true,force:true});fs.mkdirSync(DIR,{recursive:true});
const times=PREV?[2,5,7,9.5,13,14,16.5,19]:Array.from({length:600},(_,i)=>i/30);let i=0;
for(const t of times){await p.evaluate(t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000}),t);await p.screenshot({path:`${DIR}/${String(i++).padStart(4,'0')}.jpg`,type:'jpeg',quality:92})}
await b.close();
if(!PREV){const o='/home/user/novamira/drafts/shop-entwurf-2027/video';
execSync(`ffmpeg -y -loglevel error -framerate 30 -i ${DIR}/%04d.jpg -c:v libx264 -profile:v main -pix_fmt yuv420p -crf 27 -preset slow -movflags +faststart -an ${o}/vertrauen-v1.mp4`);
execSync(`ffmpeg -y -loglevel error -framerate 30 -i ${DIR}/%04d.jpg -c:v libvpx-vp9 -b:v 0 -crf 38 -row-mt 1 -an ${o}/vertrauen-v1.webm`);
execSync(`cp ${DIR}/0050.jpg ${o}/vertrauen-poster-v1.jpg`)}
console.log('ok')})().catch(e=>{console.error(e.message);process.exit(1)});
