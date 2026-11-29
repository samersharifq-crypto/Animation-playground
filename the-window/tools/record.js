// Renders the film frame by frame at 24 fps, builds the foley track from the film's cues and muxes a phone-safe MP4.
// It also writes narration-timing.srt; put a recorded voice-over at narration.mp3 and it is mixed on top.
// usage: node the-window/tools/record.js   (needs Playwright, ffmpeg, python3 + numpy)
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..'), fps = 24;
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.goto('file://' + path.join(dir, 'index.html') + '?capture');
  await pg.waitForFunction(() => window.__ready, null, { timeout: 60000 });
  const total = await pg.evaluate(() => window.__TOTAL), C = await pg.evaluate(() => window.__CUES);
  const cues = path.join(dir, '.cues.json'); fs.writeFileSync(cues, JSON.stringify(C));
  const ts = t => { const ms = Math.round(t * 1000), p = (v, n = 2) => String(v).padStart(n, '0');
    return `${p(ms / 3600000 | 0)}:${p(ms / 60000 % 60 | 0)}:${p(ms / 1000 % 60 | 0)},${p(ms % 1000, 3)}`; };
  fs.writeFileSync(path.join(dir, 'narration-timing.srt'), C.lines.map((l, i) => `${i + 1}\n${ts(l.start)} --> ${ts(l.end)}\n${l.text}\n`).join('\n'));
  const silent = path.join(dir, '.video-silent.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264',
    '-profile:v', 'main', '-level', '4.0', '-preset', 'slow', '-crf', '29', '-pix_fmt', 'yuv420p', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (const w of [0, 1, 2]) { await pg.evaluate(t => window.__seek(t), w); await pg.screenshot({ type: 'jpeg' }); }
  const n = Math.ceil(total * fps);
  for (let i = 0; i < n; i++) {
    await pg.evaluate(t => window.__seek(t), i / fps);
    const buf = await pg.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 120 === 0) console.log(`frame ${i}/${n}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  const wav = path.join(dir, '.sound.wav'), audio = path.join(dir, '.audio.wav'), voice = path.join(dir, 'narration.mp3');
  execFileSync('python3', [path.join(__dirname, 'sound.py'), cues, wav], { stdio: 'inherit' });
  if (fs.existsSync(voice)) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-i', voice, '-filter_complex',
    '[0]volume=0.7[m];[1]volume=1.3[v];[m][v]amix=inputs=2:duration=first:normalize=0', audio]);
  else fs.copyFileSync(wav, audio);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-i', audio, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ac', '2', '-ar', '44100',
    '-shortest', '-movflags', '+faststart', path.join(dir, 'the-window.mp4')]);
  for (const f of [silent, wav, audio, cues]) fs.unlinkSync(f);
  console.log('done');
})();
