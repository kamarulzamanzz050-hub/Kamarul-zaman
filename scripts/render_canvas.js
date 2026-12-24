// Render a time-driven canvas page (window.renderFrame(t)) to MP4 or stills.
// usage: node render_canvas.js page.html out.mp4 [--fps 60] [--dur 24]
//        [--from F --to F] renders only that frame range, so chunks can run in parallel and be concatenated
//        node render_canvas.js page.html outdir --stills 1,5.5,14
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const args = process.argv.slice(2);
const page_ = path.resolve(args[0]);
const out = path.resolve(args[1]);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const fps = +opt('--fps', 60), dur = +opt('--dur', 24), stills = opt('--stills', null);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + page_);
  await page.evaluate(() => window.ready);
  const grab = (t, q) => page.evaluate(([t, q]) => { renderFrame(t); return cv.toDataURL('image/jpeg', q); }, [t, q]);
  if (stills) {
    fs.mkdirSync(out, { recursive: true });
    for (const t of stills.split(',').map(Number)) {
      const d = await grab(t, 0.9);
      fs.writeFileSync(path.join(out, `t_${t.toFixed(2)}.jpg`), Buffer.from(d.split(',')[1], 'base64'));
    }
  } else {
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const total = +opt('--to', Math.round(fps * dur));
    for (let f = +opt('--from', 0); f < total; f++) {
      const d = await grab(f / fps, 0.95);
      if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 120 === 0) console.log(`frame ${f}/${total}`);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
