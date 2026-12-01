// Render frames [a,b) at 60 fps (each = 2 blended sub-frames, shutter 0.6) -> near-lossless chunk
// Usage (run from the project root): node tools/render.js <a> <b> <out.mkv>
// Exits non-zero if ffmpeg fails to start, dies, or exits non-zero, or if rendering throws.
const {chromium}=require('playwright'); const path=require('path'); const {spawn}=require('child_process');
(async()=>{const [a,b,out]=[+process.argv[2],+process.argv[3],process.argv[4]];
 if(!Number.isInteger(a)||!Number.isInteger(b)||a<0||b<=a||!out){
   console.error('usage: node tools/render.js <a> <b> <out.mkv>   (integers, 0 <= a < b)'); process.exit(2); }
 let br=null, ffErr=null;
 try{
 const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','60','-c:v','png','-i','-','-c:v','libx264','-preset','veryfast','-crf','6','-pix_fmt','yuv444p',out],{stdio:['pipe','inherit','inherit']});
 const closed=new Promise(r=>ff.on('close',code=>r(code)));          // resolves with ffmpeg's exit code
 ff.on('error',e=>{ffErr=e;});                                         // e.g. ffmpeg not installed
 ff.stdin.on('error',e=>{ffErr=ffErr||e;});                            // e.g. EPIPE when ffmpeg died
 br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await br.newPage({viewport:{width:1920,height:1080}}); p.on('pageerror',e=>console.error('ERR',e));
 await p.goto('file://'+path.resolve('index.html')+'?render'); await p.waitForFunction('window.READY',null,{timeout:120000});
 const el=p.locator('#c'); const t0=Date.now();
 for(let f=a;f<b;f++){ if(ffErr) throw ffErr;
   await p.evaluate(t=>renderFrame(t),f/60); const buf=await el.screenshot({type:'png'});
   if(!ff.stdin.write(buf)) await Promise.race([new Promise(r=>ff.stdin.once('drain',r)),closed]);   // don't wait forever if ffmpeg died
   if((f-a)%60===0) console.log(`[${a}-${b}] frame ${f} ${((Date.now()-t0)/1000/(f-a+1)).toFixed(2)}s/frame`); }
 if(ffErr) throw ffErr;
 ff.stdin.end(); const code=await closed;
 if(code!==0) throw new Error(`ffmpeg exited with code ${code}`);
 console.log(`[${a}-${b}] done`);
 }catch(e){ console.error('render failed:',e&&e.message||e); process.exitCode=1; }
 finally{ if(br) await br.close().catch(()=>{}); }})();
