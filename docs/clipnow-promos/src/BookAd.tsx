// Book ads (30 s, 1080×1920) — one per AI creator's digital book. Real cover + real pages from the PDF,
// the creator's photo, the price, and their link-in-bio. Each ad is re-skinned in its book's own colours.
// Grammar: photo push + letterpress hook, spotlight cover swing, card-stack page drops, digit-roll price, outro.
import React from 'react';
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import { EASE, mix, ramp, softShadow } from './Polish';

export const SERIF = 'Georgia, "Liberation Serif", serif';
export const SANS = 'Inter, "Liberation Sans", Arial, sans-serif';
export const MONO = '"JetBrains Mono", monospace';
export const clamp = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };

export type W = { t: string; a?: boolean; br?: boolean };
export const words = (s: string, accent: string[] = [], br: string[] = []): W[] => s.split(' ').map((t) => ({ t, a: accent.includes(t), br: br.includes(t) }));

export type Book = {
  id: string; photo: string; name: string; tag: string; hook: W[]; coverLine: W[];
  pages: { src: string; line: W[] }[]; price: string; sub: string; url: string; note: string;
  theme: { bg: string; bg2: string; accent: string; text: string; muted: string; ink: string };
  face?: string;   // outro circle photo (defaults to photo)
  music: string; startFrom: number; beat: number;   // beat = frames per beat, music trimmed so frame 0 is a beat
};
export const BOOK_TOTAL = 900;

export const Press: React.FC<{ w: W[]; start: number; size: number; color: string; accent: string; align?: 'left' | 'center'; each?: number }> = ({ w, start, size, color, accent, align = 'center', each = 4 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ fontFamily: SERIF, fontSize: size, lineHeight: 1.1, color, letterSpacing: '-0.015em', display: 'flex', flexWrap: 'wrap', justifyContent: align === 'center' ? 'center' : 'flex-start', columnGap: '0.24em' }}>
      {w.map((x, i) => {
        const t = interpolate(f, [start + i * each, start + i * each + 9], [0, 1], { ...clamp, easing: (v) => EASE.out(v) });
        return (
          <React.Fragment key={i}>
            <span style={{ display: 'inline-block', opacity: t, transform: `scale(${1.28 - 0.28 * t})`, filter: `blur(${(1 - t) * 7}px)`, fontStyle: x.a ? 'italic' : 'normal', color: x.a ? accent : undefined }}>{x.t}</span>
            {x.br && <span style={{ flexBasis: '100%', height: 0 }} />}
          </React.Fragment>
        );
      })}
    </div>
  );
};

export const Exit: React.FC<{ d: number; children: React.ReactNode }> = ({ d, children }) => {
  const f = useCurrentFrame(); const o = ramp(f, d - 7, 7, EASE.exit);
  return <AbsoluteFill style={{ opacity: 1 - o, transform: `translateY(${-o * 40}px) scale(${1 - o * 0.04})` }}>{children}</AbsoluteFill>;
};

export const Stage: React.FC<{ b: Book; children?: React.ReactNode; glowY?: number }> = ({ b, children, glowY = 35 }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, ${b.theme.bg2} 0%, ${b.theme.bg} 60%)` }}>
    <AbsoluteFill style={{ background: `radial-gradient(1000px 800px at 50% ${glowY}%, ${b.theme.accent}26, transparent 70%)` }} />
    {children}
  </AbsoluteFill>
);

// ── 1 · Hook: the creator's photo, slow push, hook line ──
export const Hook: React.FC<{ b: Book; d: number }> = ({ b, d }) => {
  const f = useCurrentFrame();
  const z = mix(1.12, 1.0, ramp(f, 0, d, EASE.smooth));
  return (
    <AbsoluteFill style={{ background: b.theme.bg }}>
      <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1240, overflow: 'hidden' }}>
        <Img src={staticFile(b.photo)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 20%', transform: `scale(${z})`, transformOrigin: '50% 30%' }} />
        <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(180deg, ${b.theme.bg}00 62%, ${b.theme.bg} 100%)` }} />
      </div>
      <div style={{ position: 'absolute', left: 70, right: 70, top: 1250 }}>
        <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.22em', color: b.theme.accent, textTransform: 'uppercase', opacity: ramp(f, 2, 8, EASE.out) }}>{b.name} · {b.tag}</div>
        <div style={{ marginTop: 20 }}><Press w={b.hook} start={6} size={92} color={b.theme.text} accent={b.theme.accent} align="left" /></div>
      </div>
    </AbsoluteFill>
  );
};

