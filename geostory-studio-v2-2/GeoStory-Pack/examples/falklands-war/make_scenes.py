"""EXAMPLE SCENE SCRIPT (9:16 'Falklands War' demo, 82 s). Copy to workspace/<slug>/make_scenes.py and adapt.
Every line of the voiceover gets its own animated visual. Times come from words.json. Run:  python3 make_scenes.py"""
import sys, os
ENGINE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'engine')); sys.path.insert(0, ENGINE)
from geostory.helpers import *
FA, FC, SG, SA, AT = G('falk'), G('falkc'), G('sgeo'), G('satl'), G('atlantic')
IVORY = [246, 241, 232]; ICE = [196, 220, 236]; ROSE = [232, 198, 190]; CH = [222, 205, 176]
story = Story(); shots = story.shots; sfx = story.cues
def S(t, name, gain=.5): story.S(t, name, gain)

# ===== 1a 0-3.9 Argentina -> islands (480 km)
shots.append({"type": "map", "t0": 0, "t1": 3.9, "plate": "satl", "camera": [cam(0, [-67.5, -47.4], 1200, -.38, .34, .12), cam(1.8, [-64.2, -50.2], 950, .04, .5, -.06), cam(3.9, [-61.6, -51.2], 700, .22, .44, .08)], "clouds": [{"t0": 0, "t1": 3.0, "seed": 100, "cover": .55}],
 "layers": [{"type": "label", "lonlat": [-69.8, -48.6], "text": "ARGENTINA", "t0": 1.0, "t1": 3.9, "size": 34, "color": ICE}, {"type": "measure", "a": [-67.75, -49.85], "b": [-61.12, -51.03], "text": "480 km", "t0": .5, "t1": 3.9, "size": 46}]})
S(0.1, 'whoosh_big', .5); S(.55, 'ping' if False else 'sonar', .3)
# ===== 1b 3.9-6.4 London 12,000 km
FALK_C = [-58.6, -51.7]; LON = [-0.4, 51.0]
shots.append({"type": "map", "t0": 3.9, "t1": 6.4, "plate": "atlantic", "camera": [cam(3.9, [-52, -42], 3800, .1, .46, .08), cam(5.1, [-28, 0], 7600, -.28, .55, -.1), cam(6.4, [-14, 28], 7600, -.18, .5, .06)],
 "layers": [{"type": "route", "points": [FALK_C, LON], "via": [-38, 12], "t0": 4.0, "t1": 6.3, "color": IVORY, "width": 4, "dash": 20},
  {"type": "label", "lonlat": [-3.2, 56.4], "text": "LONDON", "t0": 5.7, "t1": 6.4, "size": 34, "color": IVORY},
  {"type": "label", "lonlat": [-58.5, -56.2], "text": "FALKLANDS", "t0": 4.0, "t1": 6.4, "size": 32, "color": IVORY}],
 "actors": [veh("jet1", "jet", 650, [K(4.0, FALK_C), K(6.3, LON, via=[-38, 12], ease='io')], show=[3.9, 6.4], wake=False, face='auto')],
 "fx": [{"type": "trail", "actor": "jet1", "style": "contrail", "t0": 4.0, "t1": 6.4, "len": 2.0, "n": 22, "width_km": 140}]})
shots[-1]['layers'].append({"type": "stat", "from": 0, "to": 12700, "suffix": " km", "dur": 1.3, "pos": [.5, .3], "t0": 4.3, "t1": 6.4, "size": 66, "label": "TO LONDON"})
S(3.9, 'whoosh', .5); S(4.3, 'tick', .4); S(4.6, 'jet', .5)
# ===== 1c 6.4-11.2 islands + sheep
sheep = FA.rand_land([-61.2, -52.4, -57.9, -51.1], 12, 3, depth=3, mind=14)
act = [prop(f"sh{i}", "sheep_walk", 17, p, [9.2 + i * .1, 11.2], grazing=True, flip=bool(i % 2)) for i, p in enumerate(sheep)]
shots.append({"type": "map", "t0": 6.4, "t1": 11.2, "plate": "falk", "camera": [cam(6.4, [-59.2, -51.2], 700, -.3, .5, .12), cam(8.6, [-59.6, -51.7], 440, .02, .46, .02), cam(11.2, [-59.6, -51.8], 330, .22, .4, -.08)],
 "spotlight": [{"t0": 6.6, "ramp": 1.2, "target": {"region": "Falkland"}, "dim": .62, "boost": 1.18}], "fx": [{"type": "sweep", "region": "Falkland", "t0": 6.7, "t1": 11.2, "color": [240, 228, 200], "period": 2.4, "width": 3}],
 "layers": [{"type": "label", "lonlat": [-59.6, -52.55], "text": "FALKLAND ISLANDS", "t0": 7.0, "t1": 11.2, "size": 34, "color": IVORY}], "actors": act})
