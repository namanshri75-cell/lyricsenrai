#!/usr/bin/env python3
"""
Mode C — 1080x960 Beat-Synced ASCII Fireworks + Real Video Silhouette ASCII Top-Half Renderer.
Requires: numpy, pillow, ffmpeg in PATH

Usage:
  python3 scripts/render_ascii_fireworks_top.py \
    --peaks ./assets/beat_peaks.json \
    --font ./assets/CascadiaCode.ttf \
    --clips "clip1.mp4,clip2.mp4,clip3.mp4" \
    --stream "LYRIC*STREAM*WORDS*" \
    --outdir ./ascii_fw_frames [--qa]
"""
import argparse
import json
import math
import os
import subprocess
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 960
COLS, ROWS = 90, 48
CELL_W = W / COLS
CELL_H = (H - 4) / ROWS
EDGE_RAMP = ".:-=+*#%@"

FW_PALETTES = [
    ((255, 220, 120), (255, 78, 158),  (195, 35, 130)),   # Warm Gold -> Hot Sakura Pink -> Deep Magenta
    ((255, 232, 130), (255, 162, 42),  (255, 62, 95)),    # Bright Gold -> Amber -> Crimson Rose
    ((180, 245, 255), (65, 195, 255),  (185, 85, 245)),   # Ice Cyan -> Electric Sky -> Neon Orchid
    ((255, 230, 145), (110, 235, 150), (55, 185, 225)),   # Champagne -> Neon Mint -> Turquoise
    ((255, 200, 225), (255, 65, 120),  (255, 185, 70)),   # Blush -> Neon Rose -> Golden Ember
]


def ray_char_for_angle(ang):
    a = (ang % math.pi) / math.pi
    if a < 0.14 or a > 0.86:
        return "-"
    elif a < 0.36:
        return "\\"
    elif a < 0.64:
        return "|"
    return "/"


def lerp_rgb(c0, c1, u):
    u = max(0.0, min(1.0, u))
    return (
        int(c0[0] + (c1[0] - c0[0]) * u),
        int(c0[1] + (c1[1] - c0[1]) * u),
        int(c0[2] + (c1[2] - c0[2]) * u),
    )


def spark_pos(fw, sp, dt):
    decay = (1.0 - math.exp(-sp["drag"] * dt)) / sp["drag"]
    px = fw["cx"] + sp["vx"] * decay
    py = fw["cy"] + sp["vy"] * decay + 0.5 * sp["grav"] * dt * dt
    return px, py


