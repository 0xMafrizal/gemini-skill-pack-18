"""Poland 1795-1918 - scene script (9:16). Beats are locked to words.json (forced alignment of the supplied voiceover).
Colour code (mandatory area highlights): POLAND gold | RUSSIA crimson-rose | PRUSSIA cobalt | AUSTRIA violet | ITALY emerald."""
import sys, math, json
sys.path.insert(0, '../../engine'); sys.path.insert(0, '.')
from geostory.helpers import *
import geo_hist as GH

GOLD = [255, 196, 70]; RUSC = [235, 64, 112]; PRUC = [70, 125, 255]; AUSC = [172, 112, 255]; ITC = [48, 200, 130]
WARSAW = [21.01, 52.23]; KRAKOW = [19.94, 50.06]; BERLIN = [13.4, 52.52]; VIENNA = [16.37, 48.2]; PARIS = [2.35, 48.86]; REGGIO = [10.63, 44.7]
PL = G('pol')
st = Story(); shots = st.shots; S = st.S

def ZF(polys=None, regions=None, color=GOLD, t0=0, t1=1e9, fill_a=.5, clip=None, **kw):
    d = {"type": "zonefill", "color": color, "t0": t0, "t1": t1, "fill_a": fill_a}
    if polys: d['polygons'] = polys
    if regions: d['regions'] = regions
    if clip: d['clip'] = clip
    d.update(kw); return d
CLIPC = [GH.COMMON_1771]
def zone(name, t0, **kw): return ZF(polys=[getattr(GH, name)], color=RUSC if name.startswith('RUS') else (PRUC if name.startswith('PRU') else AUSC), t0=t0, clip=CLIPC, fill_a=kw.pop('fill_a', .62), **kw)
def earlier(names, t_done):  # zones that already exist (instant)
    return [zone(n, t_done, fill_s=.05, sweep=False, out_s=.05) for n in names]
HAB = ['Austria', 'Czechia', 'Slovakia', 'Hungary']

# ================================================================== 1  0-11.3   1795: wiped off the map -> 123 years
shots.append({"type": "map", "t0": 0, "t1": 11.3, "plate": "eur", "sat": [[0, .9], [4.6, .85], [5.9, .28], [11.3, .28]],
 "camera": [cam(0, [24, 53], 1900, -.22, .5, .1), cam(2.0, [22, 53.5], 1750, -.05, .53, -.06), cam(5.2, [21.5, 53], 1500, .14, .5, .06), cam(8.5, [21, 52.6], 1750, .0, .46, -.04), cam(11.3, [21.0, 52.4], 1100, .22, .5, .05)],
 "layers": [date(.25, 11.3, "1795"),
            ZF(polys=[GH.COMMON_1771], color=GOLD, t0=1.9, t1=5.9, fill_a=.58, out_s=1.0),
            ZF(polys=[GH.COMMON_1771], color=[190, 200, 215], t0=6.2, t1=11.3, fill_a=.05, fill_s=.6, sweep=False, rim=4),
            {"type": "label", "lonlat": [19.8, 52.9], "text": "POLAND", "t0": 2.3, "t1": 5.1, "size": 40},
            {"type": "stat", "from": 0, "to": 123, "suffix": " years", "dur": 2.3, "pos": [.5, .4], "t0": 8.55, "t1": 11.2, "size": 84, "weight": "ui_bold", "label": "WITHOUT A FREE POLAND"}],
 "fx": [{"type": "ash", "polygons": [GH.COMMON_1771], "t0": 4.85, "dur": 1.9, "count": 380, "seed": 2, "drift_km": 160, "color": [255, 208, 120]},
        {"type": "ripple", "lonlat": WARSAW, "t0": 1.95, "dur": 1.6, "radius_km": 130, "rings": 3, "color": [255, 226, 160]}]})
S(0.0, 'whoosh_big', .5); S(1.95, 'sparkle', .4); S(2.0, 'riser', .3); S(4.7, 'cello', .75); S(4.9, 'crowd', .2); S(5.6, 'thud', .35); S(6.4, 'whoosh', .25)
for i in range(11): S(8.6 + i * .21, 'clock', .28)
S(10.95, 'church_bell', .3)

