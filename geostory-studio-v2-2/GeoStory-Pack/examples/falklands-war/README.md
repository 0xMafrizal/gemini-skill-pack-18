# Example project: "Falklands War" (9:16, 82 s)
This is the exact project the pack's showcase video was built from (minus the user's voiceover and the generated plates/frames).
It shows how a script becomes a scenes.json: every sentence has its own animated visual (actors, effects, camera moves).

To rebuild it you need your own voiceover of `script.txt` (the example timing in `words.json` matches a ~81.5 s read).
```bash
mkdir -p workspace/falklands-war && cp -r examples/falklands-war/* workspace/falklands-war/ && cd workspace/falklands-war
mkdir -p plates envs assets && cp island_icon.png assets/
# 1) maps (about 1-2 min each)
E=../../engine
python3 $E/geo/build_plate.py --name satl    --bbox -80 -64 -26 -36   --biome tundra   --water cold      --relief 0.9 --width 4096 --out plates
python3 $E/geo/build_plate.py --name falk    --bbox -68 -57 -52 -47   --biome tundra   --water cold      --relief 0.9 --width 3600 --out plates
python3 $E/geo/build_plate.py --name falkc   --bbox -63.2 -53.6 -55.8 -50.2 --biome tundra --water cold  --relief 0.9 --width 3600 --out plates
python3 $E/geo/build_plate.py --name sgeo    --bbox -41.5 -56.6 -33.0 -52.6 --biome arctic --water cold  --relief 1.4 --width 3600 --out plates
python3 $E/geo/build_plate.py --name atlantic --bbox -72 -60 26 56    --biome temperate --water temperate --relief 0.9 --width 4200 --out plates
# 2) cast + environment
node $E/characters/make_sprites.js characters.json characters
node $E/env3d/render_env.js envs/junta/spec.json envs/junta
# 3) scenes + render (put your voiceover.wav here first; recompute words.json with engine/tools/align_words.py if your timing differs)
python3 make_scenes.py
cd ../../engine && python3 -m geostory.build ../workspace/falklands-war/scenes.json --voice ../workspace/falklands-war/voiceover.wav --procs 4
```
If your voiceover timing differs, re-run `engine/tools/align_words.py` and adjust the times in make_scenes.py (they are tied to the spoken words).