S(6.4, 'whoosh', .4); S(7.0, 'pop', .35); S(9.3, 'bleat', .35); S(10.0, 'bleat', .3); S(10.45, 'bleat', .25)
# ===== 2 11.2-17 flags
ukF = FA.land(-58.55, -51.8, 2); arF = FA.land(-60.05, -51.8, 2); midA = FA.land(-59.2, -51.78, 2); eastS = FA.land(-58.2, -51.8, 3); westS = FA.land(-60.8, -51.9, 3)
shots.append({"type": "map", "t0": 11.2, "t1": 17.0, "plate": "falk", "camera": [cam(11.2, [-59.6, -51.7], 400, -.25, .48, .1), cam(13.6, [-59.3, -51.75], 250, .12, .52, -.1), cam(17.0, [-59.4, -51.75], 240, .35, .46, .08)],
 "spotlight": [{"t0": 11.2, "ramp": .6, "target": {"region": "Falkland"}, "dim": .66, "boost": 1.16}],
 "actors": [char("br", "rn_officer", 34, [K(11.2, eastS), K(12.0, ukF, ease='io'), K(13.8, ukF), K(14.5, arF, ease='io'), K(15.9, arF), K(16.6, ukF, ease='io')], states=[{"t": 12.9, "state": "angry"}, {"t": 13.7, "state": "talk"}, {"t": 15.4, "state": "angry"}], shakes=[{"t": 13.0, "dur": .6}, {"t": 15.5, "dur": .8}]),
            char("ar", "admiral", 34, [K(11.5, westS), K(12.6, arF, ease='io'), K(14.0, arF), K(14.6, ukF, ease='io'), K(16.0, ukF), K(16.7, arF, ease='io')], states=[{"t": 13.0, "state": "angry"}, {"t": 14.0, "state": "talk"}, {"t": 15.6, "state": "angry"}], shakes=[{"t": 13.2, "dur": .6}, {"t": 15.7, "dur": .8}]),
            flag("fuk1", "uk", 44, ukF, [12.0, 14.4], [12.0, 12.8]), flag("far1", "ar", 44, arF, [12.6, 14.6], [12.6, 13.4]), flag("far2", "ar", 44, ukF, [14.6, 16.5], [14.6, 15.3]), flag("fuk2", "uk", 44, arF, [14.8, 16.6], [14.8, 15.5])],
 "fx": [{"type": "ripple", "lonlat": ukF, "t0": 14.4, "dur": 1.5, "radius_km": 38, "color": IVORY}, {"type": "ripple", "lonlat": arF, "t0": 14.6, "dur": 1.5, "radius_km": 38, "color": IVORY}], "layers": [date(13.9, 17.0, "SINCE 1833")]})
S(11.4, 'pop', .3); S(12.3, 'flag', .35); S(12.9, 'flag', .35); S(14.5, 'whoosh', .35); S(14.7, 'whoosh', .35); S(15.2, 'flag', .3); S(15.7, 'flag', .3)
# ===== 3 17-21.6 war
shots.append({"type": "map", "t0": 17.0, "t1": 21.6, "plate": "falk", "camera": [cam(17.0, [-59.4, -51.75], 300, .5, .55, .14), cam(19.2, [-59.4, -51.8], 440, .15, .5, -.08), cam(21.6, [-59.5, -51.9], 400, -.1, .44, .06)],
 "spotlight": [{"t0": 17.0, "ramp": .4, "target": {"region": "Falkland"}, "dim": .5, "boost": 1.16}],
 "actors": [char("br", "rn_officer", 46, [K(17.0, ukF), K(17.01, ukF)], show=[17.0, 19.4], states=[{"t": 17.0, "state": "angry"}], shakes=[{"t": 17.2, "dur": 1.6}]), char("ar", "admiral", 46, [K(17.0, arF), K(17.01, arF)], show=[17.0, 19.4], states=[{"t": 17.0, "state": "angry"}], shakes=[{"t": 17.4, "dur": 1.6}]),
  veh("ukship", "warship", 100, [K(18.3, [-56.3, -50.6]), K(21.2, [-57.3, -51.4])], show=[18.3, 21.6]), veh("arship", "warship", 100, [K(18.5, [-62.8, -53.2]), K(21.2, [-61.7, -52.4])], show=[18.5, 21.6]),
  veh("jet1", "jet", 70, [K(19.0, [-63.5, -50.5]), K(20.4, [-55.5, -52.6])], show=[19.0, 20.5], wake=False), veh("jet2", "jet", 70, [K(19.3, [-54.5, -50.6]), K(20.7, [-62.0, -52.8])], show=[19.3, 20.8], wake=False)],
 "fx": [{"type": "trail", "actor": "jet1", "style": "contrail", "t0": 19.0, "t1": 20.6, "len": 1.2, "n": 14, "width_km": 20}, {"type": "trail", "actor": "jet2", "style": "contrail", "t0": 19.3, "t1": 20.9, "len": 1.2, "n": 14, "width_km": 20},
  {"type": "ripple", "lonlat": FA.land(-59.3, -51.8, 2), "t0": 17.2, "dur": 2.4, "radius_km": 120, "rings": 3, "color": [232, 190, 185]},
  {"type": "explosion", "lonlat": [-58.2, -51.2], "t0": 20.1, "size_km": 40, "seed": 5, "dur": 2.6}, {"type": "explosion", "lonlat": [-60.9, -52.0], "t0": 20.4, "size_km": 36, "seed": 9, "dur": 2.4}], "layers": [date(17.1, 21.6, "1982")]})