# ================================================================== 2  11.3-13.9   Poland tried to save itself (Warsaw)
WARC = PL.land(21.0, 52.23, 3)
shots.append({"type": "map", "t0": 11.3, "t1": 13.9, "plate": "wsw", "sat": 1.0,
 "camera": [cam(11.3, [20.9, 52.4], 190, .5, .5, .12), cam(12.7, [21.0, 52.27], 120, .1, .55, -.08), cam(13.9, [21.0, 52.2], 100, -.15, .55, .05)],
 "layers": [{"type": "marker", "lonlat": WARSAW, "t0": 11.6, "t1": 13.9, "color": [255, 226, 160]},
            {"type": "label", "lonlat": WARSAW, "text": "WARSAW", "t0": 11.8, "t1": 13.9, "size": 36, "dy": 110}],
 "actors": [char("king", "king", 12, [K(11.5, WARC)], show=[11.5, 13.95], states=[{"t": 11.5, "state": "talk"}, {"t": 12.9, "state": "smile"}], dust=False),
            char("c1", "citizen", 9.5, [K(11.7, [21.35, 52.16]), K(12.2, [21.17, 52.17], ease='io')], show=[11.7, 13.95], states=[{"t": 11.7, "state": "cheer"}], dust=False),
            char("c2", "citizen", 9.5, [K(11.8, [20.82, 52.17])], show=[11.8, 13.95], states=[{"t": 11.8, "state": "cheer"}], flip=True, dust=False)],
 "fx": [{"type": "ripple", "lonlat": WARSAW, "t0": 12.0, "dur": 1.4, "radius_km": 12, "rings": 3, "color": [255, 226, 160]}]})
S(11.3, 'zap_in', .3); S(11.35, 'whoosh', .4); S(11.7, 'pop', .3); S(11.8, 'pop', .3); S(12.1, 'sparkle', .35)

# ================================================================== 3  13.9-18.75   1791 constitution
shots.append({"type": "map", "t0": 13.9, "t1": 18.75, "plate": "wsw", "sat": 1.0,
 "camera": [cam(13.9, [21.0, 52.2], 100, -.15, .55, .05), cam(16.2, [20.97, 52.27], 78, .25, .58, -.08), cam(18.75, [21.0, 52.23], 92, .05, .54, .06)],
 "layers": [date(13.95, 18.75, "1791"),
            {"type": "mbubble", "lonlat": WARSAW, "icon": "scroll", "dx": .02, "dy": -.2, "r": .1, "tail": [0, 1], "t0": 15.4, "t1": 18.7},
            {"type": "label", "lonlat": WARSAW, "text": "CONSTITUTION", "t0": 17.4, "t1": 18.75, "size": 36, "dy": 120}],
 "actors": [char("king", "king", 10, [K(13.9, WARC)], show=[13.9, 18.8], states=[{"t": 13.9, "state": "smile"}, {"t": 15.5, "state": "talk"}, {"t": 17.4, "state": "cheer"}], jumps=[{"t": 17.5, "dur": .4, "h": .14}], dust=False),
            char("c1", "citizen", 8, [K(13.9, [21.17, 52.17])], show=[13.9, 18.8], states=[{"t": 13.9, "state": "cheer"}], jumps=[{"t": 17.6, "dur": .4, "h": .12}], dust=False),
            char("c2", "citizen", 8, [K(13.9, [20.84, 52.17])], show=[13.9, 18.8], states=[{"t": 13.9, "state": "smile"}, {"t": 17.4, "state": "cheer"}], flip=True, jumps=[{"t": 17.7, "dur": .4, "h": .12}], dust=False)],
 "fx": [{"type": "confetti", "lonlat": WARSAW, "t0": 17.4, "dur": 2.2, "count": 110}, {"type": "zone", "lonlat": WARSAW, "radius_km": 12, "t0": 17.35, "t1": 18.75, "fill_a": .16, "color": [255, 226, 160]}]})
S(14.1, 'quill', .5); S(15.4, 'scroll', .45); S(15.45, 'pop', .3); S(17.4, 'seal', .6); S(17.45, 'riser', .3); S(17.55, 'chime', .35); S(17.6, 'cheer', .25)

