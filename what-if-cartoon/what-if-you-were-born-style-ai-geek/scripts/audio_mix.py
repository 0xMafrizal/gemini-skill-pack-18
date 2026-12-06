import os
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

SR = 44100
TOTAL_DUR = 80.10


def _lowpass(x, cutoff, sr=SR):
    b, a = butter(3, min(0.95, cutoff / (sr * 0.5)), btype="low")
    return filtfilt(b, a, x)


def _bandpass(x, lo, hi, sr=SR):
    b, a = butter(2, [max(0.005, lo / (sr * 0.5)), min(0.95, hi / (sr * 0.5))], btype="band")
    return filtfilt(b, a, x)


def sfx_clang(dur=0.45):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = (np.sin(2 * np.pi * 1180 * t) * 0.45 +
           np.sin(2 * np.pi * 1840 * t) * 0.35 +
           np.sin(2 * np.pi * 2950 * t) * 0.25)
    sig *= np.exp(-t * 11.0)
    noise = _bandpass(np.random.randn(len(t)), 1500, 5000) * np.exp(-t * 28.0) * 0.4
    return (sig + noise) * 0.45


def sfx_impact_boom(dur=0.85, pitch=72.0):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = pitch * np.exp(-t * 2.2) + 32.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 4.5)
    hit = _lowpass(np.random.randn(len(t)), 550) * np.exp(-t * 18.0) * 0.5
    return (sub * 0.7 + hit) * 0.55


def sfx_stamp_thud(dur=0.28):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 140.0 * np.exp(-t * 16.0) + 45.0
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 14.0)
    snap = _bandpass(np.random.randn(len(t)), 600, 2600) * np.exp(-t * 36.0) * 0.5
    return (sub * 0.8 + snap) * 0.60


def sfx_pop(dur=0.14, f0=360.0, f1=720.0):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = np.linspace(f0, f1, len(t))
    sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 22.0)
    return sig * 0.38


def sfx_bow_twang(dur=0.45):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.sin(2 * np.pi * 235 * t) * 0.6 + np.sin(2 * np.pi * 470 * t) * 0.25
    sig *= np.exp(-t * 8.5)
    whoosh = _bandpass(np.random.randn(len(t)), 900, 3400) * np.exp(-t * 14.0) * 0.35
    return (sig + whoosh) * 0.48


def sfx_water_shimmer(dur=1.6):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    splash = _bandpass(np.random.randn(len(t)), 350, 1800) * np.exp(-t * 3.0) * 0.35
    chime = (np.sin(2 * np.pi * 660 * t) + np.sin(2 * np.pi * 990 * t) * 0.6 +
             np.sin(2 * np.pi * 1320 * t) * 0.35) * np.exp(-t * 2.2) * 0.22
    return (splash + chime) * 0.45


def sfx_ding(dur=0.65):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = (np.sin(2 * np.pi * 880 * t) * 0.6 +
           np.sin(2 * np.pi * 1320 * t) * 0.35) * np.exp(-t * 5.2)
    return sig * 0.42


def sfx_whoosh(dur=0.45):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.sin(np.pi * t / dur) ** 1.6
    sig = _bandpass(np.random.randn(len(t)), 400, 2200) * env
    return sig * 0.35


def sfx_tick(dur=0.09):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 38.0) * 0.35


def build_music_bed(n_samples):
    """Subtle warm epic Greek pedal drone (D minor -> warm D major resolution at sunrise)."""
    t = np.linspace(0, TOTAL_DUR, n_samples, endpoint=False)
    bed = np.zeros(n_samples, dtype=np.float64)
    # Soft warm low fifth (D2=73.42, A2=110.0, D3=146.83)
    for f, amp in ((73.42, 0.32), (110.0, 0.22), (146.83, 0.16), (220.0, 0.08)):
        bed += np.sin(2 * np.pi * f * t) * amp
    # Slow cinematic swell envelope
    swell = 0.72 + 0.28 * np.sin(2 * np.pi * t / 18.0)
    bed *= swell
    # Warm gentle fade in and fade out
    fade_in = np.clip(t / 1.5, 0.0, 1.0)
    fade_out = np.clip((TOTAL_DUR - t) / 2.2, 0.0, 1.0)
    bed = _lowpass(bed * fade_in * fade_out, 420)
    return bed * 0.065  # ~-24 dB under VO


