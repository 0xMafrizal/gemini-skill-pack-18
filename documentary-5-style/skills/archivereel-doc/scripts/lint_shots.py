"""
archivereel lint_shots.py — hard-block linter for the shot plan.

Rejects (with exit code 1) any shot list that would produce a bad render.
Every violation is a BLOCK, not a warning — the render wrapper refuses to
proceed past this script.

    python3 lint_shots.py shots.json [--assets-dir ./assets] [--script ./script.txt]

shots.json shape:
{
  "duration_s": 92.6,
  "shots": [
    {
      "id": 1, "t0": 0.0, "t1": 6.2,
      "image": "franz_ferdinand_portrait.jpg",
      "sentence": "On June 28, 1914, Archduke Franz Ferdinand...",
      "beat": "REVEAL",
      "captions": [{"t": 2.1, "text": "1914"}],
      "vintage": false
    },
    ...
  ]
}
"""
from __future__ import annotations
import sys, os, json, re, argparse

MAX_HOLD_SECONDS = 6.0
MIN_HOLD_SECONDS = 1.5
MAX_GAP_SECONDS = 6.0


def _numbers_in(text: str) -> set[str]:
    """Extract numeric tokens (raw digits + spelled-out year-ish forms)."""
    if not text:
        return set()
    out = set()
    # raw numerals
    out.update(re.findall(r"\b\d{2,}\b", text))
    # spelled numerals via a tiny lookup (most common documentary hits)
    WORDS = {
        "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14",
        "fifteen": "15", "sixteen": "16", "seventeen": "17",
        "eighteen": "18", "nineteen": "19", "twenty": "20",
        "thirty": "30", "forty": "40", "fifty": "50", "sixty": "60",
        "seventy": "70", "eighty": "80", "ninety": "90",
        "hundred": "100", "thousand": "1000", "million": "1000000",
    }
    tokens = re.findall(r"[a-z\-]+", text.lower())
    buf = []
    for tok in tokens:
        if tok in WORDS:
            buf.append(WORDS[tok])
    out.update(buf)
    return out


def lint(shots_path: str, assets_dir: str | None,
         script_path: str | None) -> list[str]:
    blocks: list[str] = []
    data = json.load(open(shots_path))
    shots = data.get("shots", [])
    duration = data.get("duration_s")

    if not shots:
        blocks.append(
            "BLOCK_EMPTY_SHOT_LIST — no shots in plan. "
            "Add at least one shot per narration beat.")
        return blocks

    # Sort by t0 to be safe
    shots = sorted(shots, key=lambda s: s.get("t0", 0))

    script_numbers: set[str] = set()
    if script_path and os.path.exists(script_path):
        script_text = open(script_path, "r", encoding="utf-8").read()
        script_numbers = _numbers_in(script_text)

    for i, s in enumerate(shots):
        sid = s.get("id", i + 1)
        t0 = float(s.get("t0", 0))
        t1 = float(s.get("t1", t0))
        hold = t1 - t0
        img = s.get("image")
        vintage = s.get("vintage", False)

        # ---------------- hard rules ---------------------------------------
        if hold > MAX_HOLD_SECONDS and not vintage:
            blocks.append(
                f"BLOCK_SHOT_TOO_LONG — shot {sid} holds for {hold:.1f}s "
                f"(limit {MAX_HOLD_SECONDS}s). "
                f"Split into two shots with different images, or mark vintage.")
        if hold < MIN_HOLD_SECONDS and hold > 0:
            blocks.append(
                f"BLOCK_SHOT_TOO_SHORT — shot {sid} at {hold:.2f}s "
                f"is below the minimum readable {MIN_HOLD_SECONDS}s.")
        if i > 0:
            prev = shots[i - 1]
            if (not vintage and not prev.get("vintage")
                    and prev.get("image") and img and prev["image"] == img):
                blocks.append(
                    f"BLOCK_BACK_TO_BACK_SAME — shots {prev.get('id', i)} and "
                    f"{sid} use the same image '{img}'. Use a different photo "
                    f"or substitute vintage for one of them.")
            # gap between shots
            gap = t0 - float(prev.get("t1", t0))
            if gap > MAX_GAP_SECONDS:
                blocks.append(
                    f"BLOCK_NARRATION_GAP — {gap:.1f}s of empty time between "
                    f"shot {prev.get('id', i)} and shot {sid}. "
                    f"Add a shot to fill the gap.")

        # image presence
        if not vintage:
            if not img:
                blocks.append(
                    f"BLOCK_NO_IMAGE_ON_PHOTO_SHOT — shot {sid} is not "
                    f"flagged vintage but has no image filename.")
            elif assets_dir:
                p = os.path.join(assets_dir, img)
                if not os.path.exists(p):
                    blocks.append(
                        f"BLOCK_MISSING_IMAGE — shot {sid} references "
                        f"'{img}', not present in {assets_dir}. "
                        f"Check master-prompt filename matches on disk.")

        # caption-vs-fact mismatch
        for cap in s.get("captions", []):
            cap_text = cap.get("text", "")
            cap_nums = _numbers_in(cap_text)
            if cap_nums and script_numbers and not (cap_nums & script_numbers):
                blocks.append(
                    f"BLOCK_CAPTION_FACT_MISMATCH — shot {sid} has caption "
                    f"'{cap_text}' with number(s) {sorted(cap_nums)}, but "
                    f"those don't appear in the script. "
                    f"Either fix the caption or update the script to match.")

    # first shot must have an image or be a non-blocking title card
    first = shots[0]
    if first.get("vintage"):
        blocks.append(
            "BLOCK_NO_HOOK_IMAGE — the first shot is vintage 2D. "
            "Open with a photo so viewers see a real image before the stylised "
            "scene. Move the vintage shot later.")

    # min shot rate: 1 shot per 6s of narration
    if duration:
        rate_cap = duration / MAX_GAP_SECONDS
        if len(shots) < rate_cap:
            blocks.append(
                f"BLOCK_MIN_SHOT_RATE — {len(shots)} shots for {duration:.1f}s "
                f"of narration (need at least {int(rate_cap)}). "
                f"Add more shots so the image changes at least every "
                f"{MAX_GAP_SECONDS:.0f}s.")

    # vintage insert count sanity: max 2 per 2 minutes
    n_vintage = sum(1 for s in shots if s.get("vintage"))
    if duration and n_vintage > max(2, int(duration / 60)):
        blocks.append(
            f"BLOCK_TOO_MANY_VINTAGE — {n_vintage} vintage inserts for "
            f"{duration:.1f}s of video. Vintage is punctuation; keep to 1 or 2.")

    return blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shots_json")
    ap.add_argument("--assets-dir", default=None)
    ap.add_argument("--script", default=None)
    args = ap.parse_args()

    blocks = lint(args.shots_json, args.assets_dir, args.script)

    if not blocks:
        print("Lint passed. No hard blocks. Ready to render.")
        sys.exit(0)

    print(f"Lint FAILED with {len(blocks)} block(s):\n")
    for b in blocks:
        print(f"  • {b}\n")
    print("Do NOT render until every block is resolved.")
    sys.exit(1)


if __name__ == "__main__":
    main()