# ================================================================== 4  18.75-26.7   Russia, Prussia, Austria + the 1772 / 1793 cuts
RUS_E = PL.land(33.0, 54.9, 1) if False else [32.6, 54.9]
shots.append({"type": "map", "t0": 18.75, "t1": 26.75, "plate": "eur", "sat": .8,
 "camera": [cam(18.75, [24, 52.8], 1500, -.25, .5, .1), cam(21.4, [22.6, 52.0], 2300, .04, .5, -.05), cam(22.7, [22.4, 51.9], 1250, -.12, .52, .06), cam(26.75, [22.6, 51.8], 1100, .1, .5, -.04)],
 "layers": [ZF(polys=[GH.COMMON_1771], color=GOLD, t0=18.75, fill_a=.45, fill_s=.5, sweep=False),
            ZF(regions=['Russia'], color=RUSC, t0=18.95, fill_a=.42, land_only=False, sweep=False),
            ZF(polys=[GH.PRUSSIA_CORE], color=PRUC, t0=19.5, fill_a=.55, sweep=False),
            ZF(regions=HAB, color=AUSC, t0=20.3, fill_a=.5, land_only=False, sweep=False),
            {"type": "label", "lonlat": [31.5, 54.0], "text": "RUSSIA", "t0": 19.0, "t1": 26.7, "size": 34, "dy": 70},
            {"type": "label", "lonlat": [12.8, 52.9], "text": "PRUSSIA", "t0": 19.55, "t1": 26.7, "size": 34, "dy": 70},
            {"type": "label", "lonlat": [15.2, 47.7], "text": "AUSTRIA", "t0": 20.3, "t1": 26.7, "size": 34, "dy": 70},
            date(22.3, 24.0, "1772"), date(24.9, 26.7, "1793"),
            zone('RUS1', 22.4, fill_s=.9), zone('AUS1', 22.8, fill_s=.9), zone('PRU1', 23.2, fill_s=.9),
            zone('RUS2', 24.15, fill_s=.9), zone('PRU2', 24.55, fill_s=.9), zone('PRU2B', 24.6, fill_s=.5)],
 "actors": [char("eru", "envoy_ru", 190, [K(18.95, RUS_E)], show=[18.95, 26.7], states=[{"t": 18.95, "state": "talk"}, {"t": 24.2, "state": "angry"}], dust=False),
            char("epr", "envoy_pr", 190, [K(19.5, [13.7, 52.0])], show=[19.5, 26.7], states=[{"t": 19.5, "state": "talk"}, {"t": 24.6, "state": "smile"}], dust=False),
            char("eau", "envoy_au", 190, [K(20.3, [16.4, 48.3])], show=[20.3, 26.7], states=[{"t": 20.3, "state": "talk"}, {"t": 22.9, "state": "smile"}], dust=False)],
 "fx": [{"type": "ripple", "lonlat": [31.0, 55.0], "t0": 19.0, "dur": 1.3, "radius_km": 200, "rings": 2, "color": RUSC},
        {"type": "ripple", "lonlat": [13.4, 52.5], "t0": 19.55, "dur": 1.3, "radius_km": 200, "rings": 2, "color": PRUC},
        {"type": "ripple", "lonlat": [16.4, 48.2], "t0": 20.35, "dur": 1.3, "radius_km": 200, "rings": 2, "color": AUSC}]})
S(18.75, 'whoosh_big', .45); S(18.97, 'riser', .3); S(19.5, 'riser', .3); S(20.3, 'riser', .3); S(19.0, 'pop', .3); S(19.55, 'pop', .3); S(20.35, 'pop', .3)
S(22.4, 'slice', .6); S(22.8, 'slice', .55); S(23.2, 'slice', .55); S(24.15, 'slice', .6); S(24.55, 'slice', .55); S(23.6, 'cello', .35)

# ================================================================== 5  26.75-32.15   1794 Kosciuszko uprising (Krakow)
KRK = PL.land(19.94, 50.06, 2)
base_cut = [zone(n, 0, fill_s=.05, sweep=False, out_s=.05) for n in ('RUS1', 'AUS1', 'PRU1', 'RUS2', 'PRU2', 'PRU2B')]
shots.append({"type": "map", "t0": 26.75, "t1": 32.2, "plate": "pol", "sat": .8,
 "camera": [cam(26.75, [20.8, 51.6], 560, -.3, .5, .1), cam(28.4, [19.95, 50.1], 330, .15, .55, -.08), cam(30.0, [19.95, 50.07], 240, -.1, .56, .06), cam(32.2, [20.6, 50.6], 520, .2, .5, -.05)],
 "layers": [date(26.85, 32.2, "1794"), ZF(polys=[GH.COMMON_1771], color=GOLD, t0=0, fill_a=.45, fill_s=.05, sweep=False)] + base_cut +
           [{"type": "marker", "lonlat": KRAKOW, "t0": 27.3, "t1": 32.2, "color": [255, 226, 160]}],
 "actors": [char("kos", "commander", 30, [K(27.8, KRK)], show=[27.8, 32.25], states=[{"t": 27.8, "state": "point"}, {"t": 28.9, "state": "cheer"}, {"t": 30.9, "state": "worried"}, {"t": 31.6, "state": "shock"}], jumps=[{"t": 28.95, "dur": .4, "h": .14}], shakes=[{"t": 31.0, "dur": 1.0}], label="Tadeusz Kościuszko", label_show=[29.75, 32.1], label_k=1.05, label_size=30, dust=False)] +
           [char(f"p{i}", "citizen", 20, [K(28.2 + .1 * i, [KRK[0] + dx, KRK[1] + dy]), K(29.2 + .1 * i, [KRK[0] + dx * 1.3, KRK[1] + dy * 1.3], ease='io')], show=[28.2 + .1 * i, 32.2], states=[{"t": 28.2, "state": "cheer"}, {"t": 30.9, "state": "worried"}], jumps=[{"t": 28.95 + .08 * i, "dur": .4, "h": .1}], dust=False)
            for i, (dx, dy) in enumerate(((-.45, .02), (.5, .015), (-.25, -.12), (.28, -.1)))],
 "fx": [{"type": "ripple", "lonlat": KRAKOW, "t0": 28.4, "dur": 2.0, "radius_km": 200, "rings": 3, "color": GOLD},
        {"type": "muzzle", "lonlat": [KRAKOW[0] + .75, KRAKOW[1] + .28], "t0": 30.9, "count": 6, "per": .17, "size_km": 7, "spread": .8},
        {"type": "ripple", "lonlat": KRAKOW, "t0": 31.2, "dur": 1.3, "radius_km": 70, "rings": 2, "color": RUSC}]})
