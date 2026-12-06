"""Create a new video project folder.

Usage: python new_project.py "<Title with emoji>" <short|long> [seconds]
  seconds: target runtime for the short format (30, 50, 60 or 90). Default 50.
           Ignored for the long format (fixed at ~160 s).
Prints the project path.
"""
import re, sys, unicodedata
from pathlib import Path
from common import PROJECTS, DIRS, save_json

# target runtime -> (low words, high words), see reference/length-menu.md
WORD_TARGETS = {30: (80, 100), 50: (140, 165), 60: (170, 200), 90: (230, 300), 160: (520, 560)}


def slugify(title):
    t = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]


def nearest(sec):
    return min(WORD_TARGETS, key=lambda k: abs(k - sec))


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    title, fmt = sys.argv[1], sys.argv[2].lower()
    if fmt not in ("short", "long"):
        sys.exit("format must be short or long")
    if fmt == "long":
        secs = 160
    else:
        secs = nearest(int(sys.argv[3])) if len(sys.argv) > 3 else 50
        if secs == 160:
            secs = 90
    lo, hi = WORD_TARGETS[secs]
    root = PROJECTS / slugify(title)
    for sub in DIRS.values():
        (root / sub).mkdir(parents=True, exist_ok=True)
    save_json(root / DIRS["title"] / "project.json", {
        "title": title, "format": fmt, "target_seconds": secs, "word_target": [lo, hi]})
    print(root)
    print(f"format={fmt} target={secs}s words={lo}-{hi}")


if __name__ == "__main__":
    main()
