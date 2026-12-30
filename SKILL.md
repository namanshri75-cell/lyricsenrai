---
name: lyricsenrai
description: 'LyricsEnrai by Enrai (enraidev) — all-in-one studio skill for (1) building 1080x1920 @ 120fps 3D Curved OLED Monitor VS Code kinetic coding lyric typography videos synced to any song (flagship "About You" OLED aesthetic with After Effects Graph-Editor 3D camera, authentic VS Code IDE UI, IntelliSense, Live Replace, pure #000000 OLED black, and anti-burik TikTok HD 60fps delivery), (2) forensically dissecting and cloning any reference video''s exact visual aesthetic, typography anatomy, color science, 2D-vs-3D camera grammar, VFX fingerprint, and pacing with side-by-side A/B visual parity verification and zero AI slop or jedag-jedug, and (3) building 1080x1920 split-screen vertical collages pairing beat-synced ASCII art & starburst fireworks (top 1080x960) with crisp 3D VS Code coding lyrics (bottom 1080x960).'
---
# LyricsEnrai — 3D VS Code Kinetic Coding Typography, Reference Cloner & Beat-Synced ASCII Fireworks Collage

Created and maintained by **Enrai (`enraidev`)** · `https://github.com/enraidev/lyricsenrai`

Unified local production studio combining three modes:
- **Mode A (Flagship Primary)**: Studio-grade **VS Code 3D Curved OLED Monitor Kinetic Coding Typography** (`1080×1920 @ 120fps` master + anti-burik **TikTok HD 60fps** delivery).
- **Mode B (Reference Video Cloner)**: Forensic **Reference Video Reverse-Engineering & Exact Style Replication** — dissects real pixels, cuts, and transition bursts from ANY reference `.mp4`/`.mov` so you replicate its exact look & motion with zero *AI slop* and zero *jedag-jedug*.
- **Mode C (Split-Screen ASCII + Beat-Synced Fireworks Collage)**: `1080×1920` two-panel vertical collage pairing **high-contrast typographic ASCII video silhouettes + beat-synced colorful ASCII starburst fireworks + OLED phosphor bloom** on the top half (`1080×960`) with the crisp **3D Curved OLED Monitor VS Code coding lyric animation** (`blurAmount: 0.85`) on the bottom half (`1080×960`).

---

## Quick Command Entry (`/lyricsenrai`)

When the user invokes `/lyricsenrai` (in **Antigravity** or **Claude Code**):
- **If invoked with `/lyricsenrai` alone (no audio/reference file attached yet)**: Greet concisely in the user's language (default Bahasa Indonesia if Indonesian) with the **LyricsEnrai Studio Menu**:
  1. **Mode A — 3D VS Code Lyric Video**: minta file lagu (`.mp3`/`.mp4`/`.wav`) + opsional detik mulai/durasi, lirik (atau transkripsi otomatis), nama brand (`ENRAI` atau judul lagu), & bahasa kode (`TS`, `RS`, `PY`, `JS`).
  2. **Mode B — Clone Gaya Video Referensi**: minta file video referensi (`.mp4`/`.mov`) + file lagu target.
  3. **Mode C — Split-Screen ASCII + Fireworks Collage**: minta file lagu + klip video sumber untuk ASCII atas (opsional) + preferensi tema/warna.
  4. **TikTok HD 60fps Prep**: minta file master `.mp4` yang ingin dikonversi ke spek TikTok HD anti-burik.
- **If invoked with `/lyricsenrai <instruksi / file>`**: Immediately proceed to **Mode A**, **Mode B**, or **Mode C** below without redundant questions.

Let `<SKILL_DIR>` denote the directory containing this `SKILL.md` file.

---

## Bundled Studio Kit (`<SKILL_DIR>`)