S(26.75, 'whoosh', .4); S(27.9, 'pop', .3); S(28.4, 'drum_roll', .4); S(28.45, 'riser', .3); S(28.95, 'cheer', .3); S(30.9, 'cannon', .5)
for tt in (30.95, 31.12, 31.3, 31.5): S(tt, 'rifle', .25)
S(31.2, 'cello', .5)

# ================================================================== 6  32.15-37.4   1795: what was left + the king's crown
ALLCUT = ('RUS1', 'AUS1', 'PRU1', 'RUS2', 'PRU2', 'PRU2B')
shots.append({"type": "map", "t0": 32.2, "t1": 35.0, "plate": "eur", "sat": [[32.2, .8], [35.0, .55]],
 "camera": [cam(32.2, [22.4, 52.0], 1350, .35, .5, .1), cam(33.6, [21.8, 52.0], 1000, .1, .52, -.06), cam(35.0, [21.4, 52.1], 700, -.08, .53, .05)],
 "layers": [date(32.3, 37.45, "1795"), ZF(polys=[GH.COMMON_1771], color=GOLD, t0=0, t1=35.0, fill_a=.45, fill_s=.05, sweep=False, out_s=1.0)] + base_cut +
           [zone('RUS3', 33.8, fill_s=.9), zone('AUS3', 34.2, fill_s=.9), zone('PRU3', 34.6, fill_s=.9)],
 "fx": [{"type": "ash", "polygons": [GH.COMMON_1771], "t0": 34.4, "dur": 1.4, "count": 200, "seed": 5, "drift_km": 120, "color": [255, 208, 120]}]})
shots.append({"type": "map", "t0": 35.0, "t1": 37.45, "plate": "pol", "sat": .5,
 "camera": [cam(35.0, [21.2, 52.2], 600, -.1, .5, .05), cam(36.0, [21.05, 52.2], 330, .1, .55, .06), cam(37.45, [21.0, 52.2], 250, .14, .56, -.05)],
 "layers": [date(32.3, 37.45, "1795")] + [zone(n, 0, fill_s=.05, sweep=False, out_s=.05) for n in ALLCUT + ('RUS3', 'AUS3', 'PRU3')] +
           [{"type": "mbubble", "lonlat": WARSAW, "icon": "crown", "dx": 0, "dy": -.2, "r": .1, "tail": [0, 1], "t0": 36.25, "t1": 37.4},
            {"type": "label", "lonlat": WARSAW, "text": "WARSAW", "t0": 35.3, "t1": 37.4, "size": 34, "dy": 100}],
 "actors": [char("king", "king", 32, [K(35.2, WARC)], show=[35.2, 37.5], states=[{"t": 35.2, "state": "worried"}, {"t": 36.1, "state": "shock"}], shakes=[{"t": 36.2, "dur": .9}], dust=False)],
 "fx": []})
S(32.2, 'whoosh_big', .4); S(33.8, 'slice', .65); S(34.2, 'slice', .6); S(34.6, 'slice', .6); S(34.7, 'cello', .6); S(35.4, 'church_bell', .2); S(36.3, 'thud', .5); S(36.35, 'pop', .3)

# ================================================================== 7  37.43-39.94   Yet Poles refused to disappear
shots.append({"type": "map", "t0": 37.45, "t1": 39.95, "plate": "eur", "sat": [[37.45, .45], [39.9, .9]],
 "camera": [cam(37.45, [21.0, 52.2], 330, .1, .5, .08), cam(38.7, [20.6, 52.0], 900, -.05, .52, -.05), cam(39.95, [20.4, 51.8], 1150, -.2, .5, .04)],
 "layers": base_cut + [zone('RUS3', 0, fill_s=.05, sweep=False, t1=39.0, out_s=1.4), zone('AUS3', 0, fill_s=.05, sweep=False, t1=38.9, out_s=1.4), zone('PRU3', 0, fill_s=.05, sweep=False, t1=39.1, out_s=1.4),
            ZF(polys=[GH.COMMON_1771], color=GOLD, t0=38.3, fill_a=.6, fill_s=1.1)] +
           [dict(zone(n, 0, fill_s=.05, sweep=False, t1=38.9, out_s=1.2)) for n in ('RUS1', 'AUS1', 'PRU1', 'RUS2', 'PRU2', 'PRU2B')],
 "fx": [{"type": "ash", "polygons": [GH.COMMON_1771], "t0": 37.5, "dur": 2.4, "count": 380, "seed": 9, "reverse": True, "drift_km": 150, "color": [255, 214, 130]},
        {"type": "ripple", "lonlat": WARSAW, "t0": 38.4, "dur": 1.8, "radius_km": 200, "rings": 3, "color": GOLD}]})
