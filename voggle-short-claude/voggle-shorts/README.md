# Voggle Shorts (Claude skill)

Makes vertical history-story Shorts: photoreal AI period stills, cartoon eyes and mouths tracked onto the faces, one-word captions, cuts on every word, and sound effects.

## Install
1. Install **Python 3.10+** and **Node.js 18+**.
2. Copy this `voggle-shorts` folder into your Claude skills folder (`~/.claude/skills/voggle-shorts`).
3. Run the setup once from inside the folder:
   - Windows: `powershell -ExecutionPolicy Bypass -File setup\setup.ps1`
   - macOS / Linux: `bash setup/setup.sh`

## Use
Say: **"Voggle: give me topic ideas."** Then it stops at every step and waits for you:

1. 10 topic ideas -> you pick a number
2. it recommends a length; you pick 30 s, 50 s, 1 min, 90 s or long
3. it writes the script -> you approve it
4. it gives you a voice prompt and the voice script -> you make the voice-over (ElevenLabs or any tool) and upload the audio
5. it reads the timing off your audio and plans every shot -> you approve the plan
6. it posts every image prompt in its own code box -> you generate the images on your image site and upload them
7. it checks the images and builds a preview storyboard -> you approve
8. it renders the final MP4, adds sound effects, and writes your YouTube titles and description

Everything stays editable: ask for a slower shot, a different grade, a sound removed - it rebuilds from the project files.

Videos are saved in `~/Voggle Projects/`. Set `VOGGLE_PROJECTS` to use another folder.
