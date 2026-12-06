"""Rockall - scene script (9:16). Beats are locked to words.json (forced alignment of the supplied voiceover)."""
import sys, math, json
sys.path.insert(0, '../../engine')
from geostory.helpers import *

ROCK = [-13.6886, 57.5967]
KST = [-8.58, 57.81]        # St Kilda (Hirta/Soay)
UIST = [-7.38, 57.30]       # South Uist missile range coast
HARRIS = [-6.95, 57.85]     # Western Isles
IRE = [-9.95, 53.95]        # west coast of Ireland (Mayo)
FAR = [-6.95, 62.05]        # Faroe Islands (Danish)
ICE = [-18.7, 63.75]        # south coast of Iceland
HATTON = [-15.9, 58.0]      # Hatton-Rockall seabed plateau (zone centre, schematic)
SCOT = [-4.9, 57.35]

NT, RR, RC = G('natl'), G('rockr'), G('rockc')
ROT1 = 1.5708
ROT2 = -1.5708   # east-west lines run up/down in the portrait frame   # camera roll that makes a west-heading vessel run up the portrait frame
FAR = NT.land(*FAR, 0.0); ICE = NT.land(*ICE, 6.0); IRE = NT.land(*IRE, 2.0); HARRIS = NT.land(*HARRIS, 0.5); UKP = NT.land(-5.2, 57.3, 12.0)
print('FAR', FAR, 'ICE', ICE, 'IRE', IRE, 'HARRIS', HARRIS, 'UKP', UKP)
def rc(dx, dy):
    """metres east / south of the rock centre -> lon/lat (rock close-up plate)."""
    return [ROCK[0] + dx / (111320 * math.cos(math.radians(ROCK[1]))), ROCK[1] - dy / 110574]
def on_rock(dx, dy, depth=.0012): p = rc(dx, dy); return RC.land(p[0], p[1], depth)

st = Story()
shots = st.shots; S = st.S
Z = 'zoom'; WH = 'whip'

# ===================================================================== 1a  0.0-1.7  "In 1955, ..."
shots.append({"type": "map", "t0": 0, "t1": 1.7, "plate": "natw",
 "camera": [cam(0, [-6.5, 60.8], 1500, -.26, .5, .1), cam(1.0, [-11.2, 58.4], 800, .04, .52, -.06), cam(1.7, [-12.6, 57.9], 500, .12, .5, .05)],
 "layers": [date(.15, 1.7, "1955"), {"type": "marker", "lonlat": ROCK, "t0": 1.0, "t1": 1.7, "color": [240, 236, 228]}]})
S(0.0, 'whoosh_big', .55); S(.25, 'gull', .22); S(1.0, 'pop', .3)

# ===================================================================== 1b  1.7-5.07  ship -> heli -> flight   "three servicemen and a naturalist were flown out to a rock"
A = [-13.145, 57.628]; B = [-13.178, 57.624]
def ship_at(t): u = (t - 1.7) / 2.9; return [A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u]
deck = lambda t, dx=0.0, dy=0.0: [ship_at(t)[0] + .067 + dx, ship_at(t)[1] + dy]
HELI_UP = 3.75
heli_keys = [K(1.7, deck(1.7)), K(HELI_UP - .1, deck(HELI_UP - .1), ease='lin'), K(4.35, [-13.33, 57.627], ease='in'), K(5.07, [-13.64, 57.601], ease='out')]
men = [("officer", [-.080, .0030], 2.0, "talk"), ("marine", [-.056, -.0030], 2.25, "idle"), ("marine", [-.034, .0030], 2.55, "idle"), ("naturalist", [-.104, -.0030], 2.98, "smile")]
actors1b = [veh("ship", "warship", 12, [K(1.7, A), K(4.6, B, ease='lin')], show=[1.7, 5.07], wake=False, label="HMS VIDAL", label_show=[2.0, 3.6], label_k=.62, label_size=28),
            veh("heli", "heli", 4.4, heli_keys, show=[1.7, 5.07], wake=False, rotor=[2.7, 3.5], rotor_k=.58, alt_keys=[[HELI_UP - .35, 0], [HELI_UP + .35, .55], [4.4, .7], [5.07, .55]])]
for i, (cid, off, t_in, state) in enumerate(men):
    p0 = deck(t_in, off[0], off[1]); hp = deck(HELI_UP - .5)
    actors1b.append(char(f"m{i}", cid, 2.5, [K(t_in, p0), K(3.0 + i * .12, p0), K(3.55 + i * .06, [hp[0] + .0018 * (i - 1.5), hp[1] + .0008 * (i % 2)], ease='io')], show=[t_in, 3.75 + i * .04], states=[{"t": t_in, "state": state}], walk_thresh=.1, dust=False))