S(37.45, 'whoosh', .35); S(37.6, 'pluck', .55); S(38.4, 'sparkle', .45); S(38.5, 'riser', .3)

# ================================================================== 8  39.94-45.05   language
TEA = [21.0, 52.19]
shots.append({"type": "map", "t0": 39.95, "t1": 45.1, "plate": "wsw", "sat": 1.0,
 "camera": [cam(39.95, [21.0, 52.3], 200, .3, .5, .1), cam(42.0, [21.0, 52.2], 100, -.1, .57, -.06), cam(45.1, [21.0, 52.2], 112, .12, .55, .05)],
 "layers": [{"type": "mbubble", "lonlat": WARSAW, "icon": "book", "dx": 0, "dy": -.2, "r": .1, "tail": [0, 1], "t0": 40.85, "t1": 45.0}],
 "actors": [char("teacher", "teacher", 10, [K(40.2, TEA)], show=[40.2, 45.15], states=[{"t": 40.2, "state": "smile"}, {"t": 40.8, "state": "talk"}, {"t": 43.4, "state": "worried"}], label="POLISH", label_show=[40.8, 45.1], label_k=1.0, label_size=28, dust=False)] +
           [char(f"k{i}", "citizen", 6.5, [K(40.3 + .1 * i, [TEA[0] + dx, TEA[1] - .035])], show=[40.3 + .1 * i, 45.15], states=[{"t": 40.3, "state": "smile"}], dust=False, flip=dx > 0) for i, dx in enumerate((-.2, -.1, .12, .22))] +
           [char("eru", "envoy_ru", 10, [K(43.4, [TEA[0] - .36, TEA[1] + .01])], show=[43.4, 45.15], states=[{"t": 43.4, "state": "angry"}], label="RUSSIAN", label_show=[43.45, 45.1], label_k=1.0, label_size=26, shakes=[{"t": 43.6, "dur": .7}], dust=False),
            char("epr", "envoy_pr", 10, [K(44.0, [TEA[0] + .36, TEA[1] + .01])], show=[44.0, 45.15], states=[{"t": 44.0, "state": "angry"}], label="GERMAN", label_show=[44.05, 45.1], label_k=1.0, label_size=26, flip=True, shakes=[{"t": 44.2, "dur": .7}], dust=False)],
 "fx": [{"type": "ripple", "lonlat": WARSAW, "t0": 40.85, "dur": 1.5, "radius_km": 12, "rings": 3, "color": GOLD}]})
S(39.95, 'whoosh', .35); S(40.4, 'pop', .3); S(40.85, 'pop', .35); S(40.9, 'chime', .3); S(43.4, 'thud', .4); S(44.0, 'thud', .4)

# ================================================================== 9  45.05-52.5   1797 Italy, the song
LEG = [10.63, 44.72]
shots.append({"type": "map", "t0": 45.1, "t1": 52.55, "plate": "eur", "sat": .85,
 "camera": [cam(45.1, [21.0, 51.5], 1200, .1, .5, .08), cam(46.3, [16, 48.5], 1500, -.1, .5, -.06), cam(48.2, [11.2, 45.4], 520, .15, .54, .08), cam(50.4, [10.7, 44.9], 230, -.1, .56, -.06), cam(52.55, [10.9, 45.4], 380, .1, .52, .04)],
 "layers": [date(45.2, 52.55, "1797"),
            ZF(polys=[GH.COMMON_1771], color=GOLD, t0=0, fill_a=.35, fill_s=.05, sweep=False),
            ZF(regions=['Italy'], color=ITC, t0=48.3, fill_a=.46, land_only=False),
            {"type": "route", "points": [WARSAW, REGGIO], "curve": .12, "t0": 46.9, "t1": 48.1, "color": GOLD, "width": 4, "dash": 18},
            {"type": "label", "lonlat": [12.3, 43.1], "text": "ITALY", "t0": 48.35, "t1": 52.5, "size": 36},
            {"type": "mbubble", "lonlat": LEG, "icon": "note", "dx": .02, "dy": -.2, "r": .1, "tail": [0, 1], "t0": 50.35, "t1": 52.5}],
 "actors": [char("leg", "legionary", 38, [K(47.6, LEG)], show=[47.6, 52.6], states=[{"t": 47.6, "state": "march"}, {"t": 48.7, "state": "talk"}, {"t": 50.3, "state": "cheer"}], jumps=[{"t": 50.4, "dur": .4, "h": .12}], dust=False)] +
           [char(f"l{i}", "legionary", 30, [K(47.7 + .12 * i, [LEG[0] + dx, LEG[1] + dy])], show=[47.7 + .12 * i, 52.6], states=[{"t": 47.7, "state": "march"}, {"t": 50.3, "state": "cheer"}], jumps=[{"t": 50.5 + .1 * i, "dur": .4, "h": .1}], flip=dx > 0, dust=False) for i, (dx, dy) in enumerate(((-.5, -.12), (.55, -.1), (-.9, .1), (.95, .1)))],
 "fx": [{"type": "ripple", "lonlat": LEG, "t0": 50.35, "dur": 2.0, "radius_km": 100, "rings": 3, "color": ITC},
        {"type": "ripple", "lonlat": WARSAW, "t0": 51.0, "dur": 1.8, "radius_km": 200, "rings": 2, "color": GOLD}]})
