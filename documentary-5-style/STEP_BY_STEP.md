# archivereel step-by-step — for your own reference

Not for the viewer. This is the cheat sheet for how you personally run the workflow from a fresh idea to a finished YouTube-ready MP4. Keep this on screen in a second window while you work. Every step is numbered so you can see where you are.

## PHASE 1 — SCRIPT & SOURCES (upstream, ChatGPT or Claude.ai)

**1.** Open a fresh ChatGPT or Claude.ai chat. Copy the entire contents of `MASTER_PROMPT.md`. Paste. Hit send.

**2.** It replies with 8 niches, each scored on viral traction AND image availability. Pick one that scores 8+ on both. Reply with the niche name.

**3.** It replies with 10 ideas inside that niche, scored the same way. Scan for 9/10 and 10/10. Pick the one with the strongest hook and the best image-availability score. Reply with the number and title.

**4.** It asks for duration. For your first video with this plugin, start at **1 minute 30 seconds**. That's 230 words, renders in about 8 minutes, enough to show the full style but not a marathon. Reply: `1 minute 30 seconds`.

**5.** It writes the script as one paragraph with a word count at the bottom. Read it. If a part sounds flat, reply `rewrite the middle section with more sensory detail` or `cut 15 words from the hook`. Iterate until the whole thing is 9/10 or better.

**6.** Copy the final script, save it as `script.txt` in a new folder on your desktop called `my_doc/`.

**7.** Reply `next`. It produces three blocks:
   - **Block A — Fact-check report** with ✓ next to every claim. Scan for any ⚠. If any, ask for a rewrite of that sentence, then re-check.
   - **Block B — Image sources.** Each shot has `SAVE AS: <filename>.jpg`, a license tag (must be Public Domain, CC0, CC-BY, or PD-USGov — never Getty / Alamy / Shutterstock), a primary URL, a backup URL.
   - **Block C — Shot plan** with time ranges, beat recipes, and `💡 VINTAGE 2D` markers for beats to animate instead of photographing.

**8.** Copy Block B to a note. For each image:
   a. Open the primary URL.
   b. Download the highest resolution.
   c. **Rename it immediately** to the `SAVE AS:` filename.
   d. Save it into `my_doc/assets/`.
   If a link is dead, try the backup. If both are dead, reply to the chat `source dead for shot N` and it gives you two new links.

**9.** Save Block C as `shots.md` in `my_doc/`.

## PHASE 2 — VOICEOVER (ElevenLabs)

**10.** Go to elevenlabs.io. Log in. Click **Text to Speech**.

**11.** Paste `script.txt`. Pick a voice that matches documentary tone — deep, measured, male or female depending on the story. Click **Generate**. Wait 15–30 seconds.

**12.** Click **Download MP3**. Save as `voice.mp3` in `my_doc/`.

**13.** Your folder now has: `script.txt`, `shots.md`, `voice.mp3`, and `assets/` full of correctly named images. Everything the plugin needs.

## PHASE 3 — RENDER (Claude Code + archivereel plugin)

**14.** Open Claude Code. Point it at the `my_doc/` folder.

**15.** If archivereel isn't installed yet, drag `archivereel.plugin` into the chat and say `install this plugin`.

**16.** In a single message, drag in `script.txt`, `voice.mp3`, `shots.md`, and the whole `assets/` folder. Then type:

```
Use the archivereel-doc skill to make a documentary from these assets.
Run the setup gate, timing fit, and linter first.
Render all vintage 2D markers from the shot plan.
Target 1 minute 30 seconds, 16:9, 1080p.
Add the fact-check banner overlay on the first 4 seconds.
```

Hit send.