shots.append({"type": "map", "t0": 1.7, "t1": 5.07, "plate": "rockr",
 "camera": [cam(1.7, [-13.19, 57.634], 30, ROT1, .5, .08), cam(3.4, [-13.205, 57.630], 22, ROT1 + .1, .54, -.05), cam(4.15, follow="heli", off=[-1.5, 0], km=26, rot=ROT1 + .15, pitch=.52, yaw=-.08), cam(5.07, follow="heli", off=[-3, 0], km=44, rot=ROT1 + .1, pitch=.5, yaw=.06)],
 "actors": actors1b,
 "fx": [{"type": "downwash", "actor": "heli", "radius_km": 3.2, "t0": 3.0, "t1": 4.3}],
 "layers": []})
S(1.75, 'wave_soft', .35); S(2.0, 'pop', .3); S(2.25, 'pop', .25); S(2.55, 'pop', .25); S(2.98, 'pop', .3); S(2.7, 'engine', .35)
S(3.1, 'heli', .6); S(3.55, 'steps', .22); S(4.1, 'whoosh', .35)

# ===================================================================== 1c  5.07-6.62  "in the North Atlantic"
shots.append({"type": "map", "t0": 5.07, "t1": 6.62, "plate": "natw",
 "camera": [cam(5.07, [-14.8, 57.2], 520, -.3, .5, .1), cam(6.62, [-14.6, 56.5], 1400, .16, .44, -.06)],
 "layers": [{"type": "label", "lonlat": [-17.5, 55.2], "text": "NORTH ATLANTIC", "t0": 5.4, "t1": 6.62, "size": 34}, {"type": "marker", "lonlat": ROCK, "t0": 5.1, "t1": 6.62, "color": [240, 236, 228]}],
 "fx": [{"type": "zone", "lonlat": ROCK, "radius_km": 55, "t0": 5.2, "t1": 6.62, "fill_a": .10}]})
S(5.07, 'whoosh', .35); S(5.35, 'riser', .3)

# ===================================================================== 2  6.62-9.35  "Their mission: claim it for Britain."
LEDGE = on_rock(-8.2, 2.0, .0004); RK_TOP = on_rock(-1.5, -7.0, .0012); TOP2 = on_rock(5.2, 0.0, .0012); TOP3 = on_rock(0.0, 7.6, .0012)
print('crew', LEDGE, RK_TOP, TOP2, TOP3)
heli2 = [K(6.62, rc(240, -90)), K(7.5, rc(14, -9), ease='out'), K(8.45, rc(14, -9)), K(9.35, rc(130, -50), ease='in')]
heli_a = lambda show: veh("heli", "heli", .017, heli2, show=show, wake=False, rotor=[0, 1], rotor_k=.58, alt_keys=[[6.62, .8], [8.45, .6], [9.35, 1.0]])
shots.append({"type": "map", "t0": 6.62, "t1": 7.55, "plate": "rockm",
 "camera": [cam(6.62, ROCK, .62, -.3, .5, .1), cam(7.55, rc(0, 0), .24, .06, .52, -.04)],
 "actors": [dict(heli_a([6.62, 7.55]), length_km=.03)],
 "fx": [{"type": "swell", "lonlat": ROCK, "radius_km": .0165, "t0": 6.62, "t1": 7.55, "period": 2.4, "rings": 3, "width": 4}], "layers": []})
shots.append({"type": "map", "t0": 7.55, "t1": 9.35, "plate": "rockc",
 "camera": [cam(7.55, rc(0, 0), .13, .06, .55, -.06), cam(9.35, rc(-2, 0), .092, .2, .54, .06)],
 "actors": [heli_a([7.55, 9.35]),
            char("o", "officer", .0085, [K(7.7, LEDGE)], show=[7.7, 9.35], states=[{"t": 7.7, "state": "cheer"}, {"t": 8.6, "state": "talk"}], dust=False),
            char("m1", "marine", .0085, [K(7.8, RK_TOP)], show=[7.8, 9.35], states=[{"t": 7.8, "state": "idle"}], dust=False),
            char("m2", "marine", .0085, [K(7.9, TOP2)], show=[7.9, 9.35], states=[{"t": 7.9, "state": "idle"}], dust=False),
            char("n", "naturalist", .0085, [K(8.0, TOP3)], show=[8.0, 9.35], states=[{"t": 8.0, "state": "smile"}], dust=False)],
 "fx": [{"type": "swell", "lonlat": ROCK, "radius_km": .0165, "t0": 7.55, "t1": 9.35, "period": 2.4, "rings": 3, "width": 4}, {"type": "downwash", "lonlat": rc(14, -9), "radius_km": .016, "t0": 7.55, "t1": 8.8}],
 "layers": [{"type": "mbubble", "lonlat": ROCK, "icon": "flag:uk", "dx": 0, "dy": -.22, "r": .095, "tail": [0, 1], "t0": 8.33, "t1": 9.35}]})
S(6.62, 'whoosh', .4); S(6.7, 'heli', .6); S(7.75, 'pop', .3); S(7.85, 'pop', .25); S(7.95, 'pop', .25); S(8.05, 'pop', .25); S(8.35, 'chime', .3); S(8.0, 'wave_soft', .3)