S(45.1, 'whoosh_big', .45); S(46.9, 'zap_in', .3); S(47.8, 'drum_roll', .35); S(48.35, 'riser', .3); S(48.8, 'quill', .35); S(49.5, 'pluck', .5); S(50.35, 'sparkle', .35); S(50.6, 'cheer', .25)

# ================================================================== 10  52.52-55.1   Today: national anthem
shots.append({"type": "map", "t0": 52.55, "t1": 55.15, "plate": "eur", "sat": 1.0,
 "camera": [cam(52.55, [19.6, 52.4], 1100, -.25, .5, .1), cam(53.9, [19.4, 52.3], 820, .05, .52, -.05), cam(55.15, [19.3, 52.2], 700, .2, .5, .04)],
 "layers": [ZF(regions=['Poland'], color=GOLD, t0=52.6, fill_a=.58, fill_s=1.1),
            {"type": "label", "lonlat": [20.2, 53.3], "text": "NATIONAL ANTHEM", "t0": 53.55, "t1": 55.1, "size": 34},
            {"type": "mbubble", "lonlat": WARSAW, "icon": "note", "dx": .0, "dy": -.2, "r": .1, "tail": [0, 1], "t0": 52.9, "t1": 55.1}],
 "actors": [flag("fpl", "pl", 120, WARC, [52.9, 55.15], [52.9, 53.8])],
 "fx": [{"type": "ripple", "lonlat": WARSAW, "t0": 53.0, "dur": 2.0, "radius_km": 150, "rings": 3, "color": [255, 226, 160]}]})
S(52.55, 'whoosh', .35); S(52.65, 'pluck', .5); S(52.95, 'flag_snap', .35); S(53.8, 'sparkle', .35)

# ================================================================== 11  55.12-61.85   1898 Curie / polonium
shots.append({"type": "map", "t0": 55.15, "t1": 61.9, "plate": "eur", "sat": .85,
 "camera": [cam(55.15, [14, 50.5], 1700, .35, .5, .1), cam(56.4, [3.2, 49.2], 800, -.1, .54, -.08), cam(58.3, [2.4, 48.9], 420, .12, .57, .06), cam(59.6, [6.0, 50.0], 1050, .0, .5, -.04), cam(61.9, [14.5, 51.2], 1450, .15, .48, .05)],
 "layers": [date(55.25, 61.9, "1898"),
            ZF(regions=['Poland'], color=GOLD, t0=59.2, fill_a=.58, fill_s=1.1),
            {"type": "marker", "lonlat": PARIS, "t0": 56.0, "t1": 59.2, "color": [255, 226, 160]},
            {"type": "label", "lonlat": PARIS, "text": "PARIS", "t0": 56.2, "t1": 59.2, "size": 32, "dy": 80},
            {"type": "route", "points": [PARIS, WARSAW], "curve": -.1, "t0": 59.3, "t1": 60.9, "color": GOLD, "width": 5, "dash": 18},
            {"type": "mbubble", "lonlat": PARIS, "icon": "flask", "dx": .02, "dy": -.2, "r": .1, "tail": [0, 1], "t0": 57.8, "t1": 59.3},
            {"type": "text", "text": "Po  ·  84", "sub": "POLONIUM", "pos": [.5, .165], "t0": 58.3, "t1": 61.6, "size": 56, "weight": "serif_bold"}],
 "actors": [char("cur", "scientist", 52, [K(56.5, PARIS)], show=[56.5, 59.3], states=[{"t": 56.5, "state": "smile"}, {"t": 57.5, "state": "talk"}, {"t": 58.3, "state": "cheer"}], jumps=[{"t": 58.35, "dur": .4, "h": .12}], dust=False)],
 "fx": [{"type": "ripple", "lonlat": PARIS, "t0": 58.3, "dur": 1.8, "radius_km": 80, "rings": 3, "color": [150, 255, 190]},
        {"type": "ripple", "lonlat": WARSAW, "t0": 60.5, "dur": 1.6, "radius_km": 150, "rings": 3, "color": GOLD}]})
