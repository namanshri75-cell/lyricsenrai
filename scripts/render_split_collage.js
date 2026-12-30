#!/usr/bin/env node
// ============================================================================
// MODE C — SPLIT-SCREEN 1080x1920 ASCII + 3D VS CODE COLLAGE RENDERER
// Renders bottom 3D VS Code half via multi-worker headless Chromium (with frame
// resume support) and vstacks it below the 1080x960 ASCII fireworks top half.
//
// Usage:
//   node scripts/render_split_collage.js --root . --fw-dir ./ascii_fw_frames --audio ./assets/edit.wav --output ./collage_1080x1920.mp4 --fps 30 --workers 3
// ============================================================================

import fs from 'node:fs/promises';
import fsSync from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i++) {
    if (argv[i].startsWith('--')) {
      const k = argv[i].slice(2);
      const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : 'true';
      args[k] = v;
    }
  }
  return args;
}

const args = parseArgs(process.argv.slice(2));
const ROOT = path.resolve(args.root || process.cwd());
const FW_DIR = path.resolve(args['fw-dir'] || path.join(ROOT, 'ascii_fw_frames'));
const CODE_DIR = path.resolve(args['code-dir'] || path.join(ROOT, 'code_frames'));
const AUDIO_WAV = path.resolve(args.audio || path.join(ROOT, 'assets/edit.wav'));
const OUTPUT_MP4 = path.resolve(args.output || path.join(ROOT, 'collage_1080x1920.mp4'));
const FPS = Number(args.fps || 30);
const WORKERS = Number(args.workers || 3);
const RENDER_W = Number(args.width || 540);
const RENDER_H = Number(args.height || 480);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.ttf': 'font/ttf',
};

async function loadPlaywright() {
  for (const pkg of ['playwright', 'playwright-core']) {
    try { return await import(pkg); } catch {}
  }
  const npmCmd = process.platform === 'win32' ? 'npm.cmd' : 'npm';
  const npmRoot = spawnSync(npmCmd, ['root', '-g'], { encoding: 'utf8', windowsHide: true });
  if (npmRoot.status === 0) {
    for (const pkg of ['playwright', 'playwright-core']) {
      const candidate = path.join(npmRoot.stdout.trim(), pkg, 'index.js');
      if (fsSync.existsSync(candidate)) return import(pathToFileURL(candidate).href);
    }
  }
  throw new Error('Playwright not found. Install playwright-core or playwright.');
}

const { chromium } = await loadPlaywright();
await fs.mkdir(CODE_DIR, { recursive: true });
await fs.mkdir(path.dirname(OUTPUT_MP4), { recursive: true });

// Determine total frames from FW_DIR
const fwFiles = (await fs.readdir(FW_DIR)).filter((f) => /^fw_\d+\.png$/.test(f)).sort();
const TOTAL_FRAMES = Number(args.frames || fwFiles.length);
if (!TOTAL_FRAMES) throw new Error('No fw_%05d.png frames found in ' + FW_DIR);

const missing = [];
for (let f = 0; f < TOTAL_FRAMES; f++) {
  const p = path.join(CODE_DIR, `code_${String(f).padStart(5, '0')}.png`);
  try {
    const st = await fs.stat(p);
    if (st.size < 1024) missing.push(f);
  } catch {
    missing.push(f);
  }
}
console.log(`Collage render: ${TOTAL_FRAMES - missing.length} cached, ${missing.length} remaining across ${WORKERS} workers`);

let completed = 0;
const tStart = performance.now();

async function runWorker(frameList) {
  if (!frameList.length) return;
  const browser = await chromium.launch({
    headless: true,
    executablePath: process.env.CHROME || undefined,
    args: ['--enable-webgl', '--ignore-gpu-blocklist', '--use-gl=angle', '--use-angle=swiftshader-webgl', '--enable-unsafe-swiftshader'],
  });
  try {
    const context = await browser.newContext({ viewport: { width: RENDER_W, height: RENDER_H }, deviceScaleFactor: 1 });
    await context.route('https://lyricsenrai.local/**', async (route) => {
      const u = new URL(route.request().url());
      const rel = u.pathname === '/' ? 'index.html' : u.pathname.replace(/^\/+/, '');
      try {
        const body = await fs.readFile(path.join(ROOT, rel));
        await route.fulfill({ status: 200, contentType: MIME[path.extname(rel)] || 'application/octet-stream', body });
      } catch {
        await route.fulfill({ status: 404, body: 'Not Found' });
      }
    });
    const page = await context.newPage();
    await page.goto('https://lyricsenrai.local/?capture=1', { waitUntil: 'networkidle', timeout: 30000 });
    await page.waitForFunction(() => window.webContentStudio?.ready === true, null, { timeout: 20000 });
    await page.evaluate((cfg) => window.webContentStudio.reset(cfg), { capture: true, width: RENDER_W, height: RENDER_H, fps: FPS });

    for (const f of frameList) {
      const b64 = await page.evaluate((sec) => {
        const d = window.__seek(sec);
        if (!d?.finite) throw new Error('Non-finite at ' + sec);
        return document.getElementById('stage').toDataURL('image/png').split(',')[1];
      }, f / FPS);
      await fs.writeFile(path.join(CODE_DIR, `code_${String(f).padStart(5, '0')}.png`), Buffer.from(b64, 'base64'));
      completed++;
      if (completed % 100 === 0 || completed === missing.length) {
        const el = (performance.now() - tStart) / 1000;
        console.log(`Code half: ${completed}/${missing.length} | ${el.toFixed(1)}s | ${(completed / el).toFixed(2)} fps`);
      }
    }
  } finally {
    await browser.close();
  }
}

const chunk = Math.ceil(missing.length / WORKERS);
await Promise.all(Array.from({ length: WORKERS }, (_, w) => runWorker(missing.slice(w * chunk, (w + 1) * chunk))));

const ff = spawnSync('ffmpeg', [
  '-y', '-hide_banner', '-loglevel', 'error',
  '-framerate', String(FPS), '-i', path.join(FW_DIR, 'fw_%05d.png'),
  '-framerate', String(FPS), '-i', path.join(CODE_DIR, 'code_%05d.png'),
  '-i', AUDIO_WAV,
  '-filter_complex',
  '[1:v]scale=1080:960:flags=lanczos,unsharp=3:3:0.35:3:3:0.0[bot];[0:v][bot]vstack=inputs=2,scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[vout]',
  '-map', '[vout]', '-map', '2:a:0',
  '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.2', '-preset', 'medium', '-crf', '18',
  '-x264-params', 'aq-mode=3:aq-strength=1.05:colorprim=bt709:transfer=bt709:colormatrix=bt709',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
  '-r', String(FPS),
  '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-ac', '2',
  '-shortest', '-movflags', '+faststart',
  OUTPUT_MP4,
], { encoding: 'utf8' });

if (ff.status !== 0) {
  console.error('FFmpeg failed:', ff.stderr);
  process.exit(1);
}
console.log('SPLIT_COLLAGE_COMPLETE:', OUTPUT_MP4);