# ===================================================================== 3  9.35-11.9  "It's called Rockall, a lump of granite"
shots.append({"type": "map", "t0": 9.35, "t1": 11.9, "plate": "rockc",
 "camera": [cam(9.35, rc(-2, 0), .095, .2, .54, .06), cam(10.6, rc(0, 2), .07, -.1, .58, -.08), cam(11.9, rc(1, 3), .056, -.32, .6, .06)],
 "spotlight": [{"t0": 11.15, "ramp": .6, "target": {"point": ROCK, "radius_km": .016}, "dim": .72, "boost": 1.12}],
 "actors": [char("o", "officer", .0085, [K(9.35, LEDGE)], show=[9.35, 11.9], states=[{"t": 9.35, "state": "talk"}], dust=False),
            char("m1", "marine", .0085, [K(9.35, RK_TOP)], show=[9.35, 11.9], states=[{"t": 9.35, "state": "idle"}, {"t": 10.9, "state": "smile"}], dust=False),
            char("m2", "marine", .0085, [K(9.35, TOP2)], show=[9.35, 11.9], states=[{"t": 9.35, "state": "idle"}], dust=False),
            char("n", "naturalist", .0085, [K(9.35, TOP3)], show=[9.35, 11.9], states=[{"t": 9.35, "state": "smile"}, {"t": 11.35, "state": "point"}], dust=False)],
 "fx": [{"type": "swell", "lonlat": ROCK, "radius_km": .0165, "t0": 9.35, "t1": 11.9, "period": 2.4, "rings": 3, "width": 4}, {"type": "ripple", "lonlat": ROCK, "t0": 11.25, "dur": 1.2, "radius_km": .03, "rings": 2, "color": [236, 232, 220]}],
 "layers": [{"type": "label", "lonlat": ROCK, "text": "ROCKALL", "t0": 9.85, "t1": 11.9, "size": 38, "dy": -250}]})
S(9.4, 'wave_soft', .3); S(9.85, 'pop', .35); S(11.3, 'riser', .3)

# ===================================================================== 4  11.9-14.9  "about 300 kilometres west of St Kilda"
shots.append({"type": "map", "t0": 11.9, "t1": 14.9, "plate": "natl",
 "camera": [cam(11.9, ROCK, 140, ROT2, .5, .1), cam(12.9, [-11.15, 57.7], 330, ROT2 + .08, .52, -.06), cam(14.9, [-11.0, 57.7], 300, ROT2 + .14, .5, .05)],
 "layers": [{"type": "marker", "lonlat": ROCK, "t0": 12.0, "t1": 14.9, "color": [240, 236, 228]},
            {"type": "marker", "lonlat": KST, "t0": 13.55, "t1": 14.9, "color": [240, 236, 228]},
            {"type": "measure", "a": ROCK, "b": KST, "text": "300 km", "t0": 12.35, "t1": 14.9, "size": 42},
            {"type": "label", "lonlat": KST, "text": "ST KILDA", "t0": 13.65, "t1": 14.9, "size": 34, "dy": -70},
            {"type": "label", "lonlat": ROCK, "text": "ROCKALL", "t0": 12.1, "t1": 14.9, "size": 34, "dy": 74}]})
S(11.9, 'whoosh_big', .45); S(12.4, 'tick', .35); S(13.2, 'tick', .3); S(13.55, 'ding', .3); S(13.7, 'gull', .18)

# ===================================================================== 5  14.9-18.33  waves  "nobody can live there for long. So why bother?"
shots.append({"type": "map", "t0": 14.9, "t1": 18.33, "plate": "rockc",
 "camera": [cam(14.9, rc(0, 6), .1, -.15, .62, .1), cam(16.1, rc(0, 2), .075, .12, .6, -.12), cam(17.2, rc(0, 0), .068, .26, .56, .05), cam(18.33, rc(0, -1), .062, .1, .54, -.04)],
 "shakes": [{"t": 15.75, "dur": .55, "amp": 16}, {"t": 16.45, "dur": .6, "amp": 20}],
 "actors": [char("o", "officer", .0085, [K(14.9, LEDGE)], show=[14.9, 18.33], states=[{"t": 14.9, "state": "worried"}, {"t": 16.95, "state": "think"}], shakes=[{"t": 15.8, "dur": .5}, {"t": 16.5, "dur": .5}], dust=False),
            char("m1", "marine", .0085, [K(14.9, RK_TOP)], show=[14.9, 18.33], states=[{"t": 14.9, "state": "worried"}], shakes=[{"t": 15.8, "dur": .5}, {"t": 16.5, "dur": .6}], dust=False),
            char("m2", "marine", .0085, [K(14.9, TOP2)], show=[14.9, 18.33], states=[{"t": 14.9, "state": "idle"}, {"t": 15.7, "state": "worried"}], jumps=[{"t": 15.8, "dur": .3, "h": .1}], dust=False),
            char("n", "naturalist", .0085, [K(14.9, TOP3)], show=[14.9, 18.33], states=[{"t": 14.9, "state": "idle"}, {"t": 15.9, "state": "shock"}], shakes=[{"t": 16.5, "dur": .5}], dust=False)],
 "fx": [{"type": "swell", "lonlat": ROCK, "radius_km": .0165, "t0": 14.9, "t1": 18.33, "period": 1.45, "rings": 4, "width": 6}],
 "layers": [{"type": "mbubble", "lonlat": ROCK, "icon": "qmark", "dx": .08, "dy": -.2, "r": .095, "tail": [-1, 1], "t0": 17.0, "t1": 18.33}]})