S(55.15, 'whoosh_big', .45); S(56.5, 'pop', .3); S(57.84, 'pop', .35); S(58.3, 'geiger', .5); S(58.35, 'sparkle', .4); S(59.3, 'zap_in', .3); S(60.0, 'pluck', .4); S(60.7, 'riser', .3)

# ================================================================== 12  61.86-65.8   1918 the empires collapse
EMP = [[RUSC, 'Russia', 63.85], [PRUC, None, 64.45], [AUSC, None, 65.0]]
shots.append({"type": "map", "t0": 61.9, "t1": 65.85, "plate": "eur", "sat": [[61.9, .6], [65.8, .35]],
 "camera": [cam(61.9, [23, 52.6], 1250, -.3, .5, .1), cam(63.6, [22.6, 52.0], 1500, .05, .52, -.06), cam(65.85, [22.4, 51.8], 1250, .18, .5, .05)],
 "layers": [date(62.35, 65.85, "1918"),
            ZF(regions=['Russia'], color=RUSC, t0=0, t1=64.6, fill_a=.42, land_only=False, sweep=False, out_s=1.4, fill_s=.05),
            ZF(polys=[GH.PRUSSIA_CORE] + [getattr(GH, n) for n in ('PRU1', 'PRU2', 'PRU2B', 'PRU3')], color=PRUC, t0=0, t1=65.1, fill_a=.55, sweep=False, out_s=1.4, fill_s=.05),
            ZF(regions=HAB, color=AUSC, t0=0, t1=65.6, fill_a=.5, land_only=False, sweep=False, out_s=1.4, fill_s=.05),
            ZF(polys=[getattr(GH, n) for n in ('RUS1', 'RUS2', 'RUS3')], color=RUSC, t0=0, t1=64.7, fill_a=.62, clip=CLIPC, sweep=False, out_s=1.4, fill_s=.05),
            ZF(polys=[getattr(GH, n) for n in ('AUS1', 'AUS3')], color=AUSC, t0=0, t1=65.7, fill_a=.62, clip=CLIPC, sweep=False, out_s=1.4, fill_s=.05)],
 "actors": [char("eru", "envoy_ru", 130, [K(62.4, RUS_E)], show=[62.4, 65.3], states=[{"t": 62.4, "state": "idle"}, {"t": 64.0, "state": "shock"}], shakes=[{"t": 64.0, "dur": 1.2}], dust=False),
            char("epr", "envoy_pr", 130, [K(62.5, [13.7, 52.0])], show=[62.5, 65.3], states=[{"t": 62.5, "state": "idle"}, {"t": 64.5, "state": "shock"}], shakes=[{"t": 64.5, "dur": 1.2}], dust=False),
            char("eau", "envoy_au", 130, [K(62.6, [16.4, 48.3])], show=[62.6, 65.3], states=[{"t": 62.6, "state": "idle"}, {"t": 65.0, "state": "shock"}], shakes=[{"t": 65.0, "dur": 1.2}], dust=False)],
 "fx": [{"type": "ash", "polygons": [GH.PRUSSIA_CORE], "t0": 64.4, "dur": 1.6, "count": 200, "seed": 12, "drift_km": 140, "color": [140, 180, 255]},
        {"type": "ash", "polygons": [GH.RUS3, GH.RUS2], "t0": 63.9, "dur": 1.6, "count": 200, "seed": 14, "drift_km": 140, "color": [255, 130, 170]},
        {"type": "ash", "polygons": [GH.AUS1, GH.AUS3], "t0": 64.95, "dur": 1.6, "count": 160, "seed": 17, "drift_km": 140, "color": [200, 160, 255]}]})
S(61.9, 'whoosh', .35); S(62.4, 'pop', .25); S(62.5, 'pop', .25); S(62.6, 'pop', .25); S(63.8, 'cello', .55); S(63.85, 'cannon', .45); S(64.45, 'slice', .5); S(65.0, 'slice', .5); S(65.1, 'crowd', .3)

# ================================================================== 13  65.85-70.15   11 Nov 1918: Poland returns
CHIEF = PL.land(21.0, 52.21, 2)
shots.append({"type": "map", "t0": 65.85, "t1": 67.35, "plate": "eur", "sat": [[65.85, .3], [67.35, .36]],
 "camera": [cam(65.85, [19.8, 52.2], 1300, -.3, .5, .1), cam(67.35, [20.4, 52.2], 800, .1, .53, -.06)],
 "layers": [date(65.9, 70.2, "11 NOVEMBER 1918"), ZF(polys=[GH.COMMON_1771], color=[200, 210, 225], t0=65.9, t1=67.4, fill_a=.05, fill_s=.4, sweep=False, rim=4, out_s=.3)]})
