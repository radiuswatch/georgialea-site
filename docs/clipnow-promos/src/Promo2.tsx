// Promo 2 — "Get paid to clip" (campaign angle). tonight-hiphop, 103 BPM.
// Grammar: crash-zoom-punch word hook, phone push, flat footage card, quad-split recap, paper title, outro.
import React from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { EASE, mix, ramp, softShadow } from './Polish';
import { C, Chip, Eyebrow, Exit, Hero, MONO, Outro, PhoneShot, Post, Press, SANS, SERIF, Stage, Studio, TitleCard, clamp, words } from './Kit';

export const B2 = (n: number) => Math.round(10.6 + 17.145 * n);
const BAR = (k: number) => (k === 0 ? 0 : B2(4 * k));
export const TOTAL2 = 1800;
const SH = {
  hook: [BAR(0), BAR(3)], camp: [BAR(3), BAR(7)], hero: [BAR(7), BAR(10)], t1: [BAR(10), BAR(11)], clip: [BAR(11), BAR(14)], post: [BAR(14), BAR(17)], quad: [BAR(17), BAR(20)], t2: [BAR(20), BAR(21)], outro: [BAR(21), TOTAL2],
} as const;
type K = keyof typeof SH;
const D = (k: K) => SH[k][1] - SH[k][0];

// ── Hook: one word per 2 beats, crash-zoom punch (6f push, overshoot settle), then the sentence assembles ──
const HOOK = [{ t: 'Creators' }, { t: 'pay' }, { t: 'clippers' }, { t: 'for views.', a: true }];
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const beat = (n: number) => B2(n) - SH.hook[0];
  const asm = beat(8);
  const flash = Math.max(0, ...HOOK.map((_, i) => 1 - ramp(f, beat(i * 2), 3, EASE.out))) * (f < asm ? 1 : 0);
  return (
    <Stage glowY={50}>
      {f < asm && HOOK.map((w, i) => {
        const s = beat(i * 2), e = beat(i * 2 + 2);
        if (f < s || f >= e) return null;
        const punch = ramp(f, s, 6, EASE.snappy);
        const settle = ramp(f, s + 6, 10, EASE.overshoot);
        const sc = mix(2.6, 1.04, punch) * mix(1, 1 / 1.04, settle);
        return (
          <AbsoluteFill key={i} style={{ justifyContent: 'center', alignItems: 'center' }}>
            <div style={{ fontFamily: w.a ? SERIF : SANS, fontStyle: w.a ? 'italic' : 'normal', fontWeight: w.a ? 400 : 800, fontSize: w.a ? 190 : 200, letterSpacing: '-0.04em',
              color: w.a ? C.green : C.text, transform: `scale(${sc.toFixed(4)})`, filter: `blur(${((1 - punch) * 10).toFixed(1)}px)`, whiteSpace: 'nowrap' }}>{w.t}</div>
          </AbsoluteFill>
        );
      })}
      {f >= asm && (
        <AbsoluteFill style={{ justifyContent: 'center', padding: '0 70px' }}>
          <div style={{ marginTop: -60 }}>
            <Eyebrow text="Paid clipping campaigns" start={asm + 2} />
            <Press words={words('Creators pay clippers for views.', ['for', 'views.'], ['pay', 'clippers'])} start={asm} size={140} align="left" style={{ marginTop: 24 }} />
            <div style={{ fontFamily: SANS, fontSize: 32, color: C.muted, marginTop: 40, opacity: ramp(f, asm + 14, 10, EASE.out) }}>Earnings depend on views and aren't guaranteed.</div>
          </div>
        </AbsoluteFill>
      )}
      {f < asm && <div style={{ position: 'absolute', left: 70, right: 70, top: 1380, textAlign: 'center', fontFamily: SANS, fontSize: 32, color: C.muted }}>Earnings depend on views and aren't guaranteed.</div>}
      <AbsoluteFill style={{ background: '#E9EDE9', opacity: flash * 0.05 }} />
    </Stage>
  );
};

// ── Quad-split recap: four live tiles cut in on consecutive beats ──
const TILES = [
  { src: 'tex/home.png', label: 'Find', pos: '50% 30%', img: true },
  { src: 'vid/clips.mp4', label: 'Clip', pos: '50% 62%' },
  { src: 'vid/post.mp4', label: 'Post', pos: '56% 50%' },
  { src: 'vid/schedule.mp4', label: 'Schedule', pos: '50% 0%' },
];
const Quad: React.FC = () => {
  const f = useCurrentFrame();
  const TW = 452, TH = 600, GAP = 36, LEFT = (1080 - TW * 2 - GAP) / 2, TOP = 470;
  return (
    <Stage glowY={40}>
      <div style={{ position: 'absolute', top: 200, left: 70, right: 70 }}>
        <Eyebrow text="All in one app" start={1} />
        <Press words={words('Find. Clip. Post. Schedule.', ['Schedule.'])} start={3} size={78} align="left" style={{ marginTop: 18 }} />
      </div>
      {TILES.map((t, i) => {
        const at = B2(4 * 17 + i * 2) - SH.quad[0];
        if (f < at) return null;
        const pop = ramp(f, at, 8, EASE.snappy);
        const x = LEFT + (i % 2) * (TW + GAP), y = TOP + Math.floor(i / 2) * (TH + GAP);
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y, width: TW, height: TH, borderRadius: 28, overflow: 'hidden', border: `1px solid ${C.line}`,
            boxShadow: `0 0 0 1px rgba(49,201,113,0.25), ${softShadow(30, { color: '#000000', strength: 2 })}`, transform: `scale(${mix(1.12, 1, pop)})`, opacity: Math.min(1, pop * 2), background: C.bg }}>
            <Sequence from={at} layout="none">
              {t.img ? <Img src={staticFile(t.src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: t.pos }} /> : <OffthreadVideo src={staticFile(t.src)} muted style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: t.pos }} />}
            </Sequence>
            <div style={{ position: 'absolute', right: 14, bottom: 14, padding: '6px 16px', borderRadius: 999, background: C.green, color: '#06140B', fontFamily: SANS, fontWeight: 800, fontSize: 28, boxShadow: '0 4px 14px rgba(0,0,0,0.5)' }}>
              <span style={{ fontFamily: MONO, fontSize: 22, marginRight: 8 }}>{i + 1}</span>{t.label}
            </div>
          </div>
        );
      })}
    </Stage>
  );
};