def extract_clip_rgb(mp4_path, n_frames, fps=30, speed=0.9):
    vf = f"setpts=PTS/{speed},crop=min(iw\\,ih*1.125):min(ih\\,iw/1.125),scale={COLS}:{ROWS}:flags=area"
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", mp4_path,
        "-vf", vf, "-r", str(fps), "-frames:v", str(n_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    out = subprocess.check_output(cmd)
    got = len(out) // (COLS * ROWS * 3)
    buf = np.frombuffer(out[: got * COLS * ROWS * 3], dtype=np.uint8).reshape((got, ROWS, COLS, 3))
    if got < n_frames:
        pad = []
        idx, step = got - 1, -1
        while len(pad) + got < n_frames:
            pad.append(buf[idx])
            idx += step
            if idx <= 0:
                idx, step = 0, 1
            elif idx >= got - 1:
                idx, step = got - 1, -1
        buf = np.concatenate([buf, np.stack(pad, axis=0)], axis=0)
    return buf


def main():
    ap = argparse.ArgumentParser(description="Render 1080x960 beat-synced ASCII fireworks + video silhouette top half.")
    ap.add_argument("--peaks", required=True, help="Path to beat_peaks.json")
    ap.add_argument("--font", required=True, help="Path to CascadiaCode.ttf")
    ap.add_argument("--clips", default="", help="Comma-separated source MP4 clips for silhouette ASCII (optional)")
    ap.add_argument("--stream", default="LYRICS*ENRAI*OLED*ASCII*", help="Pure ASCII lyric stream characters")
    ap.add_argument("--outdir", default="./ascii_fw_frames", help="Output PNG frame directory")
    ap.add_argument("--qa", action="store_true", help="Render 4 QA preview frames only")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    with open(args.peaks, "r", encoding="utf-8") as fp:
        beat_data = json.load(fp)

    fps = beat_data["fps"]
    total_frames = beat_data["total_frames"]
    energy = np.array(beat_data["energy"], dtype=np.float32)
    peaks = beat_data["peaks"]

    beat_glow = np.zeros(total_frames, dtype=np.float32)
    cur = 0.0
    for f in range(total_frames):
        v = float(energy[f]) if f < len(energy) else 0.0
        cur = (0.74 * v + 0.26 * cur) if v > cur else (0.82 * cur + 0.18 * v)
        beat_glow[f] = np.clip(cur, 0.0, 1.35)

    clip_paths = [c.strip() for c in args.clips.split(",") if c.strip()]
    all_clips = None
    if clip_paths:
        per = total_frames // len(clip_paths)
        parts = []
        for idx, cp in enumerate(clip_paths):
            n = total_frames - per * (len(clip_paths) - 1) if idx == len(clip_paths) - 1 else per
            parts.append(extract_clip_rgb(cp, n, fps=fps))
        all_clips = np.concatenate(parts, axis=0)

    rng = np.random.default_rng(2028)
    fireworks = []

    def add_firework(t_burst, strength, cx=None, cy=None, pal_idx=None, style="chrysanthemum"):
        if cx is None:
            cx = float(rng.uniform(160, W - 160))
        if cy is None:
            cy = float(rng.uniform(125, 380))
        pal = FW_PALETTES[pal_idx % len(FW_PALETTES)] if pal_idx is not None else FW_PALETTES[int(rng.integers(0, len(FW_PALETTES)))]
        n_sparks = int(20 + strength * 10)
        sparks = []
        for i in range(n_sparks):
            ang = (i / n_sparks) * math.tau + float(rng.uniform(-0.04, 0.04))
            if style == "ring":
                spd = (620 + strength * 260) * float(rng.uniform(0.95, 1.05))
            elif style == "double":
                spd = (410 if i % 2 == 0 else 760) * (0.85 + 0.30 * strength) * float(rng.uniform(0.92, 1.08))
            else:
                spd = 420 + float(rng.uniform(0.35, 1.0)) * (440 + strength * 210)
            sparks.append({
                "ray_ch": ray_char_for_angle(ang),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "drag": float(rng.uniform(3.3, 4.1)),
                "grav": float(rng.uniform(115, 165)),
                "life": float(rng.uniform(1.10, 1.55)),
                "twinkle": float(rng.uniform(0, math.tau)),
            })
        fireworks.append({
            "t_launch": max(0.0, t_burst - 0.42),
            "t_burst": t_burst,
            "cx": cx,
            "cy": cy,
            "lx": cx + float(rng.uniform(-65, 65)),
            "ly": H - 10,
            "pal": pal,
            "sparks": sparks,
        })

    styles = ["double", "chrysanthemum", "ring", "double", "chrysanthemum"]
    for idx, (t_pk, st) in enumerate(peaks):
        lane = [230, 850, 540, 300, 780][idx % 5]
        cx = lane + float(rng.uniform(-55, 55))
        cy = float(rng.uniform(135, 360))
        add_firework(t_pk, min(1.35, st), cx=cx, cy=cy, pal_idx=idx, style=styles[idx % len(styles)])
        if st >= 1.20:
            cx2 = (W - cx) + float(rng.uniform(-45, 45))
            cy2 = float(rng.uniform(155, 380))
            add_firework(t_pk + 0.03, st * 0.92, cx=cx2, cy=cy2, pal_idx=idx + 2, style="double")

    stars = [(int(rng.uniform(20, W - 20)), int(rng.uniform(15, 540)), float(rng.uniform(0, math.tau)), rng.choice([".", "+", "*"])) for _ in range(52)]
    font_main = ImageFont.truetype(args.font, 17)
    font_fw_lg = ImageFont.truetype(args.font, 21)
    font_fw_sm = ImageFont.truetype(args.font, 15)

    yy, xx = np.mgrid[0:ROWS, 0:COLS]
    nx = (xx / COLS - 0.5) * 2.0
    ny = (yy / ROWS - 0.5) * 2.0
    vig = np.clip(1.24 - np.sqrt(nx * nx * 0.85 + ny * ny * 1.05) * 0.64, 0.0, 1.0)
    col_sil = np.array([255, 102, 162], dtype=np.float32)
    col_edge = np.array([255, 224, 148], dtype=np.float32)

    def render_frame(f):
        t = f / float(fps)
        beat = float(beat_glow[f])
        beat_boost = 0.78 + 0.58 * beat
        img = Image.new("RGB", (W, H), (0, 0, 0))
        draw = ImageDraw.Draw(img)

        for sx, sy, sph, sch in stars:
            tw = 0.28 + 0.72 * max(0.0, math.sin(t * 3.0 + sph))
            sv = int(min(255, (100 + 85 * beat) * tw))
            draw.text((sx, sy), sch, font=font_fw_sm, fill=(sv, int(sv * 0.88), int(sv * 0.96)))

        for fw in fireworks:
            if fw["t_launch"] <= t < fw["t_burst"]:
                u = (t - fw["t_launch"]) / max(fw["t_burst"] - fw["t_launch"], 0.01)
                ease_u = 1.0 - (1.0 - u) * (1.0 - u)
                rx = fw["lx"] + (fw["cx"] - fw["lx"]) * ease_u
                ry = fw["ly"] + (fw["cy"] - fw["ly"]) * ease_u
                draw.text((int(rx), int(ry)), "^", font=font_fw_lg, fill=fw["pal"][0])
                for k in range(1, 7):
                    uk = max(0.0, u - k * 0.05)
                    ek = 1.0 - (1.0 - uk) * (1.0 - uk)
                    tx = fw["lx"] + (fw["cx"] - fw["lx"]) * ek
                    ty = fw["ly"] + (fw["cy"] - fw["ly"]) * ek
                    tc = lerp_rgb(fw["pal"][1], (35, 15, 30), k / 7.0)
                    draw.text((int(tx), int(ty)), "|" if k < 3 else (":" if k < 5 else "."), font=font_fw_sm, fill=tc)
            elif fw["t_burst"] <= t < fw["t_burst"] + 1.65:
                dt = t - fw["t_burst"]
                if dt < 0.14:
                    flash = 1.0 - dt / 0.14
                    fc = tuple(int(c * (0.55 + 0.45 * flash)) for c in fw["pal"][0])
                    draw.text((int(fw["cx"] - 7), int(fw["cy"] - 10)), "*", font=font_fw_lg, fill=fc)
                for sp in fw["sparks"]:
                    if dt > sp["life"]:
                        continue
                    u = dt / sp["life"]
                    px, py = spark_pos(fw, sp, dt)
                    if not (0 <= px < W - 16 and 0 <= py < H - 16):
                        continue
                    col = lerp_rgb(fw["pal"][0], fw["pal"][1], u / 0.12) if u < 0.12 else lerp_rgb(fw["pal"][1], fw["pal"][2], (u - 0.12) / 0.88)
                    tw = 0.62 + 0.38 * math.sin(t * 30.0 + sp["twinkle"]) if u > 0.48 else 1.0
                    alpha = max(0.0, (1.0 - u * u) * tw)
                    hcol = (int(col[0] * alpha), int(col[1] * alpha), int(col[2] * alpha))
                    for k, lag in enumerate((0.032, 0.068, 0.110, 0.155)):
                        dt_t = dt - lag
                        if dt_t <= 0.005:
                            continue
                        tx, ty = spark_pos(fw, sp, dt_t)
                        if not (0 <= tx < W - 14 and 0 <= ty < H - 14):
                            continue
                        tfade = (0.72 - k * 0.16) * alpha
                        if tfade <= 0.05:
                            continue
                        tcol = (int(col[0] * tfade), int(col[1] * tfade), int(col[2] * tfade))
                        tch = sp["ray_ch"] if k < 2 else (":" if k == 2 else ".")
                        draw.text((int(tx), int(ty)), tch, font=font_fw_sm, fill=tcol)
                    ch = "*" if u < 0.25 else ("+" if u < 0.55 else (":" if u < 0.80 else "."))
                    draw.text((int(px), int(py)), ch, font=font_fw_lg if u < 0.35 else font_fw_sm, fill=hcol)

        if all_clips is not None:
            rgb = all_clips[f].astype(np.float32) / 255.0
            lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
            gx = np.zeros_like(lum)
            gy = np.zeros_like(lum)
            gx[:, 1:-1] = lum[:, 2:] - lum[:, :-2]
            gy[1:-1, :] = lum[2:, :] - lum[:-2, :]
            edge = np.clip(np.hypot(gx, gy) * 3.2, 0.0, 1.0)
            stream_len = len(args.stream)
            for r in range(ROWS):
                y = int(r * CELL_H)
                for c in range(COLS):
                    v = vig[r, c]
                    if v < 0.08:
                        continue
                    l = float(lum[r, c])
                    e = float(edge[r, c])
                    x = int(c * CELL_W)
                    if e > 0.25:
                        ch = EDGE_RAMP[min(len(EDGE_RAMP) - 1, int(e * (len(EDGE_RAMP) - 1)))]
                        intensity = min(1.38, (0.76 + 0.62 * e) * beat_boost * v)
                        col = np.clip(col_edge * intensity, 0, 255).astype(np.uint8)
                        draw.text((x, y), ch, font=font_main, fill=(int(col[0]), int(col[1]), int(col[2])))
                    elif l < 0.34:
                        depth = 1.0 - (l / 0.34)
                        ch = args.stream[(r * 13 + c + f // 6) % stream_len]
                        intensity = min(1.30, (0.50 + 0.60 * depth) * beat_boost * v)
                        col = np.clip(col_sil * intensity, 0, 255).astype(np.uint8)
                        draw.text((x, y), ch, font=font_main, fill=(int(col[0]), int(col[1]), int(col[2])))

        blur_r = 2.4 + 5.2 * beat
        glow_strength = 0.38 + 0.72 * beat
        glow = img.filter(ImageFilter.GaussianBlur(radius=blur_r))
        glow_scaled = glow.point(lambda p: min(255, int(p * glow_strength)))
        out = ImageChops.add(img, glow_scaled)
        d2 = ImageDraw.Draw(out)
        d2.line([(0, H - 2), (W, H - 2)], fill=(int(min(255, 115 + 140 * beat)), int(min(255, 50 + 120 * beat)), int(min(255, 90 + 100 * beat))), width=2)
        return out

    if args.qa:
        picks = [int(total_frames * p) for p in (0.25, 0.50, 0.75, 0.95)]
        for idx, f in enumerate(picks):
            f = min(total_frames - 1, max(0, f))
            render_frame(f).save(os.path.join(args.outdir, f"fw_qa_{idx + 1}.png"))
        print(f"Saved 4 QA frames in {args.outdir}")
    else:
        for f in range(total_frames):
            render_frame(f).save(os.path.join(args.outdir, f"fw_{f:05d}.png"), compress_level=1)
            if (f + 1) % 120 == 0 or f == total_frames - 1:
                print(f"ASCII Fireworks Top: {f + 1}/{total_frames}", flush=True)


if __name__ == "__main__":
    main()