S(17.0, 'whoosh_big', .5); S(18.4, 'horn', .35); S(19.2, 'jet', .5); S(20.1, 'explode_small', .6); S(20.4, 'explode_small', .5)
# ===== 4 21.6-24.4 scrap ship
ship_k = [K(21.6, [-58.0, -52.6]), K(24.4, [-38.4, -54.0], ease='io')]
shots.append({"type": "map", "t0": 21.6, "t1": 24.4, "plate": "satl", "camera": [cam(21.6, follow="cargo", off=[250, 0], km=1100, rot=.5, pitch=.5, yaw=.12), cam(23.0, follow="cargo", off=[0, 0], km=800, rot=.1, pitch=.52, yaw=-.1), cam(24.4, follow="cargo", off=[-50, 0], km=700, rot=-.2, pitch=.46)],
 "actors": [veh("cargo", "cargo", 230, ship_k, show=[21.6, 24.5]),
   {"id": "w1", "kind": "char", "char": "worker", "size_km": 70, "attach": "cargo", "offset_km": [30, 14], "keys": [K(21.6, [0, 0])], "show": [21.7, 24.5], "walk_thresh": 1e9, "label": None},
   {"id": "w2", "kind": "char", "char": "worker", "size_km": 70, "attach": "cargo", "offset_km": [-30, -14], "keys": [K(21.6, [0, 0])], "show": [21.8, 24.5], "walk_thresh": 1e9, "flip": True},
   {"id": "c1", "kind": "prop", "asset": "crate", "size_km": 40, "attach": "cargo", "offset_km": [-2, 0], "keys": [K(21.6, [0, 0])], "show": [21.7, 24.5], "walk_thresh": 1e9}],
 "layers": [date(22.3, 24.4, "MARCH 1982")]})
S(21.7, 'splash', .3); S(22.6, 'horn', .35); S(22.7, 'thud', .3)
# ===== 5 24.4-29.9 South Georgia
bay = SG.sea(-36.72, -54.1, 1.0); shore = SG.land(-36.7, -54.15, 1.0); sh2 = SG.land(-36.66, -54.2, 1.5); sh3 = SG.land(-36.73, -54.21, 1.5); flagp = SG.land(-36.68, -54.19, 3.0)
shots.append({"type": "map", "t0": 24.4, "t1": 29.9, "plate": "sgeo", "camera": [cam(24.4, [-37.6, -53.7], 520, -.4, .5, .12), cam(26.4, [-36.72, -54.11], 130, .08, .56, -.05), cam(29.9, [-36.68, -54.15], 80, .5, .46, -.1)],
 "spotlight": [{"t0": 25.5, "ramp": 1.0, "target": {"point": shore, "radius_km": 26}, "dim": .66, "boost": 1.16}],
 "actors": [veh("ship", "cargo", 22, [K(24.4, [-37.55, -53.75]), K(26.2, bay, ease='out')], show=[24.4, 29.9]),
   char("k1", "worker", 9, [K(26.3, bay, ease='lin'), K(27.3, shore, ease='io'), K(27.4, flagp, ease='io'), K(28.3, flagp)], show=[26.3, 29.9], states=[{"t": 28.4, "state": "cheer"}], jumps=[{"t": 28.7, "dur": .5, "h": .18}]),
   char("k2", "worker", 9, [K(26.35, bay), K(27.5, sh2, ease='io')], show=[26.35, 29.9], states=[{"t": 28.6, "state": "smile"}]),
   char("k3", "worker", 9, [K(26.4, bay), K(27.7, sh3, ease='io')], show=[26.4, 29.9], states=[{"t": 28.6, "state": "smile"}]),
   flag("farg", "ar", 12, flagp, [27.6, 29.9], [27.7, 28.7])],
 "fx": [{"type": "ripple", "lonlat": flagp, "t0": 28.6, "dur": 1.6, "radius_km": 8, "color": IVORY}],
 "layers": [date(24.6, 29.9, "19 MARCH 1982"), {"type": "label", "lonlat": [-36.55, -54.38], "text": "SOUTH GEORGIA", "t0": 25.0, "t1": 29.9, "size": 32, "color": IVORY}]})