S(14.9, 'swell', .55); S(15.55, 'crash', .65); S(16.2, 'wind_gust', .3); S(16.25, 'crash', .75); S(17.0, 'pop', .35); S(15.2, 'gull', .2)

# ===================================================================== 6  18.33-24.5  Cold War
trawl = [K(18.33, [-15.9, 59.0]), K(20.0, [-14.4, 58.0], ease='out'), K(21.0, [-13.5, 57.76], ease='out'), K(24.5, [-13.42, 57.73], ease='lin')]
TRP = [-13.42, 57.73]
shots.append({"type": "map", "t0": 18.33, "t1": 24.5, "plate": "natl",
 "camera": [cam(18.33, [-10.5, 57.7], 520, ROT2 + .12, .5, .1), cam(20.2, [-12.7, 57.8], 260, ROT2 + .02, .54, -.06), cam(22.4, [-13.1, 57.78], 190, ROT2 - .06, .56, .04), cam(23.1, [-10.9, 57.6], 480, ROT2 + .1, .5, .08), cam(24.5, [-9.9, 57.65], 420, ROT2 + .16, .48, -.04)],
 "layers": [date(18.4, 24.5, "COLD WAR"),
            {"type": "label", "lonlat": UIST, "text": "SOUTH UIST", "t0": 19.0, "t1": 24.5, "size": 30, "dy": 150},
            {"type": "mbubble", "lonlat": TRP, "icon": "binoc", "dx": -.13, "dy": -.02, "r": .1, "tail": [1, 1], "t0": 21.5, "t1": 22.95}],
 "actors": [veh("trawl", "trawler", 52, trawl, show=[18.33, 24.5], wake=True),
            dict(flag("su", "su", 26, TRP, [20.6, 24.5], [20.6, 21.2]), attach="trawl", offset_km=[8, 0], keys=[K(20.6, [0, 0])]),
            {"id": "spy", "kind": "char", "char": "spy", "size_km": 24, "attach": "trawl", "offset_km": [-9, 3], "keys": [K(20.3, [0, 0])], "show": [20.43, 22.95], "walk_thresh": 1e9, "states": [{"t": 20.43, "state": "idle"}, {"t": 21.3, "state": "think"}], "dust": False},
            veh("missile", "missile", 40, [K(22.95, UIST), K(23.2, [-7.6, 57.36], ease='in'), K(24.3, [-11.2, 57.88], ease='lin')], show=[22.95, 24.35], wake=False)],
 "fx": [{"type": "trail", "actor": "missile", "style": "smoke", "t0": 22.95, "t1": 24.4, "len": 1.4, "n": 20, "width_km": 11},
        {"type": "zone", "lonlat": UIST, "radius_km": 26, "t0": 22.8, "t1": 24.0, "fill_a": .12},
        {"type": "explosion", "lonlat": UIST, "t0": 22.95, "size_km": 18, "seed": 4, "dur": 1.6, "style": "dust"},
        {"type": "ripple", "lonlat": [-11.2, 57.88], "t0": 24.3, "dur": 1.2, "radius_km": 38, "color": [236, 232, 220]}]})
S(18.33, 'whoosh_big', .5); S(19.05, 'tick', .3); S(19.7, 'riser', .25); S(20.2, 'engine', .3); S(20.45, 'zap_in', .35); S(20.65, 'flag_snap', .3); S(21.5, 'pop', .35); S(22.9, 'launch', .7); S(23.15, 'missile', .35); S(24.3, 'splash', .35)