shots.append({"type": "map", "t0": 67.35, "t1": 70.2, "plate": "pol", "sat": [[67.35, .4], [69.2, 1.05]],
 "camera": [cam(67.35, [20.2, 52.2], 900, .12, .53, -.06), cam(68.6, [21.0, 52.2], 420, -.1, .56, .06), cam(70.2, [20.6, 52.1], 700, .16, .5, -.04)],
 "layers": [date(65.9, 70.2, "11 NOVEMBER 1918"),
            ZF(regions=['Poland'], color=GOLD, t0=67.4, fill_a=.62, fill_s=1.3),
            {"type": "label", "lonlat": [20.3, 53.4], "text": "POLAND", "t0": 68.6, "t1": 70.2, "size": 44}],
 "actors": [flag("fpl", "pl", 95, CHIEF, [67.9, 70.25], [67.9, 68.9]),
            char("chief", "chief", 36, [K(67.4, CHIEF)], show=[67.4, 70.25], states=[{"t": 67.4, "state": "salute"}, {"t": 68.6, "state": "cheer"}], jumps=[{"t": 68.7, "dur": .45, "h": .14}, {"t": 69.4, "dur": .45, "h": .14}], dust=False)] +
           [char(f"c{i}", "citizen", 28, [K(67.5 + .12 * i, [CHIEF[0] + dx, CHIEF[1] + dy])], show=[67.5 + .12 * i, 70.25], states=[{"t": 67.5, "state": "smile"}, {"t": 68.6, "state": "cheer"}], jumps=[{"t": 68.75 + .1 * i, "dur": .45, "h": .13}], flip=dx > 0, dust=False) for i, (dx, dy) in enumerate(((-.7, .03), (.75, .02), (-.42, -.13), (.45, -.13)))],
 "fx": [{"type": "ripple", "lonlat": WARSAW, "t0": 67.4, "dur": 2.4, "radius_km": 260, "rings": 4, "color": GOLD},
        {"type": "confetti", "lonlat": CHIEF, "t0": 68.6, "dur": 2.4, "count": 130},
        {"type": "ash", "polygons": [GH.COMMON_1771], "t0": 67.35, "dur": 2.6, "count": 300, "seed": 21, "reverse": True, "drift_km": 120, "color": [255, 214, 130]}]})
S(65.85, 'whoosh_big', .45); S(66.6, 'church_bell', .55); S(67.4, 'riser', .4); S(67.5, 'pluck', .55); S(67.95, 'flag_snap', .4); S(68.0, 'sparkle', .5); S(68.2, 'crowd', .4); S(68.65, 'cheer', .35); S(68.7, 'sparkle', .35)

# ================================================================== transitions + global overlays
trans = [{"t": 11.3, "type": "zoom"}, {"t": 13.9, "type": "zoom"}, {"t": 18.75, "type": "whip", "dir": 1}, {"t": 26.75, "type": "whip", "dir": -1}, {"t": 32.2, "type": "flash"}, {"t": 37.45, "type": "zoom"}, {"t": 39.95, "type": "whip", "dir": 1}, {"t": 45.1, "type": "whip", "dir": -1},
         {"t": 52.55, "type": "zoom"}, {"t": 55.15, "type": "whip", "dir": 1}, {"t": 61.9, "type": "dip"}, {"t": 65.85, "type": "zoom"}, {"t": 35.0, "type": "zoom"}, {"t": 67.35, "type": "zoom"}]
st.transitions = trans
st.grade = [{"t0": 4.7, "t1": 6.4, "type": "cold", "amt": .35}]
TL = {"type": "timeline", "t0": .6, "t1": 69.6, "span": [1765, 1925], "events": [1772, 1795, 1918], "y": .955, "x": [.13, .87],
      "key": [[.3, 1795], [8.4, 1795], [10.9, 1918], [13.0, 1918], [13.9, 1791], [22.2, 1791], [22.9, 1772], [24.7, 1772], [25.4, 1793], [26.8, 1793], [27.3, 1794], [32.1, 1794], [32.7, 1795], [44.9, 1795], [45.6, 1797], [55.0, 1797], [55.5, 1898], [61.8, 1898], [62.4, 1918], [70.2, 1918]]}
st.save('scenes.json', fmt='9x16', exposure=1.2, tail=1.0, voice='voiceover.wav', overlays=[TL], bloom={"thr": 170, "amt": .30, "sigma": 14}, ssaa=2.0)