S(24.5, 'whoosh', .4); S(26.2, 'horn', .3); S(26.4, 'steps', .3); S(27.7, 'flag', .4); S(28.7, 'cheer', .25)
# ===== 6 junta
shots.append({"type": "env", "t0": 29.9, "t1": 34.6, "env": "junta", "view": "main", "camera": {"push": [1.0, 1.1]},
 "characters": [{"id": "general", "height_m": 1.0, "at": [-0.5, 1.2], "enter": {"from": [-2.7, 2.4], "t0": 30.0, "t1": 31.2}, "script": [{"t": 31.3, "state": "talk"}, {"t": 33.0, "state": "smile"}]},
                {"id": "admiral", "height_m": 1.0, "at": [0.55, 1.0], "enter": {"from": [2.6, 2.2], "t0": 30.15, "t1": 31.4}, "script": [{"t": 31.5, "state": "idle"}, {"t": 32.0, "state": "worried"}, {"t": 33.4, "state": "smile"}]}],
 "layers": [{"type": "bubble", "icon": "chartdown", "pos": [.72, .46], "r": .1, "tail": [-1, 1], "t0": 31.5, "t1": 33.1}, {"type": "bubble", "icon": "island", "pos": [.3, .44], "r": .115, "tail": [1, 1], "t0": 33.0, "t1": 34.5}]})
S(30.1, 'steps', .3); S(31.5, 'pop', .4); S(33.0, 'pop', .4); S(33.3, 'chime', .3)
# ===== 7 Stanley landing
dock = FC.sea(-57.76, -51.58, 1.2); beach = FC.land(-57.78, -51.62, 0.3); town = FC.land(-57.9, -51.69, 1.0); ms = FC.rand_land([-58.05, -51.74, -57.8, -51.64], 4, 11, depth=.3, mind=2.8)
bpos0 = FC.sea(-57.3, -51.3, 3); boats = [[K(35.0 + .15 * i, [bpos0[0] + .02 * i, bpos0[1] + .03 * i]), K(37.6 + .15 * i, [dock[0] + .015 * (i - 1), dock[1] + .01 * (i % 2)], ease='out')] for i in range(3)]
SOLD = FC.rand_land([-57.9, -51.7, -57.65, -51.52], 5, 4, depth=.25, mind=2.6)
soldiers = []
for i in range(5):
    t_land = 37.6 + .12 * i; start = [dock[0] + .015 * (i % 3 - 1), dock[1]]; tgt = SOLD[i]
    soldiers.append(char(f"s{i}", "conscript", 7.5, [K(t_land - .01, start), K(t_land + .9 + .1 * i, tgt, ease='io'), K(40.9, tgt), K(41.3, tgt)], show=[t_land - .01, 42.6], states=[{"t": 41.2, "state": "hands_up"}], dust=False))
shots.append({"type": "map", "t0": 34.6, "t1": 42.6, "plate": "falkc", "camera": [cam(34.6, follow="b0", off=[10, 0], km=230, rot=-.5, pitch=.5, yaw=.12), cam(37.6, [(dock[0] + town[0]) / 2, (dock[1] + town[1]) / 2], 95, .1, .52, -.1), cam(40.0, town, 85, .35, .5, .08), cam(42.6, town, 80, .2, .46, -.04)],
 "actors": [veh(f"b{i}", "boat", 12, boats[i], show=[34.7, 39.0]) for i in range(3)] + soldiers + [char(f"m{i}", "marine", 7.5, [K(37.0, ms[i])], show=[37.0, 42.6], states=[{"t": 39.3, "state": "worried"}, {"t": 41.1, "state": "hands_up"}], shakes=[{"t": 39.6, "dur": .5}]) for i in range(4)] + [flag("wf", "white", 14, FC.land(-57.9, -51.7, .8), [41.0, 42.6], [41.0, 41.8])],
 "fx": [{"type": "muzzle", "lonlat": ms[0], "t0": 39.1, "count": 7, "per": .2, "size_km": 1.8, "spread": .7}, {"type": "muzzle", "lonlat": ms[2], "t0": 39.2, "count": 6, "per": .24, "size_km": 1.8, "spread": .7}],
 "layers": [date(34.8, 42.6, "2 APRIL 1982"), {"type": "marker", "lonlat": town, "t0": 37.4, "t1": 42.6, "label": "STANLEY", "size": 34, "label_dy": -190}]})
