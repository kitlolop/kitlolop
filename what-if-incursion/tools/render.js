// usage: node tools/render.js <fps> [out_dir=build/frames]
// Renders the 60 s film as 1-second chunks (each frame = 2 blended sub-frames, shutter 0.6), 4 browsers in parallel.
// Finished chunks are kept, so an interrupted run resumes; delete out_dir after changing the animation.
const {chromium}=require('playwright'); const path=require('path'),fs=require('fs'); const {spawn}=require('child_process');
const fps=+process.argv[2]||60, out=process.argv[3]||'build/frames', END=60; fs.mkdirSync(out,{recursive:true});
const todo=[...Array(END).keys()].filter(s=>!fs.existsSync(`${out}/s${String(s).padStart(2,'0')}.mkv`));
let errors=0; const t0=Date.now();
async function worker(){
  const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p=await br.newPage({viewport:{width:1920,height:1080}}); p.on('pageerror',e=>{errors++;console.error('ERR',String(e));});
  await p.goto('file://'+path.resolve(process.env.PAGE||'index.html')+'?render'); await p.waitForFunction('window.READY',null,{timeout:120000});
  while(todo.length){ const s=todo.shift(), f=`${out}/s${String(s).padStart(2,'0')}`, a=Date.now();
    const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','6','-pix_fmt','yuv444p',f+'.part.mkv'],{stdio:['pipe','inherit','inherit']});
    for(let i=0;i<fps;i++){ const d=await p.evaluate(t=>{renderFrame(t);return document.getElementById('c').toDataURL('image/jpeg',.98);},s+i/fps);
      if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64'))) await new Promise(r=>ff.stdin.once('drain',r)); }
    ff.stdin.end(); const code=await new Promise(r=>ff.on('close',r)); if(code){errors++;console.error('ffmpeg failed',s);continue;}
    fs.renameSync(f+'.part.mkv',f+'.mkv'); console.log(`second ${s}: ${((Date.now()-a)/1000/fps).toFixed(2)} s/frame, ${todo.length} left, ${((Date.now()-t0)/1000).toFixed(0)} s`); }
  await br.close(); }
Promise.all([0,1,2,3].map(worker)).then(()=>{console.log('done, errors:',errors);process.exit(errors?1:0);});
