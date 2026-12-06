"""
archivereel score_bed.py — synthesize a documentary score bed and SFX.

No downloads. All sounds generated from numpy oscillators.

    python3 score_bed.py <cues.json> <out.wav>

cues.json:
{
  "duration_s": 92.6,
  "whoosh":    [ 4.9, 13.8, 42.9 ],                  // camera-move whooshes
  "typewrite": [ [7.9, 23], [11.6, 8] ],             // (start_s, n_chars)
  "thud":      [ 53.55, 68.0 ],                      // stamp slams / card lands
  "shot":      [ 69.25 ],                            // impact / shot
  "scratch":   [ [15.3, 0.45], [37.2, 0.6] ],        // (start_s, duration_s) for circles
  "tension":   [ 48.0, 72.0 ],                       // pad peaks
  "film_range":   [ [63.2, 71.6] ],                  // vintage insert ranges
  "engine_range": [ [65.0, 69.0] ]                   // car-engine ranges
}
"""
from __future__ import annotations
import sys, json
import numpy as np
import wave


def synth(cues: dict, out_path: str):
    sr = 48000
    duration = float(cues["duration_s"])
    n = int(sr * duration)
    t = np.arange(n) / sr
    rng = np.random.default_rng(31)

    # ---- drone pad (minor triad stack with slow modulation) --------------
    partials = [(55.0, 1.0), (65.4, 0.6), (82.4, 0.5),
                (110.0, 0.35), (130.8, 0.2)]
    pad = sum(a * np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.07 * t) * 2)
              for f, a in partials)
    # slow breathing envelope + head / tail fade
    pad *= (0.5 + 0.5 * np.sin(2 * np.pi * t / 23) ** 2)
    pad *= np.clip(t / 3.0, 0, 1) * np.clip((duration - t) / 2.5, 0, 1)
    # tension peaks (gaussian bumps)
    for peak in cues.get("tension", []):
        pad *= 1 + 0.6 * np.exp(-((t - peak) / 5.0) ** 2)
    # normalize
    pad = pad / (np.abs(pad).max() + 1e-9) * 0.16

    # ---- pulse (soft bass tick every 1.25 sec from 15s onward) ----------
    pulse = np.zeros(n, np.float32)
    for beat in np.arange(15.0, duration - 2.0, 1.25):
        i = int(beat * sr)
        L = int(0.25 * sr)
        env = np.exp(-np.arange(L) / sr * 18)
        pulse[i:i + L] += 0.08 * np.sin(2 * np.pi * 48 * np.arange(L) / sr) * env

    out = pad + pulse

    # ---- SFX synth helpers ------------------------------------------------
    def _add(sample: np.ndarray, at: float, gain: float):
        i = int(at * sr)
        e = min(n, i + len(sample))
        out[i:e] += gain * sample[:e - i]

    def _whoosh_sample(dur: float = 0.6) -> np.ndarray:
        L = int(dur * sr)
        noise = rng.normal(0, 1, L)
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        # low-pass via a simple one-pole filter with time-varying cutoff
        y = np.zeros(L)
        a = 0.0
        for k in range(L):
            cutoff = 0.02 + 0.25 * env[k]
            a += cutoff * (noise[k] - a)
            y[k] = a
        peak = np.abs(y).max() + 1e-9
        return (y * env / peak).astype(np.float32)

    tt = np.arange(int(1.2 * sr)) / sr
    thud = (np.sin(2 * np.pi * (70 * np.exp(-tt * 6) + 40) * tt)
            * np.exp(-tt * 7)
            + 0.3 * rng.normal(0, 1, len(tt)) * np.exp(-tt * 40))
    shot = (rng.normal(0, 1, len(tt)) * np.exp(-tt * 9)
            + 0.8 * np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 4))

    def _click() -> np.ndarray:
        L = int(0.03 * sr)
        return rng.normal(0, 1, L) * np.exp(-np.arange(L) / sr * 250)

    W = _whoosh_sample()
    # whooshes (camera moves)
    for a in cues.get("whoosh", []):
        _add(W, a, 0.25)
    # typewriter clicks (character bursts)
    for start_s, n_chars in cues.get("typewrite", []):
        for j in range(int(n_chars)):
            _add(_click(), start_s + j / 22.0, 0.12)
    # thuds (stamps, cards)
    for a in cues.get("thud", []):
        _add(thud, a, 0.55)
    # shots (impact)
    for a in cues.get("shot", []):
        _add(shot, a, 0.55)
    # scratches (red circles)
    for start_s, dur in cues.get("scratch", []):
        L = int(dur * sr)
        sc = rng.normal(0, 1, L) * 0.5 * (1 + np.sin(np.arange(L) / sr * 90))
        _add(sc, start_s, 0.05)

    # ---- film-insert ranges: duck board SFX, add projector clatter + hiss
    for a, b in cues.get("film_range", []):
        i, j = int(a * sr), int(b * sr)
        out[i:j] *= 0.5
        seg = np.zeros(j - i)
        clicks_per_sec = 24
        n_clicks = int((j - i) / sr * clicks_per_sec)
        for k in range(n_clicks):
            p = int(k * sr / clicks_per_sec)
            m = int(0.012 * sr)
            if p + m < len(seg):
                seg[p:p + m] += rng.normal(0, 1, m) * np.exp(-np.arange(m) / sr * 400)
        out[i:j] += seg * 0.06 + rng.normal(0, 1, j - i) * 0.02

    # ---- engine-putter ranges (vehicle on screen) ------------------------
    for a, b in cues.get("engine_range", []):
        i, j = int(a * sr), int(b * sr)
        u = np.arange(j - i) / sr
        out[i:j] += (np.sin(2 * np.pi * 38 * u)
                     * (np.sin(2 * np.pi * 9 * u) > 0) * 0.12)

    # ---- write WAV --------------------------------------------------------
    pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    w = wave.open(out_path, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(pcm.tobytes())
    w.close()
    print(f"Wrote {out_path}  —  {duration:.1f}s @ {sr} Hz mono")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: score_bed.py <cues.json> <out.wav>", file=sys.stderr)
        sys.exit(2)
    cues = json.load(open(sys.argv[1]))
    synth(cues, sys.argv[2])