S(34.7, 'whoosh', .4); S(35.5, 'splash', .3); S(37.6, 'splash', .3); S(37.9, 'steps', .3)
for i, tt in enumerate((39.1, 39.35, 39.55, 39.8, 40.1, 40.35, 40.6)): S(tt, 'rifle', .3)
S(41.2, 'flag', .4)
# ===== 8 fleet
P0 = [-1.1, 50.8]; PA = [-14.4, -7.9]; PF = [-57.2, -51.3]
def fk(dl, dd, t0=43.0): return [K(t0, [P0[0] + dl, P0[1] + dd]), K(t0 + 1.6, [PA[0] + dl, PA[1] + dd]), K(46.0, [PF[0] + dl * .4, PF[1] + dd * .4], ease='lin')]
fleet = [veh("carrier", "carrier", 520, fk(0, 0), show=[43.0, 46.1])] + [veh(f"w{i}", "warship", 330, fk(*o), show=[43.0, 46.1]) for i, o in enumerate([(-3, 2), (3, 2), (-5, -2), (5, -2), (0, -5)])]
shots.append({"type": "map", "t0": 42.6, "t1": 46.1, "plate": "atlantic", "camera": [cam(42.6, [-6, 44], 2600, .3, .52, .12), cam(43.9, follow="carrier", off=[0, 0], km=4200, rot=-.1, pitch=.55, yaw=-.08), cam(46.1, follow="carrier", off=[-300, 0], km=3600, rot=.15, pitch=.5)],
 "actors": [char("pm", "pm", 600, [K(42.6, [-3.2, 52.6])], show=[42.7, 44.0], states=[{"t": 42.7, "state": "point"}], label=None)] + fleet,
 "layers": [{"type": "route", "points": [P0, PA, PF], "curve": 0, "t0": 43.0, "t1": 46.0, "color": IVORY, "width": 4, "dash": 20}]})
S(42.7, 'pop', .4); S(43.0, 'horn', .4); S(43.1, 'whoosh_big', .5)
# ===== 9a Belgrano
sub_end = [-62.0, -55.95]; bel_hit = [-61.45, -55.3]
shots.append({"type": "map", "t0": 46.1, "t1": 50.3, "plate": "falk", "camera": [cam(46.1, [-62.4, -55.9], 560, .4, .5, .12), cam(47.7, [-61.9, -55.6], 300, -.1, .56, -.1), cam(48.9, follow="bel", off=[0, 0], km=230, rot=.12, pitch=.46), cam(50.3, follow="bel", off=[0, 0], km=270, rot=.35, pitch=.46)],
 "actors": [veh("sub", "sub", 80, [K(46.1, [-64.0, -57.0]), K(47.7, sub_end, ease='out')], show=[46.1, 50.3], label="SUBMARINE", label_show=[46.8, 48.0], label_k=.7),
   veh("bel", "warship", 100, [K(46.1, [-59.9, -54.4]), K(48.9, bel_hit), K(50.3, [-61.6, -55.3], ease='out')], show=[46.1, 50.3], sink=[49.0, 50.2], label="GENERAL BELGRANO", label_show=[47.8, 49.1], label_k=1.0),
   veh("torp", "missile", 22, [K(47.9, sub_end), K(48.9, bel_hit, ease='in')], show=[47.9, 48.92], wake=False)],
 "fx": [{"type": "ripple", "lonlat": sub_end, "t0": 46.6, "dur": 1.6, "radius_km": 60, "color": ICE}, {"type": "trail", "actor": "torp", "style": "bubbles", "t0": 47.9, "t1": 49.0, "len": 1.0, "n": 16, "width_km": 9},
  {"type": "explosion", "actor": "bel", "t0": 48.9, "size_km": 60, "seed": 3, "dur": 3.0}, {"type": "smoke", "actor": "bel", "t0": 49.0, "t1": 50.3, "size_km": 24}],
 "layers": [date(46.3, 50.3, "2 MAY 1982")]})