# ===================================================================== 7  24.5-28.9  flag, plaque, Queen's name
PLAQ = on_rock(-9.0, 4.2, .0003); FLAGP = on_rock(1.5, -3.5, .0015); OFFP = on_rock(-6.0, 2.0, .001); MAR1 = on_rock(-7.2, 5.0, .0005)
shots.append({"type": "map", "t0": 24.5, "t1": 28.9, "plate": "rockc",
 "camera": [cam(24.5, rc(0, 0), .1, .36, .54, .1), cam(25.9, rc(-2, 1), .062, .04, .58, -.1), cam(27.2, rc(-5, 3), .052, -.2, .6, .08), cam(28.9, rc(-2, 1), .075, -.34, .55, -.04)],
 "actors": [char("o", "officer", .0085, [K(24.5, OFFP), K(26.8, OFFP)], show=[24.5, 28.9], states=[{"t": 24.5, "state": "talk"}, {"t": 27.1, "state": "salute"}], dust=False),
            char("m1", "marine", .0085, [K(24.5, on_rock(-1, -2)), K(25.1, FLAGP, ease='io'), K(26.0, FLAGP), K(26.4, MAR1, ease='io')], show=[24.5, 28.9], states=[{"t": 24.5, "state": "idle"}, {"t": 25.2, "state": "point"}, {"t": 26.0, "state": "idle"}, {"t": 26.6, "state": "think"}], jumps=[{"t": 26.65, "dur": .16, "h": .07}, {"t": 26.95, "dur": .16, "h": .07}, {"t": 27.25, "dur": .16, "h": .07}], dust=False),
            char("m2", "marine", .0085, [K(24.5, TOP2)], show=[24.5, 28.9], states=[{"t": 24.5, "state": "idle"}, {"t": 27.1, "state": "salute"}], dust=False),
            char("n", "naturalist", .0085, [K(24.5, TOP3)], show=[24.5, 28.9], states=[{"t": 24.5, "state": "smile"}, {"t": 27.3, "state": "cheer"}], jumps=[{"t": 27.6, "dur": .4, "h": .12}], dust=False),
            flag("uk1", "uk", .0085, FLAGP, [24.9, 28.9], [25.0, 26.0]),
            prop("plaque", "plaque", .0034, PLAQ, [25.95, 28.9], ay=.9)],
 "fx": [{"type": "swell", "lonlat": ROCK, "radius_km": .0165, "t0": 24.5, "t1": 28.9, "period": 2.6, "rings": 3, "width": 4},
        {"type": "ripple", "lonlat": PLAQ, "t0": 26.0, "dur": .9, "radius_km": .0035, "rings": 2, "color": [236, 206, 128]},
        {"type": "zone", "lonlat": ROCK, "radius_km": .03, "t0": 27.45, "t1": 28.9, "fill_a": .13, "color": [236, 224, 190]}],
 "layers": [{"type": "label", "lonlat": PLAQ, "text": "HALL'S LEDGE", "t0": 26.2, "t1": 27.7, "size": 28, "dy": 150}]})
S(24.5, 'whoosh', .35); S(25.0, 'rope', .4); S(25.5, 'flag_snap', .35); S(25.97, 'pop', .35)
for tt in (26.68, 26.98, 27.28): S(tt, 'hammer', .6)
S(27.45, 'riser', .35); S(27.6, 'chime', .3)

# ===================================================================== 8  28.9-32.55  1972 -> Scotland
shots.append({"type": "map", "t0": 28.9, "t1": 32.55, "plate": "natl",
 "camera": [cam(28.9, ROCK, 90, -.25, .5, .1), cam(29.9, [-11.2, 58.0], 520, .08, .52, -.06), cam(31.4, [-9.6, 57.8], 600, .22, .5, .08), cam(32.55, [-9.2, 57.5], 640, .1, .48, -.04)],
 "actors": [flag("fuk", "uk", 70, ROCK, [29.1, 31.45], [29.2, 29.9]), flag("fsc", "sc", 70, ROCK, [31.5, 32.55], [31.5, 32.0])],
 "layers": [date(29.0, 32.55, "1972"),
            {"type": "route", "points": [ROCK, HARRIS], "curve": .1, "t0": 30.4, "t1": 31.4, "color": [246, 241, 232], "width": 4, "dash": 18},
            {"type": "mbubble", "lonlat": [-10.4, 57.9], "icon": "scroll", "dx": 0, "dy": -.2, "r": .09, "tail": [0, 1], "t0": 30.7, "t1": 32.0},
            {"type": "label", "lonlat": SCOT, "text": "SCOTLAND", "t0": 31.5, "t1": 32.55, "size": 36, "dy": 0}],
 "fx": [{"type": "ripple", "lonlat": ROCK, "t0": 31.55, "dur": 1.4, "radius_km": 60, "rings": 3, "color": [236, 232, 220]}]})
S(28.9, 'whoosh_big', .45); S(29.2, 'flag_snap', .35); S(30.6, 'paper', .5); S(30.8, 'pop', .3); S(31.5, 'flag_snap', .4); S(31.55, 'chime', .3)