**17.** What happens next (so you know what's going on while it works):

   - **Setup gate** (~5 sec) — confirms Python, ffmpeg, Pillow, cv2, numpy, fonts. Fails loud if anything's missing.
   - **Timing fit** (~30 sec) — runs faster-whisper on the voiceover to get per-word timestamps. If whisper isn't installed, it falls back to silence detection. You'll see a note either way.
   - **Shot plan parse** (~5 sec) — reads `shots.md`, confirms every image in `assets/` matches a shot, flags any missing.
   - **Lint** (~2 sec) — runs the shot linter. Any hard block (image held > 6s, back-to-back same image, missing image, caption-fact mismatch) → it stops here and tells you exactly what to fix.
   - **Contact sheet** (~1 min) — renders 1 still per shot and tiles them into a single image. You'll see this. If any shot looks wrong, say `shot 5 looks wrong — swap the image for sophie_balcony.jpg` or `shot 8 — move the red circle to the date instead of the name`.
   - **Board full render** (~6–10 min for 90s video) — parallelised across CPU cores.
   - **Vintage inserts** (~2 min each) — one render per `💡` beat.
   - **Splice** (~30 sec) — swaps the vintage frames into the board MP4.
   - **Sound bed** (~15 sec) — synthesizes drone + pulse + SFX from the cue list.
   - **Mix and master** (~30 sec) — ducks the bed under the voice, loudnorms to -14 LUFS.

Total: **about 10–15 minutes** for a 90-second video.

**18.** It drops `final.mp4` into `my_doc/`. Watch it end to end. Check:
   - Every red mark lands on its spoken word.
   - No image held too long (none should feel static).
   - The vintage 2D insert feels like it belongs.
   - Audio sits at a comfortable level (not peaky, not quiet).
   - The fact-check banner shows for 4 seconds then fades.

**19.** If something needs a fix, say exactly what. Examples:
   - `shot 5 has a typo in the name tag — it should read "FRANZ FERDINAND" not "FRANS FERDINAND"`
   - `the vintage insert runs too long, shorten by 2 seconds`
   - `swap franz_ferdinand_portrait.jpg for the backup image`
   - `the year slate should say 1914 not 1941`
   - It re-renders only what's needed, not the whole thing.

## PHASE 4 — SHIP

**20.** Rename `final.mp4` to a sensible YouTube name (e.g. `how_one_bullet_started_wwi_1914.mp4`).

**21.** Upload to YouTube. Title from the master prompt's working title, or sharpen it. Thumbnail from the last-frame thumbnail quote (take a screenshot of the glitch end title).

**22.** Description: start with the fact-check line from Block A's bottom: *"Fact-checked: every claim verified against primary sources."* Then a one-sentence summary, then image credits for any CC-BY images from Block B.

**23.** Comment the word `animation` in response to anyone asking how it was made — hook for a future tutorial.

## QUICK-REFERENCE — COMMON FIXES

| Problem | Fix |
|---|---|
| "The script sounds dry" | Reply to the chat: `rewrite with more sensory detail — show don't tell, one physical image per sentence` |
| "Too many stats in a row" | Reply: `split that sentence — max two stats per sentence, intercut with imagery` |
| "An image source link is dead" | Reply: `source dead for shot N, give me two replacements` |
| "Plugin says image X is missing" | Check the filename in your `assets/` folder matches EXACTLY what the shot plan said (including underscores and extension) |
| "An image holds too long on screen" | The linter should have caught this — if you got past it, tell the plugin `shorten shot N to 5 seconds` |
| "The vintage animation is too fast / slow" | Say `slow the vintage insert at 0:38 by 20%` or `speed it up by 15%` |
| "Audio is too quiet after mastering" | Mastering targets -14 LUFS (YouTube's standard). If YouTube itself is playing it quiet, the issue is YouTube's own normalization — leave it. If it's in your own player, your player is low |
| "The whisper step failed" | The plugin will auto-fall-back to silence detection. Timing will be ~1 second off per 20 seconds of audio. Fine for a first draft |

## STOP CONDITIONS

Don't move past a phase if:
- Script word count is outside the allowed range (± 5% of target).
- Any claim in Block A still has ⚠ instead of ✓.
- Any image in Block B is from a non-free source.
- Any filename in `assets/` doesn't match a filename in the shot plan.
- The linter is blocking.

Each of these is cheaper to fix now than after the render.
