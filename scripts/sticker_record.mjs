// Draws a Sticker List carousel (sticker_slides.html, docs/carousel-format-sticker-list.md) with headless Chrome:
// every slide as a still NN.png, and with --video also a 4 second looping NN.mp4 (1080 x 1350, 30 fps, H.264).
// The page moves its stickers with window.setT(seconds), so every frame is exact (no screen recording).
//
//   node sticker_record.mjs DECK.json OUT_DIR [--video]
//
// Prints one JSON line at the end: {"slides": N, "problems": [...]} (text that does not fit, a picture that did not load).
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const FPS = 30, LOOP = 4;
const [deckPath, outDir, ...rest] = process.argv.slice(2);
const video = rest.includes('--video');
const deck = JSON.parse(fs.readFileSync(deckPath, 'utf8'));
const total = 2 + deck.copy.items.length + 1;
fs.mkdirSync(outDir, { recursive: true });

const port = 9300 + Math.floor(Math.random() * 600);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'sticker-rec-'));
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`,
  '--hide-scrollbars', '--no-first-run', '--allow-file-access-from-files', 'about:blank'], { stdio: 'ignore' });

async function target() {
  for (let i = 0; i < 80; i++) {
    try { const l = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const p = l.find(t => t.type === 'page'); if (p) return p.webSocketDebuggerUrl; } catch {}
    await new Promise(r => setTimeout(r, 200));
  }
  throw new Error('Chrome did not start');
}
const problems = [];
try {
  const ws = new WebSocket(await target());
  await new Promise(r => ws.addEventListener('open', r, { once: true }));
  let id = 0; const wait = new Map();
  ws.addEventListener('message', ev => { const m = JSON.parse(ev.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); } });
  const cdp = (method, params = {}) => new Promise(res => { const n = ++id; wait.set(n, res); ws.send(JSON.stringify({ id: n, method, params })); });
  const evaluate = async expr => (await cdp('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value;
  await cdp('Emulation.setDeviceMetricsOverride', { width: 1080, height: 1350, deviceScaleFactor: 1, mobile: false });
  const shot = async () => Buffer.from((await cdp('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: 1080, height: 1350, scale: 1 } })).result.data, 'base64');
  await cdp('Page.navigate', { url: 'file://' + path.join(HERE, process.env.STICKER_TEMPLATE || 'sticker_slides.html') });
  for (let i = 0; i < 100 && (await evaluate('document.title')) !== 'ready'; i++) await new Promise(r => setTimeout(r, 100));
  for (let n = 1; n <= total; n++) {
    if (process.env.STICKER_ONLY && !process.env.STICKER_ONLY.split(',').includes(String(n))) continue;   // redraw some slides only, e.g. STICKER_ONLY=1
    const nn = String(n).padStart(2, '0');
    const found = await evaluate(`window.PROBLEMS = []; build(${JSON.stringify(deck)}, ${n})`);
    (found || []).forEach(p => problems.push(p));
    if (process.env.STICKER_PROBE) console.error(`slide ${n}: ` + JSON.stringify(await evaluate(process.env.STICKER_PROBE)));   // a check of the layout while designing
    fs.writeFileSync(path.join(outDir, `${nn}.png`), await shot());
    if (!video) continue;
    const out = path.join(outDir, `${nn}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', out], { stdio: ['pipe', 'ignore', 'inherit'] });
    for (let f = 0; f < FPS * LOOP; f++) {
      await evaluate(`setT(${f / FPS})`);
      const buf = await shot();
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    const code = await new Promise(r => ff.on('close', r));
    if (code) problems.push(`slide ${n}: the MP4 was not written (ffmpeg ${code})`);
  }
  ws.close();
} finally {
  await new Promise(r => { chrome.on('exit', r); chrome.kill(); });
  fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
console.log(JSON.stringify({ slides: total, problems }));