# ===================================================================== 9  32.55-34.5  Ireland
FISH = IRE; FISHER = NT.land(-9.3, 53.8, 10.0)
shots.append({"type": "map", "t0": 32.55, "t1": 34.5, "plate": "natl",
 "camera": [cam(32.55, [-10.2, 56.4], 560, -.1, .5, .1), cam(33.5, [-10.6, 55.9], 640, .06, .54, -.06), cam(34.5, [-10.6, 55.9], 700, .14, .5, .04)],
 "actors": [flag("fsc", "sc", 60, ROCK, [32.55, 34.5]), flag("fie", "ie", 56, FISH, [32.8, 34.5], [32.8, 33.3]),
            char("fisher", "fisher", 21, [K(32.9, FISHER)], show=[32.9, 34.5], states=[{"t": 32.9, "state": "idle"}, {"t": 33.12, "state": "angry"}], shakes=[{"t": 33.3, "dur": .8}], dust=False)],
 "layers": [{"type": "route", "points": [FISH, ROCK], "curve": .1, "t0": 33.1, "t1": 34.1, "color": [246, 241, 232], "width": 4, "dash": 18},
            {"type": "mbubble", "lonlat": [-12.0, 56.0], "icon": "cross", "dx": 0, "dy": -.17, "r": .09, "tail": [0, 1], "t0": 33.55, "t1": 34.5}],
 "fx": [{"type": "ripple", "lonlat": FISH, "t0": 33.3, "dur": 1.2, "radius_km": 60, "rings": 3, "color": [236, 232, 220]}]})
S(32.55, 'whoosh', .4); S(32.85, 'flag_snap', .35); S(33.15, 'zap_in', .35); S(33.5, 'thud', .4); S(33.55, 'pop', .3)

# ===================================================================== 10  34.5-38.0  Denmark & Iceland / seabed
shots.append({"type": "map", "t0": 34.5, "t1": 37.97, "plate": "natw",
 "camera": [cam(34.5, [-11.0, 60.2], 1500, .12, .5, .1), cam(35.6, [-12.8, 61.6], 1500, -.14, .52, -.08), cam(37.0, [-14.6, 59.8], 1150, .05, .5, .06), cam(37.97, [-15.0, 58.8], 900, .22, .48, -.04)],
 "actors": [flag("fdk", "dk", 190, FAR, [34.75, 37.97], [34.8, 35.5]), flag("fis", "is", 190, ICE, [35.3, 37.97], [35.35, 36.0])],
 "layers": [{"type": "route", "points": [FAR, HATTON], "curve": .12, "t0": 35.7, "t1": 36.6, "color": [246, 241, 232], "width": 4, "dash": 18},
            {"type": "route", "points": [ICE, HATTON], "curve": -.12, "t0": 35.9, "t1": 36.7, "color": [246, 241, 232], "width": 4, "dash": 18},
            {"type": "label", "lonlat": HATTON, "text": "SEABED", "t0": 36.95, "t1": 37.97, "size": 36, "dy": 0}],
 "fx": [{"type": "zone", "lonlat": HATTON, "radius_km": 170, "t0": 36.85, "t1": 37.97, "fill_a": .14, "color": [226, 238, 246]}]})
S(34.5, 'whoosh_big', .45); S(34.8, 'flag_snap', .35); S(35.35, 'flag_snap', .35); S(35.7, 'zap_in', .3); S(35.9, 'zap_in', .3); S(36.85, 'riser', .4); S(37.05, 'chime', .3)

# ===================================================================== 11  37.97-45.0  1985 box
VET = on_rock(-6.0, 5.2, .0006); POD = on_rock(-7.0, 3.6, .0004); VET2 = on_rock(-3.8, 5.0, .0008); WALK0 = on_rock(2.0, -4.0, .001)
shots.append({"type": "map", "t0": 37.97, "t1": 45.0, "plate": "rockc",
 "camera": [cam(37.97, rc(0, 0), .13, -.25, .5, .1), cam(40.2, rc(-4, 3), .066, .1, .56, -.08), cam(42.4, rc(-5, 3), .05, -.12, .6, .06), cam(45.0, rc(-2, 1), .088, .18, .52, -.05)],
 "shakes": [{"t": 41.9, "dur": .6, "amp": 14}, {"t": 42.9, "dur": .7, "amp": 18}],
 "actors": [char("v", "veteran", .0085, [K(38.9, WALK0), K(39.9, VET, ease='io'), K(42.0, VET), K(42.6, VET2, ease='io')], show=[38.9, 45.0], states=[{"t": 38.9, "state": "smile"}, {"t": 40.2, "state": "point"}, {"t": 41.1, "state": "idle"}, {"t": 42.3, "state": "worried"}, {"t": 43.6, "state": "smile"}, {"t": 44.0, "state": "cheer"}], shakes=[{"t": 41.95, "dur": .5}, {"t": 42.95, "dur": .6}], jumps=[{"t": 44.2, "dur": .4, "h": .1}], dust=False),
            prop("pod", "pod", .0075, POD, [40.8, 45.0], ay=.9),
            flag("ukp", "uk", .0085, on_rock(-6.0, 1.2, .0004), [43.9, 45.0], [43.95, 44.6])],
 "fx": [{"type": "swell", "lonlat": ROCK, "radius_km": .0165, "t0": 37.97, "t1": 45.0, "period": 1.9, "rings": 3, "width": 5},
        {"type": "ripple", "lonlat": POD, "t0": 40.85, "dur": .9, "radius_km": .006, "rings": 2, "color": [236, 224, 190]}],
 "layers": [date(38.1, 45.0, "1985"), {"type": "stat", "from": 0, "to": 40, "suffix": " days", "dur": 1.1, "pos": [.5, .19], "t0": 42.3, "t1": 45.0, "size": 54}]})
