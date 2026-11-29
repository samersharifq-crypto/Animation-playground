// contact sheet of stills: node tools/shots.js out.png 1 3.5 8 ...
const { chromium } = require('playwright'); const path = require('path'); const { execFileSync } = require('child_process'); const fs = require('fs');
(async () => {
  const [out, ...ts] = process.argv.slice(2);
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on('console', m => m.type() === 'error' && console.log('ERR', m.text())); pg.on('pageerror', e => console.log('PAGEERR', e.message));
  await pg.goto('file://' + path.join(__dirname, '..', 'index.html') + '?capture');
  await pg.waitForFunction(() => window.__ready, null, { timeout: 60000 });
  const tmp = fs.mkdtempSync('/tmp/shots'); const files = [];
  for (const t of ts) { await pg.evaluate(t => window.__seek(t), +t); await pg.screenshot({ type: 'jpeg' }); await pg.evaluate(t => window.__seek(t), +t);
    const f = path.join(tmp, `${files.length}.jpg`); await pg.screenshot({ path: f, type: 'jpeg', quality: 85 }); files.push(f); }
  await b.close();
  const cols = Math.min(6, files.length), rows = Math.ceil(files.length / cols);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...files.flatMap(f => ['-i', f]), '-filter_complex',
    files.map((_, i) => `[${i}]scale=360:640[s${i}]`).join(';') + ';' + files.map((_, i) => `[s${i}]`).join('') + `xstack=inputs=${files.length}:layout=` +
    files.map((_, i) => `${(i % cols) * 360}_${Math.floor(i / cols) * 640}`).join('|') + (files.length % cols && rows > 1 ? ':fill=black' : ''), '-frames:v', '1', out]);
})();
