// Render scene.html frame by frame and pipe the PNGs into ffmpeg.
// Usage: node tools/render.js <out.mp4> [fps] [--fmt v] [--stills t1,t2,...]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

(async () => {
  const root = path.resolve(__dirname, '..');
  const out = path.resolve(process.argv[2] || 'video_noaudio.mp4');
  const fps = Number(process.argv[3] || 30);
  const stillsArg = process.argv.indexOf('--stills');
  const fmtArg = process.argv.indexOf('--fmt');
  const vert = fmtArg > 0 && process.argv[fmtArg + 1] === 'v';
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: vert ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('page error:', e.message));
  await page.goto('file://' + path.join(root, 'scene.html') + (vert ? '?fmt=v' : ''));
  await page.evaluate(() => window.ready);
  const grab = t => page.evaluate(t => { window.drawFrame(t); return document.getElementById('c').toDataURL('image/png').split(',')[1]; }, t);

  if (stillsArg > 0) {
    const ts = process.argv[stillsArg + 1].split(',').map(Number);
    fs.mkdirSync(out, { recursive: true });
    for (const t of ts) fs.writeFileSync(path.join(out, `t${t.toFixed(2)}.png`), Buffer.from(await grab(t), 'base64'));
    await browser.close();
    return;
  }

  const duration = await page.evaluate(() => DURATION);
  const frames = Math.round(duration * fps);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < frames; i++) {
    const buf = Buffer.from(await grab(i / fps), 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 50 === 0) console.log(`frame ${i}/${frames}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('wrote', out);
})();