S(37.97, 'whoosh', .35); S(38.9, 'wave_soft', .3); S(39.3, 'steps', .3); S(40.8, 'creak', .5); S(40.85, 'pop', .35); S(41.35, 'hammer', .35); S(41.55, 'hammer', .3)
S(41.9, 'wind_gust', .4); S(42.0, 'swell', .5); S(42.85, 'crash', .7)
for i in range(7): S(42.3 + i * .16, 'tick', .22)
S(43.5, 'ding', .3); S(43.95, 'flag_snap', .4); S(44.2, 'chime', .3)

# ===================================================================== 12  45.0-50.7  2019 zone / Irish boats
NM12 = 22.2
pat = [K(45.0, [-11.2, 57.95]), K(46.4, [-13.02, 57.66], ease='out'), K(49.2, [-13.1, 57.6], ease='lin'), K(50.7, [-12.7, 57.5], ease='io')]
tr_k = [[K(46.6, [-15.0, 57.35]), K(47.5, [-14.2, 57.46], ease='out'), K(49.45, [-13.96, 57.52], ease='lin'), K(50.7, [-16.0, 56.7], ease='io')],
        [K(46.8, [-14.9, 58.05]), K(47.7, [-14.15, 57.8], ease='out'), K(49.45, [-13.93, 57.71], ease='lin'), K(50.7, [-15.9, 58.7], ease='io')],
        [K(47.0, [-13.2, 56.9]), K(47.9, [-13.35, 57.25], ease='out'), K(49.45, [-13.45, 57.5], ease='lin'), K(50.7, [-13.8, 55.9], ease='io')]]
tr_act = []
for i, k in enumerate(tr_k):
    tr_act += [veh(f"tr{i}", "trawler", 12.5, k, show=[k[0]['t'], 50.7], wake=True), flag(f"ire{i}", "ie", 4.6, k[0]['lonlat'], [k[0]['t'], 50.7]),
               {"id": f"fi{i}", "kind": "char", "char": "fisher", "size_km": 4.8, "attach": f"tr{i}", "offset_km": [-2.2, 0.9], "keys": [K(k[0]['t'], [0, 0])], "show": [k[0]['t'] + .1, 50.7], "walk_thresh": 1e9, "states": [{"t": k[0]['t'], "state": "idle"}, {"t": 49.6, "state": "worried"}], "dust": False}]
    tr_act[-2]['attach'] = f"tr{i}"; tr_act[-2]['offset_km'] = [2.2, 0]; tr_act[-2]['kind'] = 'flag'; tr_act[-2]['keys'] = [K(k[0]['t'], [0, 0])]
shots.append({"type": "map", "t0": 45.0, "t1": 50.7, "plate": "rockr",
 "camera": [cam(45.0, ROCK, 140, -.3, .5, .1), cam(46.4, [-13.6, 57.62], 66, .06, .56, -.08), cam(48.4, [-13.6, 57.58], 60, .22, .54, .06), cam(50.7, [-13.8, 57.5], 110, -.1, .46, -.05)],
 "actors": [veh("pat", "warship", 15, pat, show=[45.0, 50.7], label="SCOTTISH PATROL", label_show=[46.3, 47.6], label_k=.6, label_size=26),
            {"id": "off", "kind": "char", "char": "official", "size_km": 5.4, "attach": "pat", "offset_km": [2.0, 0], "keys": [K(45.0, [0, 0])], "show": [46.0, 50.7], "walk_thresh": 1e9, "states": [{"t": 46.0, "state": "talk"}, {"t": 49.5, "state": "angry"}], "dust": False},
            flag("fscp", "sc", 6.0, ROCK, [45.9, 50.7], [45.95, 46.5])] + tr_act,
 "layers": [date(45.1, 50.7, "2019"),
            {"type": "label", "lonlat": [-13.35, 57.37], "text": "12 NAUTICAL MILES", "t0": 46.7, "t1": 48.2, "size": 28, "dy": 0},
            {"type": "mbubble", "lonlat": [-14.2, 57.4], "icon": "fish", "dx": 0, "dy": -.17, "r": .09, "tail": [0, 1], "t0": 48.15, "t1": 49.5},
            {"type": "mbubble", "lonlat": [-13.69, 57.6], "icon": "cross", "dx": .0, "dy": -.2, "r": .09, "tail": [0, 1], "t0": 49.6, "t1": 50.7}],
 "fx": [{"type": "zone", "lonlat": ROCK, "radius_km": NM12, "t0": 46.2, "t1": 50.7, "fill_a": .11, "color": [236, 232, 220]},
        {"type": "swell", "lonlat": ROCK, "radius_km": 1.2, "t0": 45.0, "t1": 50.7, "period": 2.4, "rings": 2, "width": 3, "spray": False}]})