S(46.4, 'sonar', .4); S(47.9, 'torpedo', .45); S(48.0, 'bubbles', .3); S(48.9, 'boom', .8)
# ===== 9b Sheffield
shef = [-56.9, -53.05]
shots.append({"type": "map", "t0": 50.3, "t1": 53.6, "plate": "falk", "camera": [cam(50.3, [-59.0, -52.4], 460, -.35, .5, .1), cam(51.4, [-57.5, -53.0], 250, .1, .54, -.08), cam(53.6, follow="shef", off=[0, 0], km=250, rot=.4, pitch=.5)],
 "actors": [veh("shef", "warship", 90, [K(50.3, [-57.3, -52.9]), K(53.6, [-56.3, -53.3])], show=[50.3, 53.6], label="HMS SHEFFIELD", label_show=[50.6, 53.4], label_k=1.15),
   veh("jet", "jet", 55, [K(50.4, [-61.6, -51.7]), K(51.8, [-54.6, -54.4])], show=[50.4, 52.0], wake=False),
   veh("mis", "missile", 18, [K(50.95, [-59.2, -52.6]), K(51.55, [-57.12, -53.12], ease='in')], show=[50.95, 51.56], wake=False)],
 "fx": [{"type": "trail", "actor": "jet", "style": "contrail", "t0": 50.4, "t1": 52.2, "len": 1.2, "n": 14, "width_km": 14}, {"type": "trail", "actor": "mis", "style": "smoke", "t0": 50.95, "t1": 51.7, "len": .7, "n": 14, "width_km": 7},
  {"type": "explosion", "actor": "shef", "t0": 51.55, "size_km": 50, "seed": 8, "dur": 3.0}, {"type": "smoke", "actor": "shef", "t0": 51.6, "t1": 54.2, "size_km": 20}],
 "layers": [date(50.4, 53.6, "4 MAY 1982")]})
S(50.5, 'jet', .5); S(50.95, 'missile', .5); S(51.55, 'explode_small', .7)
# ===== 10 bog march
sc1 = FC.land(-59.0, -51.56, 2.0); sc2 = FC.land(-58.4, -51.64, 2.0); stn = FC.land(-57.98, -51.68, 1.0); mid = FC.land(-58.7, -51.6, 2.0)
troops = [char(f"t{i}", "marine", 7.5, [K(53.55 + .42 * i, sc1), K(56.9 + .1 * i, sc2, ease='lin'), K(60.0, stn, ease='lin')], show=[53.55 + .42 * i, 56.4], gait=6.0, states=[{"t": 53.5, "state": "worried" if i % 2 else "idle"}]) for i in range(7)]
shots.append({"type": "map", "t0": 53.6, "t1": 56.4, "plate": "falkc", "camera": [cam(53.6, follow="t0", off=[0, 0], km=90, rot=.6, pitch=.62, yaw=.14), cam(56.4, follow="t2", off=[0, 0], km=110, rot=.2, pitch=.56, yaw=-.1)],
 "actors": troops, "fx": [{"type": "snow", "t0": 53.6, "t1": 56.4, "count": 150, "wind": 140}], "layers": []})
S(53.7, 'wind_gust', .35); S(54.2, 'steps', .3); S(55.0, 'steps', .3)
# ===== 11 surrender
gen = FC.land(-58.05, -51.71, 1.0); gen_t = FC.land(-57.93, -51.69, 1.0)
shots.append({"type": "map", "t0": 56.4, "t1": 59.9, "plate": "falkc", "camera": [cam(56.4, [-57.98, -51.7], 105, -.3, .5, .1), cam(59.9, [-57.95, -51.69], 80, .25, .46, -.08)],
 "actors": [char("ga", "general_ar", 8, [K(56.5, gen), K(58.2, gen_t, ease='io')], show=[56.5, 59.9], states=[{"t": 58.3, "state": "worried"}]),
   char("sb1", "conscript", 7, [K(56.5, FC.land(-58.06, -51.73, 1)), K(57.4, FC.land(-57.98, -51.715, 1), ease='io')], show=[56.5, 59.9], states=[{"t": 57.5, "state": "hands_up"}]),
   char("sb2", "conscript", 7, [K(56.5, FC.land(-58.08, -51.70, 1)), K(57.6, FC.land(-57.99, -51.69, 1), ease='io')], show=[56.5, 59.9], states=[{"t": 57.7, "state": "hands_up"}]),
   flag("wf2", "white", 14, gen_t, [57.8, 59.9], [57.8, 58.5]), flag("wuk", "uk", 16, FC.land(-57.86, -51.7, 1.0), [58.5, 59.9], [58.5, 59.2])] +
   [char(f"bm{i}", "marine", 7.5, [K(56.5, FC.land(-57.9 + .012 * i, -51.665, 0.6))], show=[56.5, 59.9], states=[{"t": 58.7, "state": "cheer"}], jumps=[{"t": 58.8, "dur": .5, "h": .2}, {"t": 59.4, "dur": .5, "h": .2}]) for i in range(3)],
 "fx": [{"type": "ripple", "lonlat": gen_t, "t0": 58.5, "dur": 1.5, "radius_km": 7, "color": IVORY}], "layers": [date(56.55, 59.9, "14 JUNE 1982")]})
