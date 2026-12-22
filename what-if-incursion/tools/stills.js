// usage: node tools/stills.js out_dir t1 t2 ...  (or @k/n = every n-th beat of tools/beats.json); times may be expressions such as "T.dunk+0.1". Checks page errors.
const {chromium}=require('playwright'); const path=require('path'),fs=require('fs');
(async()=>{const [out,...ts]=process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1920,height:1080}}); p.on('pageerror',e=>console.log('ERR',String(e)));
 await p.goto('file://'+path.resolve(process.env.PAGE||'index.html')+'?render'); await p.waitForFunction('window.READY',null,{timeout:20000}).catch(()=>console.log('not ready'));
 let jobs=ts.map((e,i)=>[i,e,e]), mf='beats.json'; if(ts[0][0]==='@'){ const [k,n]=ts[0].slice(1).split('/').map(Number); jobs=JSON.parse(fs.readFileSync('tools/beats.json')).map((b,i)=>[i,b[1],b[0]]).filter(j=>j[0]%n===k); mf=`part${k}.json`; }
 const meta=[]; for(const [i,e,name] of jobs){ const s=Date.now(); const r=await p.evaluate(e=>{const t=eval(e);renderFrame(t);return [t,document.getElementById('c').toDataURL('image/jpeg',.9)];},e); const f=`${out}/${String(i).padStart(2,'0')}.jpg`; fs.writeFileSync(f,Buffer.from(r[1].split(',')[1],'base64')); meta.push({i,name,t:r[0],f}); console.log(e,r[0].toFixed(2),Date.now()-s,'ms'); }
 fs.writeFileSync(`${out}/${mf}`,JSON.stringify(meta)); await b.close();})();
