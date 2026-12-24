const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
const PREV=process.argv[2]==='preview',DIR='/tmp/claude-0/s/664244663591/scratchpad/penv';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:1280}});
await p.goto('http://127.0.0.1:8765/video/pen.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
fs.rmSync(DIR,{recursive:true,force:true});fs.mkdirSync(DIR,{recursive:true});
const times=PREV?[2.5,6.5,8.5,12.5,17.5,21.5,25.8,29]:Array.from({length:900},(_,i)=>i/30);let i=0;
for(const t of times){await p.evaluate(t=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t*1000}),t);await p.screenshot({path:`${DIR}/${String(i++).padStart(4,'0')}.jpg`,type:'jpeg',quality:92})}
await b.close();
if(!PREV){const o='/home/user/novamira/drafts/shop-entwurf-2027/video';
execSync(`ffmpeg -y -loglevel error -framerate 30 -i ${DIR}/%04d.jpg -c:v libx264 -profile:v main -pix_fmt yuv420p -crf 27 -preset slow -movflags +faststart -an ${o}/vt.mp4`);execSync(fs.existsSync(o+'/stimme-pen.mp3')?`ffmpeg -y -loglevel error -i ${o}/vt.mp4 -i ${o}/stimme-pen.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 96k -shortest -movflags +faststart ${o}/pen-v1.mp4 && rm ${o}/vt.mp4`:`mv ${o}/vt.mp4 ${o}/pen-v1.mp4`);
execSync(`ffmpeg -y -loglevel error -framerate 30 -i ${DIR}/%04d.jpg -c:v libvpx-vp9 -b:v 0 -crf 38 -row-mt 1 -an ${o}/vt.webm`);execSync(fs.existsSync(o+'/stimme-pen.mp3')?`ffmpeg -y -loglevel error -i ${o}/vt.webm -i ${o}/stimme-pen.mp3 -map 0:v -map 1:a -c:v copy -c:a libopus -b:a 64k -shortest ${o}/pen-v1.webm && rm ${o}/vt.webm`:`mv ${o}/vt.webm ${o}/pen-v1.webm`);
execSync(`cp ${DIR}/0060.jpg ${o}/pen-poster-v1.jpg`)}
console.log('ok')})().catch(e=>{console.error(e.message);process.exit(1)});
