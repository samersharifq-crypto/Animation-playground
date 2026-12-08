// Renders the film frame by frame at 30 fps, writes narration-timing.srt, builds the soundtrack from the
// film's cues and muxes the MP4. When narration.mp3 sits next to index.html it is mixed in as the voice-over.
// usage: node knuckle-crack/tools/record.js   (needs Playwright, ffmpeg, python3 + numpy)
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..'), fps = 30;
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 600, height: 1100 } });
  await pg.goto('file://' + path.join(dir, 'index.html') + '?capture', { waitUntil: 'commit' });
  await pg.waitForFunction(() => window.__ready, null, { timeout: 60000 });
  const total = await pg.evaluate(() => window.__TOTAL);
  const C = await pg.evaluate(() => window.__CUES);
  const cues = path.join(dir, '.cues.json'); fs.writeFileSync(cues, JSON.stringify(C));
  const ts = t => { const ms = Math.round(t * 1000), h = ms / 3600000 | 0, m = ms / 60000 % 60 | 0, s = ms / 1000 % 60 | 0;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')},${String(ms % 1000).padStart(3, '0')}`; };
  fs.writeFileSync(path.join(dir, 'narration-timing.srt'), C.lines.map((l, i) => `${i + 1}\n${ts(l.start)} --> ${ts(l.end)}\n${l.text}\n`).join('\n'));
  const silent = path.join(dir, '.video-silent.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(total * fps);
  for (let i = 0; i < n; i++) {
    const url = await pg.evaluate(t => window.__frame(t), i / fps);
    if (!ff.stdin.write(Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log(`frame ${i}/${n}`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  const wav = path.join(dir, '.sound.wav');
  execFileSync('python3', [path.join(__dirname, 'sound.py'), cues, wav], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '160k', path.join(dir, 'soundtrack.m4a')]);
  const voice = path.join(dir, 'narration.mp3'), audio = path.join(dir, '.audio.wav');
  if (fs.existsSync(voice)) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-i', voice, '-filter_complex',
    '[0]volume=0.6[m];[1]volume=1.3[v];[m][v]amix=inputs=2:duration=first:normalize=0', audio]);
  else fs.copyFileSync(wav, audio);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-i', audio, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
    '-shortest', '-movflags', '+faststart', path.join(dir, 'knuckle-crack.mp4')]);
  for (const f of [silent, wav, audio, cues]) fs.unlinkSync(f);
  console.log('done');
})();
