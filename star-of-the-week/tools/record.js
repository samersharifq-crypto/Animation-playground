// Renders the film frame by frame (12 fps stop-motion, written out at 24 fps), builds the foley track
// from the film's cues, writes narration-timing.srt and muxes the MP4.
// When narration.mp3 sits next to index.html it is mixed in as the voice-over.
//
// usage: node star-of-the-week/tools/record.js                 full render
//        node star-of-the-week/tools/record.js --stills 1,9.5   PNG stills at those seconds (in .stills/)
// needs Playwright, ffmpeg, python3 + numpy
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..'), fps = 12;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.json': 'application/json' };

// WebGL can't use images loaded over file://, so the page is served locally
function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
      fs.createReadStream(p).pipe(rsp);
    }).listen(0, () => res(srv));
  });
}

(async () => {
  const srv = await serve();
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('page:', m.text()); });
  pg.on('pageerror', e => console.log('page error:', e.message));
  await pg.goto(`http://localhost:${srv.address().port}/index.html?capture`);
  await pg.waitForFunction(() => window.__ready, null, { timeout: 180000 });
  const total = await pg.evaluate(() => window.__TOTAL);

  const si = process.argv.indexOf('--stills');
  if (si > 0) {
    const out = path.join(dir, '.stills'); fs.mkdirSync(out, { recursive: true });
    for (const s of process.argv[si + 1].split(',').map(Number)) {
      await pg.evaluate(t => window.__seek(t), s);
      await pg.screenshot({ path: path.join(out, `${s.toFixed(2)}.png`) });
      console.log('still', s);
    }
    await b.close(); srv.close(); return;
  }

  const C = await pg.evaluate(() => window.__CUES);
  const cues = path.join(dir, '.cues.json'); fs.writeFileSync(cues, JSON.stringify(C));
  const ts = t => { const ms = Math.round(t * 1000), h = ms / 3600000 | 0, m = ms / 60000 % 60 | 0, s = ms / 1000 % 60 | 0;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')},${String(ms % 1000).padStart(3, '0')}`; };
  fs.writeFileSync(path.join(dir, 'narration-timing.srt'),
    C.lines.map((l, i) => `${i + 1}\n${ts(l.start)} --> ${ts(l.end)}\n${l.text}\n`).join('\n'));

  const silent = path.join(dir, '.video-silent.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-r', '24', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (const w of [0, 0.1]) { await pg.evaluate(t => window.__seek(t), w); await pg.screenshot({ type: 'jpeg' }); }
  const n = Math.round(total * fps), from = Number(process.env.FROM || 0);
  for (let i = from; i < n; i++) {
    await pg.evaluate(t => window.__seek(t), i / fps);
    const buf = await pg.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`frame ${i}/${n}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); srv.close();

  const wav = path.join(dir, '.sound.wav');
  execFileSync('python3', [path.join(__dirname, 'sound.py'), cues, wav, String(total)], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '160k', path.join(dir, 'soundtrack.m4a')]);
  const voice = path.join(dir, 'narration.mp3'), audio = path.join(dir, '.audio.wav');
  if (fs.existsSync(voice)) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-i', voice, '-filter_complex',
    '[0]volume=0.7[m];[1]volume=1.3[v];[m][v]amix=inputs=2:duration=first:normalize=0', audio]);
  else fs.copyFileSync(wav, audio);
  // phone-safe: main profile, stereo 44.1 kHz
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-i', audio, '-c:v', 'libx264', '-profile:v', 'main', '-level', '4.0',
    '-preset', 'slow', '-b:v', '1050k', '-maxrate', '1500k', '-bufsize', '3000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ac', '2', '-ar', '44100',
    '-shortest', '-movflags', '+faststart', path.join(dir, 'star-of-the-week.mp4')]);
  for (const f of [silent, wav, audio, cues]) fs.unlinkSync(f);
  console.log('done');
})();