- **Starter Templates**: [`templates/engine.js`](./templates/engine.js), [`templates/choreography.template.js`](./templates/choreography.template.js), [`templates/index.html`](./templates/index.html), [`templates/server.js`](./templates/server.js), [`templates/assets/CascadiaCode.ttf`](./templates/assets/CascadiaCode.ttf)
- **Executable Scripts**:
  - [`scripts/doctor.js`](./scripts/doctor.js) — Environment check (`node`, `ffmpeg`, `ffprobe`, `python`, `faster-whisper`, `playwright` / local Chromium).
  - [`scripts/init_project.js`](./scripts/init_project.js) — 1-command self-contained song project scaffolder (`--brand`, `--title`, `--artist`, `--fn`, `--lang`, `--port`).
  - [`scripts/extract_audio_beats.js`](./scripts/extract_audio_beats.js) — Slices song clip, detects exact BPM + beat phase, generates 120Hz `edit_envelopes.json`.
  - [`scripts/transcribe_lyrics.py`](./scripts/transcribe_lyrics.py) — `faster-whisper` word-level lyric timestamps (`python -I scripts/transcribe_lyrics.py assets/edit.wav medium`).
  - [`scripts/audio_envelopes.py`](./scripts/audio_envelopes.py) — `numpy`/`scipy` alternative envelope + BPM + per-0.1s vocal map + onset peaks.
  - [`scripts/analyze_reference.js`](./scripts/analyze_reference.js) — Forensically dissects any reference video into `reference_probe.json`, 4×3 contact sheet, per-scene keyframes, and 5-frame transition burst strips.
  - [`scripts/ab_compare.js`](./scripts/ab_compare.js) — Stitches side-by-side `[REFERENCE | GENERATED]` visual parity audit sheets.
  - [`scripts/render_120fps.js`](./scripts/render_120fps.js) — Deterministic 1080×1920 @ 120fps Playwright + FFmpeg master renderer.
  - [`scripts/tiktok_prep.js`](./scripts/tiktok_prep.js) — 100% local TikTok HD 60fps anti-burik converter (`tmix` 2:1 shutter blend, H.264 High L4.2, Rec.709, `aq-mode=3`, FastStart).
  - [`scripts/detect_beat_peaks.py`](./scripts/detect_beat_peaks.py) — Mode C FFT bass + RMS onset peak detector producing `beat_peaks.json` for beat-synced fireworks & glow.
  - [`scripts/render_ascii_fireworks_top.py`](./scripts/render_ascii_fireworks_top.py) — Mode C `1080×960` real-video-to-ASCII silhouette + beat-synced colorful starburst fireworks + OLED bloom renderer (with `--qa` preview mode).
  - [`scripts/render_split_collage.js`](./scripts/render_split_collage.js) — Mode C multi-worker Playwright + FFmpeg `vstack` compositor (`1080×1920`, Rec.709, H.264 High L4.2, 320k AAC, `+faststart`).
- **Technical Reference Manuals** (read before customizing shaders, cameras, references, or delivery):
  - **[LyricsEnrai Production Playbook](./references/production-lessons.md) — READ FIRST on every new song**
  - [Architecture, VS Code IDE Geometry & Shaders](./references/architecture-and-shaders.md)
  - [After Effects Graph-Editor 3D Camera Choreography](./references/camera-choreography.md)
  - [TikTok HD 60fps Anti-Burik Delivery Spec](./references/tiktok-hd-delivery.md)
  - [9-Pillar Forensic Reference DNA Rubric](./references/dna-extraction-rubric.md)
  - [Anti-AI-Slop & Anti-Jedag-Jedug Pro-Editor Doctrine](./references/anti-slop-doctrine.md)

---

## Non-Negotiable Visual Laws