S(56.6, 'steps', .3); S(58.0, 'flag', .4); S(58.8, 'cheer', .4)
# ===== 12 numbers
shots.append({"type": "map", "t0": 59.9, "t1": 70.05, "plate": "falk", "camera": [cam(59.9, [-59.6, -51.7], 700, -.25, .46, .08), cam(65, [-59.4, -51.9], 900, .1, .4, -.05), cam(70.05, [-59.4, -52.0], 1100, .3, .36, .06)],
 "spotlight": [{"t0": 59.9, "ramp": .5, "target": {"point": [-59.6, -51.7], "radius_km": 1}, "dim": .34, "boost": 1.0}], "tilt_shift": 0,
 "layers": [{"type": "dots", "n": 74, "box": [.16, .16, .84, .29], "color": CH, "t0": 60.1, "t1": 61.7, "label": "DAYS", "size": 66, "t_out": 70.0},
   {"type": "dots", "n": 649, "box": [.08, .40, .92, .62], "color": [126, 176, 226], "t0": 62.8, "t1": 65.2, "label": "ARGENTINE", "size": 58, "t_out": 70.0},
   {"type": "dots", "n": 255, "box": [.08, .68, .92, .79], "color": [226, 150, 156], "t0": 65.3, "t1": 67.0, "label": "BRITISH", "size": 58, "t_out": 70.0},
   {"type": "dots", "n": 3, "box": [.4, .87, .6, .91], "color": IVORY, "t0": 67.4, "t1": 68.4, "label": "ISLANDERS", "size": 52, "t_out": 70.0}]})
for i in range(8): S(60.2 + i * .19, 'tick', .25)
for i in range(7): S(62.85 + i * .34, 'tick', .22)
S(65.4, 'tick', .25); S(66.0, 'tick', .25); S(66.6, 'tick', .25); S(67.5, 'ding', .3); S(67.9, 'ding', .3); S(68.3, 'ding', .3)
# ===== 13 generals lost power
shots.append({"type": "env", "t0": 70.05, "t1": 72.3, "env": "junta", "view": "main", "camera": {"push": [1.1, 1.0]},
 "characters": [{"id": "general", "height_m": 1.0, "at": [-0.5, 1.2], "state": "shock", "script": [{"t": 70.1, "state": "shock"}, {"t": 70.1, "shake": 1.0}], "exit": {"t0": 71.0, "t1": 72.2, "to": [-3.4, 2.6]}}, {"id": "admiral", "height_m": 1.0, "at": [0.55, 1.0], "state": "worried", "script": [{"t": 70.2, "state": "worried"}], "exit": {"t0": 71.2, "t1": 72.25, "to": [3.4, 2.4]}}],
 "layers": []})