const CampExtra2: React.FC = () => {
  const f = useCurrentFrame();
  return (<>
    <div style={{ position: 'absolute', left: 70, right: 70, top: 500, fontFamily: SANS, fontSize: 30, color: C.muted, opacity: ramp(f, 14, 10, EASE.out) }}>Earnings depend on views and aren't guaranteed.</div>
    <Chip text="Clippers join, post and get paid for views" at={90} y={1660} />
  </>);
};

type S = { from: number; src: string; volume: number };
const SFX2: S[] = [
  ...HOOK.map((_, i) => ({ from: B2(i * 2), src: 'audio/impact.wav', volume: 0.5 })),
  { from: B2(8) - 2, src: 'audio/whoosh.wav', volume: 0.4 },
  { from: SH.camp[0], src: 'audio/whoosh.wav', volume: 0.5 },
  { from: SH.t1[0] + 2, src: 'audio/whoosh.wav', volume: 0.3 },
  { from: SH.clip[0], src: 'audio/whoosh.wav', volume: 0.45 },
  { from: SH.post[0], src: 'audio/whoosh.wav', volume: 0.4 },
  ...Array.from({ length: 5 }, (_, i) => ({ from: SH.post[0] + 10 + i * 29, src: 'audio/tick.wav', volume: 0.3 })),
  { from: SH.hero[0] + 2, src: 'audio/whoosh.wav', volume: 0.45 },
  ...Array.from({ length: 13 }, (_, i) => ({ from: SH.hero[0] + 92 + i * 2, src: 'audio/tick.wav', volume: 0.2 })),
  ...TILES.map((_, i) => ({ from: B2(4 * 17 + i * 2), src: 'audio/impact.wav', volume: 0.35 })),
  { from: SH.t2[0] + 2, src: 'audio/whoosh.wav', volume: 0.3 },
  { from: SH.outro[0] - 48, src: 'audio/riser.wav', volume: 0.35 },
  { from: SH.outro[0], src: 'audio/impact.wav', volume: 0.6 },
  { from: SH.outro[0] + 58, src: 'audio/sparkle.wav', volume: 0.4 },
  { from: SH.outro[0] + 96, src: 'audio/tick.wav', volume: 0.4 },
];

const SEGS2 = [
  { src: 'vid/moments.mp4', from: 0, len: 104, eb: 'Step 2 · Clip', w: words('AI finds the moments worth posting.', ['worth', 'posting.'], ['moments']) },
  { src: 'vid/clips.mp4', from: 104, len: 102, eb: 'Step 2 · Clip', w: words('Vertical clips, with AI hooks.', ['AI', 'hooks.'], ['clips,']) },
];

export const Promo2: React.FC<{ bgm?: boolean }> = ({ bgm = true }) => {
  const f = useCurrentFrame();
  const seq = (k: K, node: React.ReactNode, hard = false) => (
    <Sequence from={SH[k][0]} durationInFrames={D(k)}><Exit d={D(k)} hard={hard}>{node}</Exit></Sequence>
  );
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      {seq('hook', <Hook />)}
      {seq('camp', <PhoneShot whip src="vid/campaign.mp4" eb="Paid campaigns" top={600} w={words('Creators post paid campaigns.', ['paid', 'campaigns.'], ['post'])} extra={<CampExtra2 />} />)}
      {seq('t1', <TitleCard w={words('Then clip it. Fast.', ['Fast.'], ['it.'])} sub="Right in your browser" />)}
      {seq('clip', <Studio segs={SEGS2} flat caption="Streams · Podcasts · YouTube links" />)}
      {seq('post', <Post eb="Step 3 · Post" />, true)}
      {seq('hero', <Hero eb="Step 1 · Find" w={words("Type a name. See today's top videos.", ['top', 'videos.'], ['name.'])} />)}
      {seq('quad', <Quad />)}
      {seq('t2', <TitleCard w={words('Start with one video.', ['one', 'video.'], ['with'])} sub="Try it free" />)}
      <Sequence from={SH.outro[0]} durationInFrames={D('outro')}><Outro tag={words('Get paid to clip.', ['paid'])} note="Earnings depend on views and aren't guaranteed." /></Sequence>
      <div style={{ position: 'absolute', left: 40, top: 120, padding: '8px 18px', borderRadius: 10, background: 'rgba(0,0,0,0.7)', border: `1px solid ${C.faint}`, fontFamily: MONO, fontWeight: 700, fontSize: 32, color: C.text }}>#ad</div>
      {bgm && <Audio src={staticFile('audio/tonight-hiphop.mp3')} volume={(fr) => 0.5 * interpolate(fr, [0, 6, TOTAL2 - 50, TOTAL2], [0, 1, 1, 0], clamp)} />}
      {SFX2.map((s, i) => (
        <Sequence key={i} from={Math.max(0, s.from)} durationInFrames={60} layout="none"><Audio src={staticFile(s.src)} volume={s.volume} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