def add_at(buf, sig, sec, gain=1.0):
    i0 = int(sec * SR)
    i1 = min(len(buf), i0 + len(sig))
    if i0 < len(buf) and i1 > i0:
        buf[i0:i1] += sig[: i1 - i0] * gain


def mix_audio(vo_mp3_path, out_wav_path):
    n = int(TOTAL_DUR * SR)
    sfx_track = build_music_bed(n)

    # Strictly event-matched SFX synced to exact voiceover beats!
    events = [
        (0.55, sfx_clang(), 0.45),        # blade deflect 1
        (1.40, sfx_clang(), 0.42),        # blade deflect 2
        (2.35, sfx_clang(), 0.45),        # blade deflect 3
        (3.60, sfx_impact_boom(0.7, 90), 0.55),  # crush Troy's champion sunburst
        (5.65, sfx_whoosh(0.5), 0.38),    # Troy walls pan
        (8.45, sfx_impact_boom(0.9, 64), 0.50),  # cause of death boom
        (10.50, sfx_bow_twang(), 0.55),   # one arrow
        (14.05, sfx_pop(0.14, 340, 680), 0.42),  # snap to baby
        (16.55, sfx_pop(0.12, 420, 740), 0.38),  # ARMOR X
        (17.45, sfx_pop(0.12, 390, 700), 0.38),  # SPEAR X
        (20.60, sfx_water_shimmer(), 0.50),      # River Styx dip
        (26.60, sfx_stamp_thud(), 0.58),  # 99% INVINCIBLE stamp
        (28.60, sfx_stamp_thud(), 0.52),  # Corkboard pin
        (30.40, sfx_whoosh(0.55), 0.42),  # Years pass
        (33.80, sfx_impact_boom(0.85, 68), 0.52), # Chapter I drum
        (45.15, sfx_stamp_thud(), 0.62),  # BAD IDEA stamp
        (46.90, sfx_impact_boom(0.85, 76), 0.58), # Hector kills Patroclus
        (48.55, sfx_impact_boom(0.70, 95), 0.55), # You snap!
        (52.30, sfx_clang(0.55), 0.55),   # Duel Hector clash
        (53.40, sfx_stamp_thud(), 0.62),  # HECTOR: DEFEATED stamp
        (58.15, sfx_ding(), 0.55),        # Corkboard green checkmark!
        (63.10, sfx_bow_twang(), 0.55),   # Paris fires arrow
        (65.70, sfx_whoosh(0.40), 0.48),  # Apollo guides arrow
        (66.55, sfx_stamp_thud(), 0.65),  # Arrow strikes heel!
        (68.20, sfx_tick(), 0.48),        # Summary check 1
        (69.50, sfx_tick(), 0.48),        # Summary check 2
        (71.10, sfx_tick(), 0.48),        # Summary check 3
        (72.85, sfx_stamp_thud(), 0.68),  # ONE INCH OF SKIN slam
        (75.80, sfx_ding(1.2), 0.28),     # Sunrise resolution chime
    ]
    for sec, sig, g in events:
        add_at(sfx_track, sig, sec, g)

    # Save temporary SFX+bed wav
    sfx_wav = out_wav_path + ".sfx.wav"
    sfx_clipped = np.clip(sfx_track, -0.95, 0.95)
    wavfile.write(sfx_wav, SR, (sfx_clipped * 32767).astype(np.int16))

    # Mix with uploaded VO using ffmpeg (VO at 0 dB reference, padded cleanly to TOTAL_DUR)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", vo_mp3_path,
        "-i", sfx_wav,
        "-filter_complex",
        f"[0:a]aresample={SR},apad=whole_dur={TOTAL_DUR},volume=1.0[vo];"
        f"[1:a]volume=0.58[sfx];"
        f"[vo][sfx]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0[out]",
        "-map", "[out]", "-ar", str(SR), "-ac", "2", out_wav_path
    ]
    subprocess.run(cmd, check=True)
    if os.path.exists(sfx_wav):
        os.remove(sfx_wav)
    print(f"Mixed audio written to {out_wav_path}")


if __name__ == "__main__":
    VO = "/working_dir/c_f3ecc191ec203a6d/user_uploaded_files/ttl=63d/user_uploaded/ElevenLabs_2026-12-01T06_06_09_Dan - Energetic, Emotional and Excited_pvc_s50_sim75_v4.mp3"
    mix_audio(VO, "/working_dir/c_f3ecc191ec203a6d/work/achilles_video/mixed_audio.wav")
