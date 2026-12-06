// Renders a scene.json built by scripts/vox.py: a list of beats, each a z-ordered list of collage elements
// in 1920x1080 px with frame timings relative to the beat start. All layout decisions are made in Python;
// this file only knows how to draw each element type.
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, random, Sequence, staticFile, useCurrentFrame } from "remotion";
import { loadFont as loadCaslon } from "@remotion/google-fonts/LibreCaslonText";
import { loadFont as loadMarker } from "@remotion/google-fonts/PermanentMarker";
import { loadFont as loadElite } from "@remotion/google-fonts/SpecialElite";
import { loadFont as loadAnton } from "@remotion/google-fonts/Anton";
import { boil, BrushLayer, clamp, Layer, LayersProvider, progress, Tex, Typed, useStepped } from "./kit";

const { fontFamily: caslon } = loadCaslon("normal", { weights: ["400", "700"], subsets: ["latin"] });
const { fontFamily: marker } = loadMarker("normal", { weights: ["400"], subsets: ["latin"] });
const { fontFamily: elite } = loadElite("normal", { weights: ["400"], subsets: ["latin"] });
const { fontFamily: anton } = loadAnton("normal", { weights: ["400"], subsets: ["latin"] });

// Palette: dull warm-white board, black ink, one yellow highlight, beige paper for sheets.
const BOARD = "#E4DFD3";
const INK = "#1D1C20";
const YEL = "#EDBD2E";
const BEIGE = "#D8CBB0";
const PAPER = "#EEEAE1";
const FONTS: Record<string, React.CSSProperties> = {
  serif: { fontFamily: caslon },
  serifBold: { fontFamily: caslon, fontWeight: 700 },
  elite: { fontFamily: elite, letterSpacing: "0.12em" },
  marker: { fontFamily: marker },
  anton: { fontFamily: anton },
};

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type El = Record<string, any>;
type Beat = { start: number; end: number; dots?: boolean; push?: number; elements: El[]; top?: El[] };
export type Scene = {
  fps: number; width: number; height: number; duration: number;
  voice?: { src: string; start: number }; layers: Layer[]; beats: Beat[]; sfx: [string, number, number, number][];
};

/* ---------------- board, camera, overlay ---------------- */

const Board: React.FC<{ dots?: boolean }> = ({ dots }) => (
  <AbsoluteFill style={{ background: BOARD }}>
    <Tex src="tex/paper.jpg" style={{ mixBlendMode: "multiply", opacity: 0.22 }} />
    {dots && (
      <AbsoluteFill style={{
        backgroundImage: "radial-gradient(circle, rgba(29,28,32,0.6) 1.7px, transparent 2.3px)",
        backgroundSize: "96px 96px", backgroundPosition: "30px 40px",
      }} />
    )}
  </AbsoluteFill>
);

// Slow stepped push-in with a little hand-held drift that only changes every 6 frames.
const Camera: React.FC<{ id: string; children: React.ReactNode; push: number; dur: number }> = ({ id, children, push, dur }) => {
  const step = useStepped(2);
  const s = 1 + push * Math.min(1, step / dur);
  const j = boil(`cam${id}`, Math.floor(step / 6), 0.8);
  return (
    <AbsoluteFill style={{ transform: `translate(${j.x}px, ${j.y}px) scale(${s}) rotate(${j.r * 0.2}deg)` }}>
      {children}
    </AbsoluteFill>
  );
};

