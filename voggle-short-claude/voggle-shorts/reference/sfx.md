# Sound effects (step 11)

The render supports sparse diegetic sound effects on top of the voice. The engine mixes them; nothing else is needed.

## Where the files go

Drop the sound files (`.mp3`, `.wav`, `.m4a`, `.ogg`) in `<project>/02_voice/sfx/`. The file **stem is the cue name**: `sword.mp3` → `sword`. `render.py` compresses and normalises every file to −12 LUFS on its own, so loudness differences between downloads do not matter; the cue's `db` then sets it under the voice.

Free sources to tell the user about: Pixabay Sound Effects, Freesound (CC0 filter), Mixkit. One short file per sound, under 3 s. No music beds here — music goes on afterwards in any editor.

## The cue file

Write `<project>/04_beats/sfx.json`:

```json
{
  "cues": [
    {"id": "c1", "file": "sword.mp3",  "w": 112, "dt": -0.03, "dur": 0.8, "db": -9},
    {"id": "c2", "file": "crowd.wav",  "w": 180, "dur": 2.2, "db": -14},
    {"id": "c3", "file": "whoosh.mp3", "t": 4.5, "dur": 0.4, "db": -11}
  ]
}
```

- `w` — word index from `03_timing/words.json`; the cue starts on that word. Prefer `w` over `t` so the sound stays locked to the narration.
- `t` — absolute seconds, for anything not tied to a word (an opening whoosh).
- `dt` — nudge in seconds. Impacts land **20–40 ms early** (`-0.03`) so the hit reads before the word.
- `dur` — hard cut after this many seconds (the engine adds a 15 ms ramp, so no click).
- `db` — gain under the voice. Impacts −8 to −10, movement −11 to −13, ambience −14 to −18.

Then `python build_timeline.py <project>` folds the cues into the timeline and `render.py` mixes them.

## Rules

1. **8–14 cues for a 60 s video, 5–8 for 30 s.** Silence is the style. If you can't name what makes the sound on screen, cut the cue.
2. **Literal only:** what the picture shows — a sword, a door, a coin, a crowd, hooves, rain, a match, a gunshot (off-screen), paper, a bell. Never a riser, sting, swoosh-transition or meme sound.
3. One cue on the **payload word** of the hook, one on the **climax**, one on the **kicker beat** at most. The rest are scene sounds.
4. Never two cues inside 0.4 s. Never a cue over a quoted line of dialogue.
5. Ambience (crowd, rain, wind) runs 2–4 s under a wide shot at −14 to −18 dB and then stops; it does not run the whole video.
6. Check the result by ear-proxy: `quick_check.py` reports the mix loudness. The voice must stay the loudest thing; the full mix sits at about −17.5 LUFS.