S(70.1, 'thud', .4); S(71.0, 'steps', .3)
# ===== 14 referendum
box_p = FC.land(-57.9, -51.7, 0.6); voters = []
for i in range(8):
    st = FC.land(-58.12 + .02 * (i % 4), -51.74 - .01 * (i // 4), 0.6); t0_ = 73.6 + .5 * i
    voters.append(char(f"v{i}", "islander" if i % 2 == 0 else "worker", 6.5, [K(t0_ - .9, st), K(t0_ + .1, [box_p[0] - .012, box_p[1] - .004], ease='io'), K(t0_ + 1.6, st, ease='io')], show=[t0_ - .9, 78.5], states=[{"t": t0_ + .1, "state": "smile"}]))
bal = [prop(f"bl{i}", "ballot", 3.2, [-58.12, -51.74], [73.6 + .5 * i - .8, 73.6 + .5 * i + .42]) for i in range(8)]
for i, b in enumerate(bal): t0_ = 73.6 + .5 * i; b['keys'] = [K(t0_ - .8, FC.land(-58.12 + .02 * (i % 4), -51.74 - .01 * (i // 4), 0.6)), K(t0_ + .1, [box_p[0] - .012, box_p[1] - .004], ease='io'), K(t0_ + .42, [box_p[0], box_p[1]], ease='in')]; b['lift'] = 1.1
shots.append({"type": "map", "t0": 72.3, "t1": 78.5, "plate": "falkc", "camera": [cam(72.3, [-57.95, -51.7], 85, .3, .56, .1), cam(75.4, [-57.98, -51.71], 62, -.1, .52, -.06), cam(78.5, [-57.98, -51.71], 70, -.35, .48, .05)],
 "actors": [prop("box", "ballotbox", 7.5, box_p, [72.5, 78.5]), flag("ukf", "uk", 16, FC.land(-57.83, -51.72, .6), [72.6, 78.5], [72.6, 73.6])] + voters + bal,
 "fx": [{"type": "ripple", "lonlat": box_p, "t0": 73.7, "dur": 1.6, "radius_km": 8, "color": IVORY}],
 "layers": [{"type": "stat", "from": 0, "to": 99.8, "decimals": 1, "suffix": "%", "dur": 1.5, "pos": [.5, .16], "t0": 73.7, "t1": 78.5, "size": 84, "label": "VOTED TO STAY BRITISH"}, date(72.4, 73.5, "2013")]})
S(72.7, 'flag', .4)
for i in range(8): S(73.6 + .5 * i + .35, 'paper', .35)
S(78.0, 'chime', .3)
# ===== 15 final claim
arcoast = SA.land(-67.6, -49.6, 2.0); arflag = SA.land(-67.3, -49.8, 2.0)
shots.append({"type": "map", "t0": 78.5, "t1": 84.0, "plate": "satl", "camera": [cam(78.5, [-65.6, -50.0], 430, .35, .5, .1), cam(80.6, [-63.6, -50.8], 620, .0, .46, -.06), cam(84.0, [-62.2, -51.0], 1000, -.25, .38, .06)],
 "actors": [char("claim", "admiral", 95, [K(78.5, arcoast)], show=[78.6, 84.0], states=[{"t": 78.6, "state": "point"}, {"t": 80.6, "state": "talk"}]), flag("arf", "ar", 150, arflag, [78.9, 84.0], [78.9, 79.8])],
 "fx": [{"type": "sweep", "region": "Falkland", "t0": 79.4, "t1": 84.0, "color": [196, 220, 236], "period": 2.2, "width": 3}, {"type": "ripple", "lonlat": [-59.6, -51.7], "t0": 80.0, "dur": 2.0, "radius_km": 160, "rings": 3, "color": ICE}],
 "layers": [{"type": "route", "points": [arcoast, [-61.2, -51.5]], "curve": 0.04, "t0": 79.2, "t1": 80.6, "color": ICE, "width": 4, "dash": 18},
   {"type": "label", "lonlat": [-59.6, -52.2], "text": "FALKLAND ISLANDS", "t0": 80.4, "t1": 84.0, "size": 34, "color": IVORY, "dy": 0}, {"type": "label", "lonlat": [-59.6, -52.2], "text": "ISLAS MALVINAS", "t0": 81.0, "t1": 84.0, "size": 34, "color": ROSE, "dy": 66}]})
S(78.7, 'whoosh', .35); S(79.0, 'flag', .4); S(80.4, 'pop', .35); S(81.0, 'pop', .35)
# transitions
story.transitions = [{"t": 3.9, "type": "zoom"}, {"t": 6.4, "type": "whip", "dir": 1}, {"t": 11.2, "type": "zoom"}, {"t": 17.0, "type": "flash"}, {"t": 21.6, "type": "whip", "dir": -1}, {"t": 24.4, "type": "zoom"}, {"t": 29.85, "type": "whip", "dir": 1}, {"t": 34.6, "type": "whip", "dir": -1}, {"t": 42.6, "type": "zoom"}, {"t": 46.1, "type": "whip", "dir": 1}, {"t": 50.3, "type": "zoom"}, {"t": 53.6, "type": "whip", "dir": -1}, {"t": 56.4, "type": "zoom"}, {"t": 59.9, "type": "dip"}, {"t": 70.05, "type": "whip", "dir": 1}, {"t": 72.3, "type": "zoom"}, {"t": 78.5, "type": "whip", "dir": -1}]
story.grade = [{"t0": 53.6, "t1": 56.4, "type": "cold", "amt": .7}]
story.save('scenes.json', fmt='9x16')