// ── 2 · The cover: spotlight swing to centre (spotlight-hero-card) ──
const Cover: React.FC<{ b: Book; d: number }> = ({ b, d }) => {
  const f = useCurrentFrame();
  const t = spring({ frame: f, fps: 30, config: { damping: 16, stiffness: 70 } });
  const ry = mix(-38, -10, t) + 8 * ramp(f, 20, d - 20, EASE.smooth);
  const rx = mix(14, 4, t);
  const s = mix(0.72, 1, t) * mix(1, 1.04, ramp(f, 20, d, EASE.smooth));
  const W0 = 720, H0 = Math.round(720 * 11 / 8.5);
  const sheen = ramp(f, 26, 24, EASE.smooth);
  const light = ramp(f, 0, 18, EASE.out);
  return (
    <Stage b={b} glowY={42}>
      <AbsoluteFill style={{ background: `radial-gradient(520px 900px at 50% 48%, ${b.theme.text}14, transparent 70%)`, opacity: light }} />
      <div style={{ position: 'absolute', left: (1080 - W0) / 2, top: 250, width: W0, height: H0, perspective: 1800 }}>
        <div style={{ position: 'absolute', inset: 0, transform: `rotateY(${ry}deg) rotateX(${rx}deg) scale(${s})`, borderRadius: 10, overflow: 'hidden',
          boxShadow: `14px 0 0 -4px ${b.theme.ink}, ${softShadow(60, { color: '#000000', strength: 2.6 })}` }}>
          <Img src={staticFile(`book/${b.id}-p1.png`)} style={{ width: '100%', height: '100%', display: 'block' }} />
          {sheen > 0 && sheen < 1 && <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(105deg, transparent ${mix(-30, 120, sheen) - 16}%, rgba(255,255,255,0.35) ${mix(-30, 120, sheen)}%, transparent ${mix(-30, 120, sheen) + 16}%)` }} />}
        </div>
      </div>
      <div style={{ position: 'absolute', left: 70, right: 70, top: 1500 }}>
        <Press w={b.coverLine} start={14} size={70} color={b.theme.text} accent={b.theme.accent} />
      </div>
    </Stage>
  );
};

// ── 3 · Inside the book: real pages land one per two beats (card-stack) with what each one gives you ──
const Pages: React.FC<{ b: Book; d: number }> = ({ b, d }) => {
  const f = useCurrentFrame();
  const step = Math.floor((d - 20) / b.pages.length);
  const PW = 960, PH = Math.round(960 * 11 / 8.5), VH = 1000;   // page shown 960 wide in a 1000-tall window that pans down
  const cur = Math.min(b.pages.length - 1, Math.max(0, Math.floor((f - 4) / step)));
  return (
    <Stage b={b} glowY={55}>
      <div style={{ position: 'absolute', left: 70, right: 70, top: 290, height: 240 }}>
        <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.22em', color: b.theme.accent, textTransform: 'uppercase' }}>Inside · {cur + 1} / {b.pages.length}</div>
        {b.pages.map((p, i) => (f >= 4 + i * step && (i === cur)) ? (
          <Sequence key={i} from={4 + i * step} layout="none"><div style={{ marginTop: 18 }}><Press w={p.line} start={0} size={74} color={b.theme.text} accent={b.theme.accent} align="left" each={3} /></div></Sequence>
        ) : null)}
      </div>
      <div style={{ position: 'absolute', inset: 0, perspective: 1800 }}>
        {b.pages.map((p, i) => {
          const at = 4 + i * step;
          if (f < at) return null;
          const k = spring({ frame: f - at, fps: 30, config: { damping: 14, stiffness: 140 } });
          const y = (1 - k) * 1300;
          const rot = ((i % 2 ? 1 : -1) * (3 + i)) * (1 - 0.6 * k) + (i % 2 ? 2 : -2) * k;
          const under = Math.max(0, cur - i);
          return (
            <div key={i} style={{ position: 'absolute', left: (1080 - PW) / 2, top: 560, width: PW, height: VH, borderRadius: 14, overflow: 'hidden', background: '#fff',
              transform: `translateY(${y}px) rotate(${rot * 0.5}deg) scale(${1 - under * 0.03})`, boxShadow: softShadow(10 + (1 - k) * 50, { color: '#000000', strength: 2.2 }), filter: `brightness(${1 - under * 0.12})` }}>
              <Img src={staticFile(p.src)} style={{ width: PW, height: PH, display: 'block', transform: `translateY(${-(PH - VH) * 0.85 * ramp(f, at + 12, step, EASE.smooth)}px)` }} />
            </div>
          );
        })}
      </div>
    </Stage>
  );
};

// ── 4 · Price: digit roll ──
const DIG = '0123456789';
const Roll: React.FC<{ ch: string; delay: number; size: number }> = ({ ch, delay, size }) => {
  const f = useCurrentFrame();
  if (ch < '0' || ch > '9') return <span style={{ display: 'inline-block', height: size, lineHeight: `${size}px` }}>{ch}</span>;
  const t = interpolate(f, [delay, delay + 24], [0, 1], { ...clamp, easing: (x) => EASE.out(x) });
  const off = (10 + DIG.indexOf(ch)) * t * size;
  return (<span style={{ display: 'inline-block', height: size, overflow: 'hidden' }}><span style={{ display: 'block', transform: `translateY(${-off}px)` }}>
    {(DIG + DIG).split('').map((x, j) => <span key={j} style={{ display: 'block', height: size, lineHeight: `${size}px` }}>{x}</span>)}</span></span>);
};
export const Price: React.FC<{ b: Book; d: number }> = ({ b }) => {
  const f = useCurrentFrame();
  const c = spring({ frame: f, fps: 30, config: { damping: 15, stiffness: 90 } });
  const SZ = 230;
  return (
    <Stage b={b} glowY={45}>
      <div style={{ position: 'absolute', left: 300, top: 260, width: 480, height: Math.round(480 * 11 / 8.5), transform: `translateY(${(1 - c) * 300}px) rotate(${mix(-12, -4, c)}deg)`, opacity: Math.min(1, c * 2),
        borderRadius: 8, overflow: 'hidden', boxShadow: softShadow(50, { color: '#000000', strength: 2.4 }) }}>
        <Img src={staticFile(`book/${b.id}-p1.png`)} style={{ width: '100%', height: '100%' }} />
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 960, textAlign: 'center' }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: SZ, letterSpacing: '-0.04em', color: b.theme.accent, display: 'flex', justifyContent: 'center', fontVariantNumeric: 'tabular-nums' }}>
          {b.price ? b.price.split('').map((ch, i) => <Roll key={i} ch={ch} delay={10 + i * 3} size={SZ} />)
            : <span style={{ fontSize: 150, transform: `scale(${0.8 + 0.2 * c})` }}>{b.tag}</span> /* no prices in ads (owner rule, 2026-11-27): the tag instead */}
        </div>
        <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 44, color: b.theme.text, marginTop: 26, opacity: ramp(f, 30, 10, EASE.out) }}>Instant PDF download</div>
        <div style={{ fontFamily: MONO, fontSize: 28, letterSpacing: '0.14em', color: b.theme.muted, textTransform: 'uppercase', marginTop: 18, opacity: ramp(f, 38, 10, EASE.out) }}>{b.sub}</div>
      </div>
    </Stage>
  );
};

// ── 5 · Outro: photo + link in bio ──
export const Outro: React.FC<{ b: Book }> = ({ b }) => {
  const f = useCurrentFrame();
  const p = spring({ frame: f, fps: 30, config: { damping: 13, stiffness: 140 } });
  const bio = ramp(f, 10, 16, EASE.overshoot);
  const bob = Math.sin((f / 30) * Math.PI * 2.2) * 8 * ramp(f, 26, 10, EASE.out);
  return (
    <Stage b={b} glowY={38}>
      <AbsoluteFill style={{ alignItems: 'center' }}>
        <div style={{ marginTop: 330, width: 380, height: 380, borderRadius: '50%', overflow: 'hidden', border: `6px solid ${b.theme.accent}`, transform: `scale(${mix(0.6, 1, p)})`, opacity: Math.min(1, p * 2), boxShadow: softShadow(40, { color: '#000000', strength: 2 }) }}>
          <Img src={staticFile(b.face ?? b.photo)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 12%' }} />
        </div>
        <div style={{ marginTop: 40, fontFamily: SERIF, fontSize: 84, color: b.theme.text, opacity: ramp(f, 2, 8, EASE.out) }}>{b.name}</div>
        <div style={{ marginTop: 50, opacity: Math.min(1, ramp(f, 10, 8, EASE.out)), transform: `translateY(${(1 - bio) * 40 + bob}px) scale(${mix(0.85, 1, bio)})`, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{ width: 0, height: 0, borderLeft: '26px solid transparent', borderRight: '26px solid transparent', borderBottom: `30px solid ${b.theme.accent}` }} />
          <div style={{ padding: '24px 56px', borderRadius: 999, background: b.theme.accent, color: b.theme.ink, fontFamily: SANS, fontWeight: 800, fontSize: 56 }}>The link is in my bio</div>
        </div>
        <div style={{ marginTop: 40, fontFamily: MONO, fontSize: 36, color: b.theme.text, opacity: ramp(f, 16, 10, EASE.out) }}>{b.url}</div>
        <div style={{ position: 'absolute', left: 70, right: 70, top: 1330, textAlign: 'center', fontFamily: SANS, fontSize: 34, lineHeight: 1.4, color: b.theme.muted, opacity: ramp(f, 20, 10, EASE.out) }}>{b.note}</div>
      </AbsoluteFill>
    </Stage>
  );
};

export const BookAd: React.FC<{ b: Book; bgm?: boolean }> = ({ b, bgm = true }) => {
  const f = useCurrentFrame();
  const bar = 4 * b.beat;
  const cut = (sec: number) => Math.round(Math.round((sec * 30) / bar) * bar);
  const T = [0, cut(4), cut(8), cut(20), cut(24), BOOK_TOTAL];
  const shots: [React.FC<{ b: Book; d: number }>, number, number][] = [[Hook, T[0], T[1]], [Cover, T[1], T[2]], [Pages, T[2], T[3]], [Price, T[3], T[4]]];
  const pageStep = Math.floor((T[3] - T[2] - 20) / b.pages.length);
  const sfx: { at: number; src: string; v: number }[] = [
    { at: 0, src: 'audio/whoosh.wav', v: 0.3 }, { at: T[1], src: 'audio/whoosh.wav', v: 0.5 }, { at: T[1] + 26, src: 'audio/sparkle.wav', v: 0.3 },
    ...b.pages.map((_, i) => ({ at: T[2] + 4 + i * pageStep + 6, src: 'audio/tick.wav', v: 0.4 })),
    { at: T[3], src: 'audio/whoosh.wav', v: 0.45 }, { at: T[3] + 30, src: 'audio/impact.wav', v: 0.45 },
    { at: T[4] - 40, src: 'audio/riser.wav', v: 0.3 }, { at: T[4], src: 'audio/impact.wav', v: 0.55 }, { at: T[4] + 10, src: 'audio/sparkle.wav', v: 0.35 },
  ];
  return (
    <AbsoluteFill style={{ background: b.theme.bg }}>
      {shots.map(([C, a, z], i) => (
        <Sequence key={i} from={a} durationInFrames={z - a}><Exit d={z - a}><C b={b} d={z - a} /></Exit></Sequence>
      ))}
      <Sequence from={T[4]} durationInFrames={BOOK_TOTAL - T[4]}><Outro b={b} /></Sequence>
      <div style={{ position: 'absolute', left: 40, top: 205, padding: '8px 18px', borderRadius: 10, background: 'rgba(0,0,0,0.6)', border: '1px solid rgba(255,255,255,0.25)', fontFamily: MONO, fontWeight: 700, fontSize: 28, color: '#fff' }}>#ad · AI-generated creator</div>
      {bgm && <Audio src={staticFile(b.music)} startFrom={b.startFrom} volume={(fr) => 0.5 * interpolate(fr, [0, 6, BOOK_TOTAL - 45, BOOK_TOTAL], [0, 1, 1, 0], clamp)} />}
      {sfx.map((s, i) => <Sequence key={i} from={Math.max(0, s.at)} durationInFrames={60} layout="none"><Audio src={staticFile(s.src)} volume={s.v} /></Sequence>)}
      {f < 0 && null}
    </AbsoluteFill>
  );
};

// ═════════════ The three books ═════════════
export const BOOKS: Record<string, Book> = {
  zuri: {
    id: 'zuri', photo: 'book/zuri-hook.jpg', name: 'Zuri Vale', tag: 'AI creator', price: '$9.99', url: 'appplanetusa.com/zuri', sub: '4 weeks · 20 min a day · no equipment',
    hook: words('No gym. No extremes. Just 20 minutes a day.', ['20', 'minutes', 'a', 'day.'], ['extremes.']),
    coverLine: words('My 4-week home plan, in one PDF.', ['4-week', 'home', 'plan,'], ['plan,']),
    pages: [
      { src: 'book/zuri-p3.png', line: words('Every workout is 20 minutes.', ['20', 'minutes.'], ['is']) },
      { src: 'book/zuri-p5.png', line: words('Simple workouts. No equipment.', ['No', 'equipment.'], ['workouts.']) },
      { src: 'book/zuri-p7.png', line: words('Every move, easier or harder.', ['easier', 'or', 'harder.'], ['move,']) },
      { src: 'book/zuri-p12.png', line: words('Easy food. No perfect diet.', ['No', 'perfect', 'diet.'], ['food.']) },
    ],
    note: 'Zuri is an AI-generated digital creator. General fitness information, not medical advice.',
    theme: { bg: '#0E0B0A', bg2: '#2A1610', accent: '#F0603E', text: '#F6EFE9', muted: '#B9A79C', ink: '#1A0B06' },
    music: 'audio/bgm-tech-house.mp3', startFrom: 454, beat: 14.63,
  },
  darius: {
    id: 'darius', photo: 'book/darius-photo.jpg', name: 'Darius Cole', tag: 'AI creator', price: '$6.66', url: 'appplanetusa.com/darius', sub: 'Pick one · Plan it · Track it',
    hook: words('Pick one AI side hustle. Give it 30 honest days.', ['30', 'honest', 'days.'], ['hustle.']),
    coverLine: words('My AI Side-Hustle Starter Workbook.', ['Starter', 'Workbook.'], ['Side-Hustle']),
    pages: [
      { src: 'book/darius-p4.png', line: words('Ten AI side hustles, tested honestly.', ['tested', 'honestly.'], ['hustles,']) },
      { src: 'book/darius-p6.png', line: words('A scorecard to pick yours.', ['pick', 'yours.'], ['scorecard']) },
      { src: 'book/darius-p8.png', line: words('Red flags to walk away from.', ['walk', 'away'], ['flags']) },
      { src: 'book/darius-p9.png', line: words('A 30-day launch plan.', ['30-day'], ['30-day']) },
    ],
    note: 'Darius is an AI-generated digital creator. No income promises; results vary. Not financial advice.',
    theme: { bg: '#0A1328', bg2: '#13254A', accent: '#E6B24C', text: '#F3F1EA', muted: '#A9B3C7', ink: '#0A1328' },
    music: 'audio/tonight-hiphop.mp3', startFrom: 11, beat: 17.145,
  },
  elena: {
    id: 'elena', photo: 'book/elena-photo.jpg', name: 'Elena Brooks', tag: 'AI creator', price: '$3.33', url: 'appplanetusa.com/elena', sub: '30 days · 10 minutes together',
    hook: words('One question. Ten minutes. Thirty days closer.', ['Thirty', 'days', 'closer.'], ['question.', 'minutes.']),
    coverLine: words('My 30-Day Couples Connection Workbook.', ['Couples', 'Connection'], ['30-Day']),
    pages: [
      { src: 'book/elena-p4.png', line: words('A question and a small habit, every day.', ['every', 'day.'], ['habit,']) },
      { src: 'book/elena-p8.png', line: words('12 dates that cost almost nothing.', ['almost', 'nothing.'], ['dates']) },
      { src: 'book/elena-p9.png', line: words('Simple tools for hard talks.', ['hard', 'talks.'], ['tools']) },
      { src: 'book/elena-p5.png', line: words('Talk, listen and play together.', ['play', 'together.'], ['listen']) },
    ],
    note: 'Elena is an AI-generated digital creator. Not therapy or counseling.',
    theme: { bg: '#170812', bg2: '#3A1530', accent: '#EC93BC', text: '#F8EEF3', muted: '#C3A7B6', ink: '#2A0B1E' },
    music: 'audio/house-vibez.mp3', startFrom: 3, beat: 14.754,
  },
};
