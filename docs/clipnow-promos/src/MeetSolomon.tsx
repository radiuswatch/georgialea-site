// "Meet Solomon" promos (Joseph, 2026-12-02: "make promos with them [the forest photos] and post at 1 pm on the other creators'
// accounts"). 20 s each: two forest photos with a hook, his two books, outro with link in bio. Gold NEW RELEASE ribbon (books are new).
import React from 'react';
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import { Outro, Press, words, W, MONO, SANS, clamp } from './BookAd';
import { NEW_BOOKS } from './NewRelease';
import { EASE, mix, ramp, softShadow } from './Polish';

export const MEET_TOTAL = 600;
const B = { ...NEW_BOOKS.solomon1, url: 'appplanetusa.com/solomon/store' };

const Photo: React.FC<{ src: string; d: number; kicker: string; line: W[] }> = ({ src, d, kicker, line }) => {
  const f = useCurrentFrame(); const z = mix(1.1, 1.0, ramp(f, 0, d, EASE.smooth)); const o = 1 - ramp(f, d - 8, 8, EASE.exit);
  return (
    <AbsoluteFill style={{ background: B.theme.bg, opacity: o }}>
      <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})` }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${B.theme.bg}00 45%, ${B.theme.bg}EE 80%)` }} />
      <div style={{ position: 'absolute', left: 70, right: 70, top: 1330 }}>
        <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.2em', color: B.theme.accent, textTransform: 'uppercase', opacity: ramp(f, 2, 8, EASE.out) }}>{kicker}</div>
        <div style={{ marginTop: 18 }}><Press w={line} start={6} size={80} color={B.theme.text} accent={B.theme.accent} align="left" /></div>
      </div>
    </AbsoluteFill>
  );
};

const Books: React.FC = () => {
  const f = useCurrentFrame();
  const card = (src: string, i: number) => {
    const k = spring({ frame: f - 4 - i * 8, fps: 30, config: { damping: 14, stiffness: 110 } });
    return (<div style={{ width: 430, height: Math.round(430 * 11 / 8.5), borderRadius: 10, overflow: 'hidden', boxShadow: softShadow(50, { color: '#000000', strength: 2.4 }),
      transform: `translateY(${(1 - k) * 500}px) rotate(${(i ? 4 : -4) * k}deg)`, opacity: Math.min(1, k * 2) }}><Img src={staticFile(src)} style={{ width: '100%', height: '100%' }} /></div>);
  };
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${B.theme.bg2} 0%, ${B.theme.bg} 60%)` }}>
      <div style={{ position: 'absolute', left: 70, right: 70, top: 300 }}><Press w={words('Two new books. Out now.', ['Out', 'now.'], ['books.'])} start={0} size={84} color={B.theme.text} accent={B.theme.accent} /></div>
      <div style={{ position: 'absolute', top: 560, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 50 }}>{card('book/solomon1-p1.png', 0)}{card('book/solomon2-p1.png', 1)}</div>
      <div style={{ position: 'absolute', top: 1340, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 64, color: B.theme.accent, opacity: ramp(f, 24, 10, EASE.out) }}>$9.99 each · Instant PDF</div>
    </AbsoluteFill>
  );
};

const Ribbon: React.FC = () => (
  <div style={{ position: 'absolute', left: 330, top: 175, width: 1100, transform: 'rotate(40deg)', transformOrigin: '50% 50%' }}>
    <div style={{ textAlign: 'center', padding: '22px 0', background: 'linear-gradient(180deg,#FBE08A,#E2AE3A)', color: '#2A1B00', fontFamily: SANS, fontWeight: 900, fontSize: 50, letterSpacing: '0.16em', boxShadow: '0 12px 30px rgba(0,0,0,0.55)' }}>NEW RELEASE</div>
  </div>
);

export type Meet = { a: string; b: string; hookA: W[]; hookB: W[] };
export const MEETS: Record<string, Meet> = {
  v1: { a: 'book/sol-forest-1.jpg', b: 'book/sol-forest-2.jpg', hookA: words('Meet my friend Solomon Reed.', ['Solomon', 'Reed.'], ['friend']), hookB: words('He lives off grid and remembers the old ways.', ['old', 'ways.'], ['grid']) },
  v2: { a: 'book/sol-forest-2.jpg', b: 'book/sol-forest-3.jpg', hookA: words('Herbs, roots and long-forgotten remedies.', ['long-forgotten'], ['roots']), hookB: words('Gathered the old-fashioned way.', ['old-fashioned'], ['the']) },
  v3: { a: 'book/sol-forest-3.jpg', b: 'book/sol-forest-1.jpg', hookA: words('From the forest to the kitchen table.', ['kitchen', 'table.'], ['forest']), hookB: words('Plant wisdom, with safety first.', ['safety', 'first.'], ['wisdom,']) },
};

export const MeetSolomon: React.FC<{ m: Meet; bgm?: boolean }> = ({ m, bgm = true }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: B.theme.bg }}>
      <Sequence from={0} durationInFrames={150}><Photo src={m.a} d={150} kicker="Solomon Reed · AI creator" line={m.hookA} /></Sequence>
      <Sequence from={150} durationInFrames={150}><Photo src={m.b} d={150} kicker="Natural living · off grid" line={m.hookB} /></Sequence>
      <Sequence from={300} durationInFrames={130}><Books /></Sequence>
      <Sequence from={430} durationInFrames={170}><Outro b={B} /></Sequence>
      <Ribbon />
      <div style={{ position: 'absolute', left: 40, top: 205, padding: '8px 18px', borderRadius: 10, background: 'rgba(0,0,0,0.6)', border: '1px solid rgba(255,255,255,0.25)', fontFamily: MONO, fontWeight: 700, fontSize: 28, color: '#fff' }}>#ad · AI-generated creator</div>
      {bgm && <Audio src={staticFile('audio/house-vibez.mp3')} startFrom={3} volume={(fr) => 0.5 * interpolate(fr, [0, 6, MEET_TOTAL - 45, MEET_TOTAL], [0, 1, 1, 0], clamp)} />}
      {f < 0 && null}
    </AbsoluteFill>
  );
};
