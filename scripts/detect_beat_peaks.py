#!/usr/bin/env python3
"""
Mode C — FFT Bass + RMS Onset Beat Peak Detector for Beat-Synced ASCII Fireworks & Glow.
Requires: numpy, scipy

Usage:
  python3 scripts/detect_beat_peaks.py --wav ./assets/edit.wav --out ./assets/beat_peaks.json --fps 30
"""
import argparse
import json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt


def main():
    ap = argparse.ArgumentParser(description="Detect beat energy & exact beat peaks from a WAV file.")
    ap.add_argument("--wav", required=True, help="Input 48kHz WAV path")
    ap.add_argument("--out", required=True, help="Output beat_peaks.json path")
    ap.add_argument("--fps", type=int, default=30, help="Target video FPS (default: 30)")
    ap.add_argument("--min-gap", type=float, default=0.45, help="Minimum gap in seconds between peaks")
    ap.add_argument("--threshold", type=float, default=0.45, help="Normalized onset+bass peak threshold")
    args = ap.parse_args()

    sr, data = wavfile.read(args.wav)
    if data.dtype == np.int16:
        x = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        x = data.astype(np.float32) / 2147483648.0
    else:
        x = data.astype(np.float32)
    mono = x.mean(axis=1) if x.ndim > 1 else x

    duration = len(mono) / float(sr)
    fps = args.fps
    total_frames = int(round(duration * fps))
    hop = sr / float(fps)

    # Low-pass bass (< 150 Hz)
    sos_low = butter(4, 150.0, btype="low", fs=sr, output="sos")
    bass_sig = sosfiltfilt(sos_low, mono)

    win = int(sr * 0.035)
    rms = np.zeros(total_frames, dtype=np.float32)
    bass = np.zeros(total_frames, dtype=np.float32)
    for f in range(total_frames):
        c = int(f * hop)
        a = max(0, c - win // 2)
        b = min(len(mono), c + win // 2)
        rms[f] = np.sqrt(np.mean(mono[a:b] ** 2) + 1e-12)
        bass[f] = np.sqrt(np.mean(bass_sig[a:b] ** 2) + 1e-12)

    rms_n = np.clip(rms / (np.percentile(rms, 98) + 1e-9), 0.0, 1.4)
    bass_n = np.clip(bass / (np.percentile(bass, 98) + 1e-9), 0.0, 1.4)
    onset = np.maximum(0.0, np.diff(np.log(bass + 1e-4), prepend=np.log(bass[0] + 1e-4)))
    onset_n = np.clip(onset / (np.percentile(onset, 99) + 1e-9), 0.0, 1.5)

    energy = np.clip(0.55 * bass_n + 0.45 * onset_n, 0.0, 1.4)

    # Pick local maxima spaced by at least min_gap seconds
    min_gap_frames = max(1, int(round(args.min_gap * fps)))
    candidates = []
    for f in range(1, total_frames - 1):
        if energy[f] >= args.threshold and energy[f] >= energy[f - 1] and energy[f] >= energy[f + 1]:
            candidates.append((float(energy[f]), f))
    candidates.sort(reverse=True)

    picked = []
    for val, f in candidates:
        if all(abs(f - pf) >= min_gap_frames for pf in picked):
            picked.append(f)
    picked.sort()

    peaks = [[round(f / float(fps), 3), round(float(energy[f]), 3)] for f in picked]
    payload = {
        "fps": fps,
        "duration": round(duration, 4),
        "total_frames": total_frames,
        "energy": [round(float(v), 4) for v in energy],
        "peaks": peaks,
    }
    with open(args.out, "w", encoding="utf-8") as fp:
        json.dump(payload, fp, separators=(",", ":"))
    print(f"Saved {args.out}: duration={duration:.3f}s, frames={total_frames}, peaks={len(peaks)}")


if __name__ == "__main__":
    main()
