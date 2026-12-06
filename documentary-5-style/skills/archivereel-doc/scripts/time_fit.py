"""
archivereel time_fit.py — align the voiceover against the script.

Two modes:

    python3 time_fit.py whisper <voice.mp3> <script.txt> [out.json]
        Try faster-whisper for word-level timing. Writes
        {"method": "whisper", "words": [{"w": "On", "start": 0.12, "end": 0.34}, ...],
         "sentence_starts": [0.12, 6.4, 12.9, ...]}

    python3 time_fit.py silence <voice.mp3> <script.txt> [out.json]
        Fallback: ffmpeg silencedetect + a syllable-budget distribution.
        Returns {"method": "silence", "sentence_starts": [...], "silences": [...]}

Script file: either one paragraph (sentences split on . ! ?) or sentences
separated by | . Pipe wins if present.
"""
from __future__ import annotations
import sys, os, re, json, subprocess


def _load_sentences(script_path: str) -> list[str]:
    text = open(script_path, "r", encoding="utf-8").read().strip()
    if "|" in text:
        return [s.strip() for s in text.split("|") if s.strip()]
    # split on sentence terminators keeping them attached
    sents = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sents if s.strip()]


def _audio_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


# ---- whisper mode ---------------------------------------------------------

def run_whisper(audio_path: str, sentences: list[str]) -> dict:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise RuntimeError(
            "faster-whisper not installed. pip install faster-whisper, "
            "or fall back to `silence` mode.")
    # Use the 'base' model so it fits in memory and finishes quickly.
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, word_timestamps=True,
                                       beam_size=1)
    words = []
    for seg in segments:
        for w in (seg.words or []):
            words.append({"w": w.word.strip(), "start": float(w.start),
                          "end": float(w.end)})
    # map sentence starts by matching the first few words of each sentence
    sentence_starts = []
    wi = 0
    for sent in sentences:
        head = re.findall(r"[A-Za-z0-9']+", sent)[:3]
        if not head:
            sentence_starts.append(words[wi]["start"] if wi < len(words) else 0.0)
            continue
        # scan forward for the first word of the head
        target = head[0].lower()
        matched = None
        for j in range(wi, len(words)):
            if re.sub(r"[^A-Za-z0-9']", "", words[j]["w"]).lower() == target:
                # cheap confirm: check next word matches if possible
                if len(head) > 1 and j + 1 < len(words):
                    nxt = re.sub(r"[^A-Za-z0-9']", "",
                                 words[j + 1]["w"]).lower()
                    if nxt != head[1].lower():
                        continue
                matched = j
                break
        if matched is None:
            # fallback: linear time by index
            sentence_starts.append(words[wi]["start"] if wi < len(words) else 0.0)
        else:
            sentence_starts.append(words[matched]["start"])
            wi = matched + 1
    return {"method": "whisper",
            "words": words,
            "sentence_starts": sentence_starts}


# ---- silence-detection fallback -------------------------------------------

def _detect_silences(audio_path: str,
                     threshold_db: float = -35,
                     min_dur: float = 0.2) -> list[tuple[float, float]]:
    cmd = ["ffmpeg", "-i", audio_path,
           "-af", f"silencedetect=n={threshold_db}dB:d={min_dur}",
           "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    stderr = res.stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", stderr)]
    # pair them up
    n = min(len(starts), len(ends))
    return list(zip(starts[:n], ends[:n]))


def _syllables(word: str) -> int:
    base = max(1, len(re.findall(r"[aeiouy]+", word.lower())))
    if re.search(r"\d", word):
        base += 3  # numerals read slower
    return base


def run_silence(audio_path: str, sentences: list[str]) -> dict:
    duration = _audio_duration(audio_path)
    silences = _detect_silences(audio_path)
    # compute speech intervals (gaps around silences)
    speech = []
    t_cursor = 0.0
    for s0, s1 in silences:
        if s0 > t_cursor:
            speech.append((t_cursor, s0))
        t_cursor = s1
    if t_cursor < duration:
        speech.append((t_cursor, duration))
    total_speech = sum(b - a for a, b in speech)
    if total_speech <= 0:
        total_speech = duration

    # syllable budget per sentence
    syls = [sum(_syllables(w) for w in s.split()) for s in sentences]
    total_syls = max(1, sum(syls))

    def speech_time_at(frac: float) -> float:
        # map 0..1 of speech progress to absolute time, skipping silences
        x = frac * total_speech
        for a, b in speech:
            if x <= b - a:
                return a + x
            x -= b - a
        return duration

    sentence_starts: list[float] = []
    cumulative = 0
    silence_ends = [s[1] for s in silences]
    for s_syl in syls:
        t = speech_time_at(cumulative / total_syls)
        # snap to nearest silence-end if close enough
        if silence_ends:
            near = min(silence_ends, key=lambda e: abs(e - t))
            if abs(near - t) < 1.2:
                t = near
        sentence_starts.append(round(t, 2))
        cumulative += s_syl

    return {"method": "silence",
            "duration": duration,
            "silences": silences,
            "sentence_starts": sentence_starts}


# ---- CLI ------------------------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: time_fit.py whisper|silence <voice> <script> [out.json]",
              file=sys.stderr)
        sys.exit(2)
    mode = sys.argv[1]
    audio = sys.argv[2]
    script = sys.argv[3]
    out = sys.argv[4] if len(sys.argv) >= 5 else "timing.json"
    sents = _load_sentences(script)
    if mode == "whisper":
        try:
            result = run_whisper(audio, sents)
        except RuntimeError as e:
            print(f"WARN: {e}  → falling back to silence mode", file=sys.stderr)
            result = run_silence(audio, sents)
    elif mode == "silence":
        result = run_silence(audio, sents)
    else:
        print(f"Unknown mode: {mode}", file=sys.stderr)
        sys.exit(2)
    result["sentences"] = sents
    with open(out, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Timing method: {result['method']}")
    print(f"Wrote {out}  —  {len(result['sentence_starts'])} sentence starts")
    for i, (s, start) in enumerate(zip(sents, result['sentence_starts'])):
        print(f"  {i:2d}  t={start:6.2f}  {s[:70]}{'…' if len(s) > 70 else ''}")
