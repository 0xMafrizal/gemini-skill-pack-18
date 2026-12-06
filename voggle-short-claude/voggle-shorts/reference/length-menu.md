# Length menu (step 2)

After the user picks a title, you recommend a length and then let them choose. Never pick for them.

## The four options

| option | runtime | words | format file | cuts / images | what fits |
|---|---|---|---|---|---|
| **A — 30 s** | 28–34 s | 80–100 | `script-short.md` (present tense) | ~14–18 shots, 10–14 images | one incident, one twist, one kicker |
| **B — 50 s** | 46–54 s | 140–165 | `script-short.md` | ~22–28 shots, 16–20 images | hook, short rewind, 2 turns, kicker |
| **C — 1 min** | 56–66 s | 170–200 | `script-short.md` | ~26–34 shots, 20–26 images | hook, rewind, 3 turns, climax, kicker |
| **D — 90 s** | 80–100 s | 230–300 | `script-short.md` | ~38–48 shots, 28–36 images | the full short format |
| **E — long, ~2:40** | 150–170 s | 520–560 | `script-long.md` | ~65–85 shots, 45–60 images | past-tense deadpan British irony |

Words-per-second runs about 2.9–3.1 for this narration speed. Use 3.0 when you estimate.

## How to recommend

Say which option you recommend **in one line, with the reason**, before the menu:

- **30 s** when the story is a single scene with an instant reversal, or the user wants volume (several videos a day).
- **50 s** when the story has one rewind and one real turn — the safest default for a new story.
- **1 min** when there are three named beats (setup, escalation, payoff) or a name reveal that needs room.
- **90 s** when the story has a counting device (two down, four to go), a cast of three or more, or a climax that needs a fast fragment run.
- **long** only when the user asks for it, or the story is famous enough that the audience will sit through the slow build.

If the story cannot be told honestly in the length the user picks, say so once, in one sentence, then write it at their length anyway and cut the weakest turn rather than rushing every beat.

## What the choice changes downstream

1. **Script (step 3):** the word target above, and how many turns you keep. Hook deadline scales: paradox landed by **6 s** (30 s), **8 s** (50 s / 1 min), **10 s** (90 s), **15 s** (long).
2. **Beats (step 6):** shot count above. Shorter videos cut *faster*, not less — keep shots at 1.4–2.4 s; drop story beats, never pace.
3. **Images (step 7):** the image count above. At 30 s and 50 s the protagonist should be in **70 %** of shots, with more pose swaps per plate, so you generate fewer images.
4. **Kicker:** always present, at every length. It is the last 2–4 words of the script.

## Project

Pass the length to `new_project.py` so the whole pipeline knows it:

```
python new_project.py "<Title with emoji>" short 30
python new_project.py "<Title with emoji>" long
```

It stores `target_seconds` and `word_target` in `00_title/project.json`. Re-read that file at every later step instead of trusting your memory of what the user chose.