// Screen-print mesh + paper specks over everything. The specks only move every 12 frames.
const PaperOverlay: React.FC = () => {
  const step = Math.floor(useCurrentFrame() / 12);
  const ox = Math.floor(random(`sx${step}`) * 200), oy = Math.floor(random(`sy${step}`) * 120);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{
        mixBlendMode: "multiply",
        backgroundImage:
          "repeating-linear-gradient(0deg, rgba(70,60,45,0.05) 0 1px, transparent 1px 4px), repeating-linear-gradient(90deg, rgba(70,60,45,0.05) 0 1px, transparent 1px 4px)",
      }} />
      <Tex src="tex/specks.jpg" style={{ mixBlendMode: "multiply", opacity: 0.18, transform: `scale(1.25) translate(${-ox / 5}px, ${-oy / 5}px)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(60,45,20,0.08) 100%)" }} />
    </AbsoluteFill>
  );
};

/* ---------------- element types ---------------- */

// Something stuck down by hand: drops in slightly large on twos, then sits with a slow wobble.
const Slapped: React.FC<{ id: string; el: El; children: React.ReactNode; shadow?: boolean }> = ({ id, el, children, shadow = true }) => {
  const step = useStepped(2);
  const at = el.at ?? 0;
  if (step < at) return null;
  const s = interpolate(step - at, [0, 6], [1.08, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const b = boil(id, Math.floor(step / 6), 0.8);
  return (
    <div style={{
      position: "absolute", left: el.x, top: el.y, width: el.w, height: el.h,
      transform: `translate(${b.x}px, ${b.y}px) rotate(${(el.rot ?? 0) + b.r}deg) scale(${s})`,
      filter: shadow ? "drop-shadow(0 10px 14px rgba(40,30,10,0.22))" : undefined,
    }}>{children}</div>
  );
};

const Cutout: React.FC<{ el: El; id: string }> = ({ el, id }) => {
  const step = useStepped(2);
  const wg = el.wiggle;
  let rot = 0;
  if (wg && step >= wg.from && step < wg.to) rot = [-6, 3, -3, 6, -5, 2][Math.floor(step / 4) % 6];
  return (
    <Slapped id={id} el={el}>
      <Img src={staticFile(el.src)} style={{ width: "100%", height: "100%" }} />
      {wg && (
        <Img src={staticFile(wg.src)} style={{
          position: "absolute", left: wg.x, top: wg.y, width: wg.w, height: wg.h,
          transformOrigin: `${wg.pivot[0] - wg.x}px ${wg.pivot[1] - wg.y}px`,
          transform: `rotate(${rot}deg)`, filter: "drop-shadow(0 4px 5px rgba(40,30,10,0.3))",
        }} />
      )}
    </Slapped>
  );
};

const Grid: React.FC<{ el: El }> = ({ el }) => {
  const a = el.alpha ?? 0.32, p = el.pitch ?? 38;
  return (
    <div style={{
      position: "absolute", left: el.x, top: el.y, width: el.w, height: el.h, transform: `rotate(${el.rot ?? 0}deg)`,
      backgroundImage: `repeating-linear-gradient(0deg, rgba(29,28,32,${a}) 0 1.5px, transparent 1.5px ${p}px), repeating-linear-gradient(90deg, rgba(29,28,32,${a}) 0 1.5px, transparent 1.5px ${p}px)`,
    }} />
  );
};

// A clipped newspaper column with a real headline and body copy.
const Clipping: React.FC<{ el: El; id: string }> = ({ el, id }) => (
  <Slapped id={id} el={el}>
    <div style={{
      position: "absolute", inset: 0, background: PAPER, padding: "22px 24px", color: "#2a2a2a", overflow: "hidden",
      clipPath: "polygon(0 0, 100% 1%, 99% 96%, 92% 98%, 84% 96%, 74% 99%, 63% 97%, 52% 100%, 40% 97%, 28% 99%, 16% 96%, 6% 99%, 0 97%)",
    }}>
      <Tex src="tex/paper.jpg" style={{ mixBlendMode: "multiply", opacity: 0.4 }} />
      <div style={{ position: "relative", fontFamily: caslon, fontWeight: 700, fontSize: el.hsize ?? 30, lineHeight: 1.05, textTransform: "uppercase" }}>
        {el.headline}
      </div>
      <div style={{ position: "relative", height: 1, background: "#2a2a2a", margin: "10px 0 8px" }} />
      {el.dek && <div style={{ position: "relative", fontFamily: caslon, fontStyle: "italic", fontSize: 17, marginBottom: 8 }}>{el.dek}</div>}
      <div style={{ position: "relative", fontFamily: caslon, fontSize: 14, lineHeight: 1.35, columnCount: 2, columnGap: 16, textAlign: "justify" }}>
        {el.body}
      </div>
    </div>
  </Slapped>
);

// Yellow label with typewriter text, like a strip of tape written on.
const Tag: React.FC<{ el: El }> = ({ el }) => {
  const step = useStepped(2);
  if (step < el.at) return null;
  return (
    <div style={{
      position: "absolute", left: el.x, top: el.y, background: YEL, padding: "6px 14px 4px", transform: `rotate(${el.rot ?? -2}deg)`,
      fontFamily: elite, fontSize: el.size ?? 24, letterSpacing: "0.14em", color: INK, whiteSpace: "pre",
      boxShadow: "0 2px 3px rgba(40,30,10,0.18)",
    }}>
      <Typed text={el.text} from={el.at} cps={3} />
    </div>
  );
};

const TypedLines: React.FC<{ el: El }> = ({ el }) => (
  <div style={{
    position: "absolute", left: el.x, top: el.y, color: el.color === "muted" ? "rgba(29,28,32,0.65)" : INK,
    textAlign: el.align ?? "left", transform: el.align === "center" ? "translateX(-50%)" : undefined,
  }}>
    {el.lines.map((ln: El, i: number) => (
      <Typed key={i} text={ln.text} from={ln.at} cps={el.cps ?? 2}
        style={{ ...FONTS[el.font ?? "serif"], fontSize: el.size, lineHeight: el.lh ?? 1.12 }} />
    ))}
  </div>
);

// Marker handwriting revealed left to right.
const Hand: React.FC<{ el: El }> = ({ el }) => {
  const frame = useCurrentFrame();
  const p = progress(frame, el.from, el.to, Easing.linear);
  if (p <= 0) return null;
  return (
    <div style={{
      position: "absolute", left: el.x, top: el.y, fontFamily: marker, fontSize: el.size, color: INK, whiteSpace: "pre",
      lineHeight: 1.05, transform: `rotate(${el.rot ?? -3}deg)`, clipPath: `inset(-30% ${(1 - p) * 110 - 10}% -30% -5%)`,
    }}>{el.text}</div>
  );
};

// Ransom-note letters cut from different papers, stuck down one per frame.
const Ransom: React.FC<{ el: El }> = ({ el }) => {
  const step = useStepped(1);
  const styles: React.CSSProperties[] = [
    { background: INK, color: "#F1EDE4", fontFamily: caslon, fontWeight: 700 },
    { background: "#F1EDE4", color: INK, fontFamily: anton },
    { background: YEL, color: INK, fontFamily: caslon, fontWeight: 700 },
    { background: "#F1EDE4", color: INK, fontFamily: elite },
    { background: INK, color: YEL, fontFamily: anton },
  ];
  const chars: string[] = Array.from(el.text);
  return (
    <div style={{
      position: "absolute", left: el.x, top: el.y, display: "flex", alignItems: "flex-end", gap: Math.round(el.size * 0.05),
      transform: el.align === "center" ? "translateX(-50%)" : undefined,
    }}>
      {chars.map((ch, i) => {
        const at = el.at + i;
        if (ch === " ") return <div key={i} style={{ width: el.size * 0.35 }} />;
        if (step < at) return <div key={i} style={{ visibility: "hidden", fontFamily: anton, fontSize: el.size, padding: "8px 10px 4px" }}>{ch}</div>;
        const st = styles[(i * 3 + 1) % styles.length];
        const rot = (random(`rr${el.text}${i}`) - 0.5) * 12;
        const dy = (random(`ry${el.text}${i}`) - 0.5) * el.size * 0.18;
        const pop = interpolate(step - at, [0, 3], [1.25, 1], clamp);
        return (
          <div key={i} style={{
            ...st, fontSize: el.size * (0.9 + random(`rs${el.text}${i}`) * 0.22), lineHeight: 1, padding: `${el.size * 0.1}px ${el.size * 0.13}px ${el.size * 0.05}px`,
            transform: `translateY(${dy}px) rotate(${rot}deg) scale(${pop})`, boxShadow: "0 3px 4px rgba(40,30,10,0.25)",
          }}>{ch}</div>
        );
      })}
    </div>
  );
};

// Beige sheet with a torn left edge.
const Sheet: React.FC<{ el: El }> = ({ el }) => (
  <div style={{
    position: "absolute", left: el.x, top: el.y, width: el.w, height: el.h, background: el.color === "paper" ? PAPER : BEIGE,
    clipPath: "polygon(2% 0, 100% 0, 100% 100%, 0 100%, 1.5% 90%, 0.4% 80%, 2.2% 70%, 0.6% 60%, 2% 50%, 0.3% 40%, 1.8% 30%, 0.5% 20%, 2.4% 10%)",
    filter: "drop-shadow(-6px 0 10px rgba(40,30,10,0.2))",
  }}>
    <Tex src="tex/paper.jpg" style={{ mixBlendMode: "multiply", opacity: 0.45 }} />
  </div>
);

// A big sheet of warm paper that slides in from the right with its torn edge leading; optional graph grid.
const Slide: React.FC<{ el: El }> = ({ el }) => {
  const frame = useCurrentFrame();
  const at = el.at ?? 0;
  const left = interpolate(frame, [at, at + 7], [2000, 70], { ...clamp, easing: Easing.out(Easing.cubic) });
  const torn = Array.from({ length: 24 }, (_, i) => `${(random(`torn${i}`) * 2.2).toFixed(2)}% ${(100 - i * 100 / 23).toFixed(2)}%`);
  return (
    <div style={{ position: "absolute", left, top: -60, width: 1960, height: 1200, filter: "drop-shadow(-10px 0 14px rgba(40,30,10,0.25))" }}>
      <div style={{ position: "absolute", inset: 0, background: "#ECE8DE", clipPath: `polygon(3% 0, 100% 0, 100% 100%, ${torn.join(", ")})` }}>
        <Tex src="tex/paper.jpg" style={{ mixBlendMode: "multiply", opacity: 0.35 }} />
        {el.grid && (
          <div style={{
            position: "absolute", left: 80, top: 0, right: 0, bottom: 0,
            backgroundImage:
              "repeating-linear-gradient(0deg, rgba(29,28,32,0.2) 0 1px, transparent 1px 32px), repeating-linear-gradient(90deg, rgba(29,28,32,0.2) 0 1px, transparent 1px 32px)",
          }} />
        )}
      </div>
    </div>
  );
};

// Ink dots on data points, stamped in one after another.
const Dots: React.FC<{ el: El }> = ({ el }) => {
  const step = useStepped(2);
  return (
    <>
      {el.pts.map((p: number[], i: number) => step >= el.at + i * (el.every ?? 1) ? (
        <div key={i} style={{
          position: "absolute", left: p[0] - el.r, top: p[1] - el.r, width: el.r * 2, height: el.r * 2, borderRadius: "50%",
          background: INK, boxShadow: `0 0 0 3px ${BOARD}`,
        }} />
      ) : null)}
    </>
  );
};

const Element: React.FC<{ el: El; id: string }> = ({ el, id }) => {
  switch (el.t) {
    case "grid": return <Grid el={el} />;
    case "clipping": return <Clipping el={el} id={id} />;
    case "cutout": return <Cutout el={el} id={id} />;
    case "brush": return <BrushLayer id={el.id} from={el.from} to={el.to} until={el.until} ease={el.ease} />;
    case "tag": return <Tag el={el} />;
    case "typed": return <TypedLines el={el} />;
    case "hand": return <Hand el={el} />;
    case "ransom": return <Ransom el={el} />;
    case "sheet": return <Sheet el={el} />;
    case "slide": return <Slide el={el} />;
    case "dots": return <Dots el={el} />;
    default: return null;
  }
};

const BeatView: React.FC<{ beat: Beat; index: number }> = ({ beat, index }) => (
  <AbsoluteFill>
    <Board dots={beat.dots} />
    <Camera id={`b${index}`} dur={beat.end - beat.start} push={beat.push ?? 0.03}>
      {beat.elements.map((el, k) => <Element key={k} el={el} id={`b${index}e${k}`} />)}
    </Camera>
    <PaperOverlay />
    {(beat.top ?? []).map((el, k) => <Element key={k} el={el} id={`b${index}t${k}`} />)}
  </AbsoluteFill>
);

export const Main: React.FC<Scene> = (scene) => (
  <LayersProvider layers={scene.layers}>
    <AbsoluteFill style={{ background: BOARD }}>
      {scene.beats.map((b, i) => (
        <Sequence key={i} from={b.start} durationInFrames={Math.max(1, b.end - b.start)}><BeatView beat={b} index={i} /></Sequence>
      ))}
      {scene.voice && <Sequence from={scene.voice.start}><Audio src={staticFile(scene.voice.src)} /></Sequence>}
      {scene.sfx.map(([name, at, len, vol], i) => (
        <Sequence key={`s${i}`} from={at} durationInFrames={len}>
          <Audio src={staticFile(`audio/sfx_${name}.mp3`)} volume={(f) => vol * interpolate(f, [len - 6, len], [1, 0], clamp)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  </LayersProvider>
);