S(45.0, 'whoosh', .4); S(45.1, 'tick', .25); S(46.2, 'riser', .4); S(46.4, 'engine', .35); S(46.6, 'engine', .3); S(47.0, 'splash', .25); S(47.3, 'pop', .3); S(48.15, 'pop', .3); S(48.3, 'gull', .18); S(49.55, 'thud', .45); S(49.65, 'zap_in', .3); S(49.9, 'engine', .35)

# ===================================================================== 13a  50.7-51.65  "One rock."
shots.append({"type": "map", "t0": 50.7, "t1": 51.65, "plate": "rockc",
 "camera": [cam(50.7, rc(0, 0), .24, .6, .5, .1), cam(51.65, rc(0, -1), .09, .26, .58, -.04)],
 "fx": [{"type": "swell", "lonlat": ROCK, "radius_km": .0165, "t0": 50.7, "t1": 51.65, "period": 2.0, "rings": 3, "width": 4}],
 "spotlight": [{"t0": 50.8, "ramp": .5, "target": {"point": ROCK, "radius_km": .016}, "dim": .72, "boost": 1.14}], "layers": []})
S(50.72, 'whoosh', .4); S(50.82, 'bell_c', .45)

# ===================================================================== 13b  51.65-56.3  Four countries / sea
UKF = HARRIS; flagpos = {"uk": UKP, "ie": IRE, "is": ICE, "dk": FAR}
FCOL = [236, 232, 220]
f_act = [flag("fk_uk", "uk", 190, UKP, [51.7, 56.3], [51.72, 52.2]), flag("fk_ie", "ie", 190, IRE, [52.0, 56.3], [52.02, 52.5]), flag("fk_is", "is", 190, ICE, [52.3, 56.3], [52.32, 52.8]), flag("fk_dk", "dk", 190, FAR, [52.6, 56.3], [52.62, 53.1])]
shots.append({"type": "map", "t0": 51.65, "t1": 56.35, "plate": "natw",
 "camera": [cam(51.65, [-11.2, 58.6], 560, -.2, .5, .1), cam(52.9, [-11.5, 59.3], 1250, .06, .5, -.06), cam(54.4, [-11.4, 59.2], 1450, .14, .46, .06), cam(56.35, [-11.2, 59.0], 1600, .22, .42, -.02)],
 "actors": f_act,
 "layers": [{"type": "marker", "lonlat": ROCK, "t0": 51.65, "t1": 56.35, "color": [240, 236, 228]},
            {"type": "route", "points": [UKP, ROCK], "curve": .12, "t0": 51.75, "t1": 52.3, "color": [246, 241, 232], "width": 4, "dash": 18},
            {"type": "route", "points": [IRE, ROCK], "curve": .12, "t0": 52.05, "t1": 52.6, "color": [246, 241, 232], "width": 4, "dash": 18},
            {"type": "route", "points": [ICE, ROCK], "curve": -.12, "t0": 52.35, "t1": 52.9, "color": [246, 241, 232], "width": 4, "dash": 18},
            {"type": "route", "points": [FAR, ROCK], "curve": .12, "t0": 52.65, "t1": 53.2, "color": [246, 241, 232], "width": 4, "dash": 18}],
 "fx": [{"type": "ripple", "lonlat": ROCK, "t0": 53.0, "dur": 2.6, "radius_km": 420, "rings": 4, "color": [226, 238, 246]},
        {"type": "zone", "lonlat": ROCK, "radius_km": 150, "t0": 52.95, "t1": 56.35, "fill_a": .08, "color": [226, 238, 246]}]})
S(51.66, 'whoosh_big', .45)
for tt, nm in ((51.72, 'bell_c'), (52.02, 'bell_e'), (52.32, 'bell_g'), (52.62, 'bell_hi')): S(tt, nm, .5); S(tt - .02, 'flag_snap', .25)
S(52.95, 'riser', .35); S(53.6, 'wave_soft', .25)

# ===================================================================== transitions
trans = [{"t": 1.7, "type": "zoom"}, {"t": 5.07, "type": "whip", "dir": 1}, {"t": 6.62, "type": "zoom"}, {"t": 11.9, "type": "whip", "dir": -1}, {"t": 14.9, "type": "zoom"}, {"t": 18.33, "type": "whip", "dir": 1},
         {"t": 24.5, "type": "zoom"}, {"t": 28.9, "type": "whip", "dir": -1}, {"t": 32.55, "type": "whip", "dir": 1}, {"t": 34.5, "type": "zoom"}, {"t": 37.97, "type": "whip", "dir": -1}, {"t": 45.0, "type": "zoom"}, {"t": 50.7, "type": "dip"}, {"t": 51.65, "type": "zoom"}]
st.transitions = trans
st.grade = [{"t0": 41.5, "t1": 44.9, "type": "cold", "amt": .5}]
st.save('scenes.json', fmt='9x16', exposure=1.22, tail=1.0, voice='voiceover.wav')