1. **Pure `#000000` OLED Black & Zero Gradients**: Keep empty void strictly `#000000` (VS Code editor body flat `#030406`) unless a reference video explicitly proves otherwise in `REFERENCE_DNA.md`. Never invent muddy gray fog or neon background gradients.
2. **Zero AI Slop & Zero Jedag-Jedug**: Read [anti-slop-doctrine.md](./references/anti-slop-doctrine.md). Never pump zoom mechanically on every kick drum, never trap lyrics in generic translucent boxes, and never use stiff linear camera slides.
3. **Strict 2D vs. 3D Separation**: When cloning a reference or building hybrid motion graphics (e.g., stickman / ASCII / kinetic lyrics), lock smooth 2D illustrations cleanly to 2D while reserving 3D camera motion strictly for transitions or real 3D surfaces (such as the curved OLED monitor).
4. **Native IDE Branding Only**: On VS Code edits, place branding inside native chrome (Explorer root, second tab `<brand>.ts`, titlebar, breadcrumbs, terminal prompt, status bar `@BRAND`, monitor bottom chin) — **never** fake inline GitLens clutter beside code lines.
5. **Visual Audit Before Every Render**: Always inspect captured preview frames and contact sheets directly before starting a full render.
6. **Full-Color Code**: Every token class gets a vivid hue. Dark mood comes from the optical grade (`darkFx`), never from gray/monochrome text (`darkDesat: 0`).
7. **Code Never Enters the Terminal Panel**: Max 19 lines without scroll; longer songs rely on engine v10's smooth editor scroll (`scrollKeepRow`). Verify the last line at wide shots and the outro.
8. **Pure ASCII Glyphs for CascadiaCode**: `CascadiaCode.ttf` does not contain decorative Unicode symbols (`♡`, `✦`), which render as tofu boxes. Use pure ASCII (`*`, `+`, `@`, `#`, `:`, `.`, `\`, `/`, `-`, `|`, `^`) in Pillow-based ASCII renderers.

---

## Mode A — Flagship VS Code 3D Coding Typography Workflow

1. **Scaffold project**:
   ```bash
   node "<SKILL_DIR>/scripts/init_project.js" "<project>" --brand "ENRAI" --title "aboutYou.ts" --lang TS --fn remember --port 4174
   ```
2. **Extract audio & envelopes**:
   ```bash
   node scripts/extract_audio_beats.js --input "<song.mp3>" --start 0 --duration <sec> --outdir "./assets"
   ```
   Optional word timestamps: `python -I scripts/transcribe_lyrics.py assets/edit.wav medium`.
3. **Author `<project>/choreography.js`** (keep `META.fps: 120` and `META.totalFrames: Math.round(duration * 120)` to match `edit_envelopes.json`; set `blurAmount: 0.85` for crisp reduced-blur output or `1.4` for soft cinema look).
4. **Preview & visual QA** (`node server.js`, capture stills via `?capture=1` and `window.__seek(t)`, inspect contact sheet).
5. **Render 120fps master & TikTok HD 60fps**:
   ```bash
   STUDIO_URL="http://127.0.0.1:4174/?capture=1" AUDIO_WAV="./assets/edit.wav" OUTPUT_MP4="./<slug>_vscode_120fps_fhd.mp4" node scripts/render_120fps.js
   node scripts/tiktok_prep.js "./<slug>_vscode_120fps_fhd.mp4" "./<slug>_vscode_TIKTOK_HD_60FPS.mp4"
   ```

---

## Mode B — Forensic Reference Video Learning & Exact Cloning Workflow

1. Dissect reference: `node "<SKILL_DIR>/scripts/analyze_reference.js" --input "<reference.mp4>" --outdir "./ref_audit"`.
2. Inspect `contact_sheet.jpg`, `keyframes/`, and `transitions/` and lock `<project>/REFERENCE_DNA.md` across all 9 pillars.
3. Build strictly to `REFERENCE_DNA.md` and run side-by-side visual parity verification with `scripts/ab_compare.js` before final render.

---

## Mode C — Split-Screen Beat-Synced ASCII Fireworks + 3D VS Code Collage Workflow

Creates a `1080×1920` (9:16) vertical split-screen video:
- **Top Half (`1080×960`)**: Real video silhouette(s) rendered in lyric-stream ASCII typography on pure `#000000` OLED black, layered over beat-synced colorful ASCII starburst fireworks (`\`, `/`, `-`, `|`, `*`, `+`, `:`, `.`) that launch `0.42s` before each beat peak and burst on the exact beat with beat-synced OLED phosphor bloom.
- **Bottom Half (`1080×960`)**: Crisp LyricsEnrai 3D Curved OLED Monitor VS Code kinetic coding typography (`blurAmount: 0.85`, `darkFx: 0.0`).

### Steps
1. Scaffold project & extract audio/envelopes (same as Mode A steps 1–3).
2. **Detect beat peaks** (`assets/beat_peaks.json`):
   ```bash
   python3 "<SKILL_DIR>/scripts/detect_beat_peaks.py" --wav "./assets/edit.wav" --out "./assets/beat_peaks.json" --fps 30
   ```
3. **Visual QA & render top half** (`ascii_fw_frames/fw_%05d.png`):
   ```bash
   python3 "<SKILL_DIR>/scripts/render_ascii_fireworks_top.py" --peaks "./assets/beat_peaks.json" --font "./assets/CascadiaCode.ttf" --clips "clip1.mp4,clip2.mp4" --stream "LYRIC*STREAM*WORDS*" --outdir "./ascii_fw_frames" --qa
   # Inspect fw_qa_1.png..fw_qa_4.png, then run full render (omit --qa):
   python3 "<SKILL_DIR>/scripts/render_ascii_fireworks_top.py" --peaks "./assets/beat_peaks.json" --font "./assets/CascadiaCode.ttf" --clips "clip1.mp4,clip2.mp4" --stream "LYRIC*STREAM*WORDS*" --outdir "./ascii_fw_frames"
   ```
4. **Render bottom 3D VS Code half & composite final `1080×1920` MP4**:
   ```bash
   node "<SKILL_DIR>/scripts/render_split_collage.js" --root "." --fw-dir "./ascii_fw_frames" --audio "./assets/edit.wav" --output "./collage_1080x1920.mp4" --fps 30 --workers 3
   ```
5. Verify zero FFmpeg decode errors (`ffmpeg -v error -i ./collage_1080x1920.mp4 -f null -`) and visually inspect decoded frames from the final MP4.
