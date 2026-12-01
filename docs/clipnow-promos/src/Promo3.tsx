// Promo 3 — "Clip once. Post all week." (time / scheduling angle). house-vibez, 122 BPM.
// Grammar: digit-roll counter open, side-angle footage card, row-embed week calendar, phone, list-reveal platforms, outro.
import React from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { EASE, mix, ramp, softShadow } from './Polish';
import { C, Chip, Eyebrow, Exit, Hero, MONO, Outro, PhoneShot, Press, SANS, SERIF, Stage, Studio, TitleCard, clamp, words } from './Kit';

export const B3 = (n: number) => Math.round(2.6 + 14.754 * n);
const BAR = (k: number) => (k === 0 ? 0 : B3(4 * k));
export const TOTAL3 = 1800;
const SH = {
  open: [BAR(0), BAR(2)], t1: [BAR(2), BAR(3)], studio: [BAR(3), BAR(9)], week: [BAR(9), BAR(13)], sched: [BAR(13), BAR(18)],
  plat: [BAR(18), BAR(21)], hero: [BAR(21), BAR(24)], t2: [BAR(24), BAR(25)], outro: [BAR(25), TOTAL3],
} as const;
type K = keyof typeof SH;
const D = (k: K) => SH[k][1] - SH[k][0];

// ── Open: the long video's length rolls up like an odometer ──
const DIG = '0123456789';
const Roll: React.FC<{ ch: string; delay: number; size: number }> = ({ ch, delay, size }) => {
  const f = useCurrentFrame();
  if (ch < '0' || ch > '9') return <span style={{ display: 'inline-block', lineHeight: 1, height: size, color: C.faint }}>{ch}</span>;
  const t = interpolate(f, [delay, delay + 26], [0, 1], { ...clamp, easing: (x) => EASE.out(x) });
  const off = (10 + DIG.indexOf(ch)) * t * size;
  return (
    <span style={{ display: 'inline-block', height: size, overflow: 'hidden' }}>
      <span style={{ display: 'block', transform: `translateY(${-off}px)` }}>
        {(DIG + DIG).split('').map((d, j) => <span key={j} style={{ display: 'block', height: size, lineHeight: `${size}px` }}>{d}</span>)}
      </span>
    </span>
  );
};
const Open3: React.FC = () => {
  const f = useCurrentFrame();
  const chip = ramp(f, B3(4), 12, EASE.overshoot);
  const SZ = 250;
  return (
    <Stage glowY={44}>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ textAlign: 'center', marginTop: -140 }}>
          <Press words={words('One long video.', ['long'])} start={2} size={92} />
          <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: SZ, color: C.green, letterSpacing: '-0.04em', display: 'flex', justifyContent: 'center', marginTop: 50, fontVariantNumeric: 'tabular-nums' }}>
            {'42:18'.split('').map((c, i) => <Roll key={i} ch={c} delay={8 + i * 4} size={SZ} />)}
          </div>
          <div style={{ display: 'flex', justifyContent: 'center', marginTop: 50, opacity: Math.min(1, ramp(f, B3(4), 6, EASE.out)), transform: `translateY(${(1 - chip) * 30}px)` }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 18, padding: '18px 28px', borderRadius: 18, background: C.card, border: `1px solid ${C.greenDim}`, boxShadow: softShadow(24, { color: '#000000', strength: 2 }) }}>
              <span style={{ width: 48, height: 48, borderRadius: 12, background: C.green, display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
                <svg width={22} height={22} viewBox="0 0 24 24"><path d="M8 5v14l11-7z" fill="#06140B" /></svg>
              </span>
              <span style={{ textAlign: 'left' }}>
                <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32, color: C.text }}>stream-highlights.mp4</div>
                <div style={{ fontFamily: MONO, fontSize: 22, color: C.muted, marginTop: 4 }}>42:18 · 1.8 GB</div>
              </span>
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </Stage>
  );
};

// ── Week calendar: one clip drops into each day per beat (row-embed: descend, rotateX flatten, bottom-edge flash) ──
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const HOOKS = ['Wait for it…', 'Nobody expected this', 'This changed everything', 'He really said that', 'Watch till the end', 'The comeback', 'Best reaction ever'];
const GRADS = [['#7B2FF7', '#C43BE0'], ['#F2662B', '#F5A53A'], ['#14A3B8', '#4FD6C4'], ['#EB5A2A', '#F59A3A'], ['#1FB57A', '#14A0AE'], ['#D9367A', '#F06A9A'], ['#3366F0', '#4FA3F7']];
const TIMES = ['12:00 PM', '3:00 PM', '12:00 PM', '7:00 PM', '12:00 PM', '10:00 AM', '6:00 PM'];
const Week: React.FC = () => {
  const f = useCurrentFrame();
  const RH = 136, TOP = 500;
  const at = (i: number) => B3(4 * 9 + 2 + i * 2) - SH.week[0];
  const done = DAYS.filter((_, i) => f >= at(i) + 8).length;
  return (
    <Stage glowY={40}>
      <div style={{ position: 'absolute', top: 200, left: 70, right: 70 }}>
        <Eyebrow text="Auto-spacing" start={1} />
        <Press words={words('Spaced out for you.', ['for', 'you.'], ['out'])} start={3} size={84} align="left" style={{ marginTop: 18 }} />
      </div>
      <div style={{ position: 'absolute', right: 70, top: 200, fontFamily: MONO, fontSize: 26, letterSpacing: '0.14em', color: C.muted }}>{`${done} / 7 SCHEDULED`}</div>
      {DAYS.map((d, i) => {
        const rowIn = ramp(f, 4 + i * 3, 12, EASE.out);
        const t = at(i);
        const drop = ramp(f, t, 9, EASE.snappy);
        const flash = interpolate(f, [t + 7, t + 9, t + 20], [0, 1, 0], clamp);
        const has = f >= t;
        return (
          <div key={i} style={{ position: 'absolute', left: 70, right: 70, top: TOP + i * RH, height: RH - 18, borderRadius: 20, background: C.card, border: `1px solid ${C.line}`, opacity: rowIn, transform: `translateX(${(1 - rowIn) * -40}px)`, display: 'flex', alignItems: 'center', padding: '0 26px', gap: 26, overflow: 'visible' }}>
            <div style={{ width: 92, fontFamily: MONO, fontWeight: 700, fontSize: 30, letterSpacing: '0.1em', color: has ? C.text : C.faint }}>{d.toUpperCase()}</div>
            <div style={{ width: 66, height: 100, borderRadius: 10, border: `2px dashed ${C.line}`, position: 'relative', perspective: 600 }}>
              {has && (
                <div style={{ position: 'absolute', inset: -2, borderRadius: 10, background: `linear-gradient(160deg, ${GRADS[i][0]}, ${GRADS[i][1]})`, transform: `translateY(${mix(-260, 0, drop)}px) rotateX(${mix(55, 0, drop)}deg) scale(${mix(1.25, 1, drop)})`, transformOrigin: '50% 100%',
                  boxShadow: softShadow(mix(40, 6, drop), { color: '#000000', strength: 2 }) }}>
                  <div style={{ position: 'absolute', left: 6, right: 6, top: 10, fontFamily: SANS, fontWeight: 800, fontSize: 10, lineHeight: 1.05, color: '#fff', textTransform: 'uppercase', textAlign: 'center' }}>{HOOKS[i]}</div>
                  <div style={{ position: 'absolute', left: '50%', top: 52, width: 26, height: 26, marginLeft: -13, borderRadius: '50%', background: 'rgba(255,255,255,0.3)' }} />
                </div>
              )}
            </div>
            <div style={{ flex: 1, opacity: has ? ramp(f, t + 6, 8, EASE.out) : 0 }}>
              <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 32, color: C.text, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{HOOKS[i]}</div>
              <div style={{ fontFamily: MONO, fontSize: 22, color: C.muted, marginTop: 6 }}>{`${TIMES[i]} · TikTok · YouTube · Instagram`}</div>
            </div>
            <div style={{ width: 44, height: 44, borderRadius: 22, background: has ? C.green : 'transparent', border: has ? 'none' : `2px solid ${C.line}`, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${has ? mix(0.5, 1, ramp(f, t + 8, 10, EASE.overshoot)) : 1})` }}>
              {has && <svg width={24} height={24} viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="#06140B" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" /></svg>}
            </div>
            <div style={{ position: 'absolute', left: 20, right: 20, bottom: -1, height: 3, borderRadius: 2, background: C.green, opacity: flash, boxShadow: `0 0 18px rgba(49,201,113,${flash})` }} />
          </div>
        );
      })}
    </Stage>
  );
};

// ── Platforms: list-reveal rows, then one tap flips every row to "posted" ──
const PL = ['TikTok', 'YouTube Shorts', 'Instagram Reels', 'Facebook Reels', 'X'];
const Plat: React.FC = () => {
  const f = useCurrentFrame();
  const TAP = B3(4 * 18 + 6) - SH.plat[0];
  const press = f >= TAP && f < TAP + 5;
  const ripple = ramp(f, TAP, 16, EASE.out);
  return (
    <Stage glowY={36}>
      <div style={{ position: 'absolute', top: 200, left: 70, right: 70 }}>
        <Eyebrow text="Post" start={1} />
        <Press words={words('Every platform. One tap.', ['One', 'tap.'], ['platform.'])} start={3} size={84} align="left" style={{ marginTop: 18 }} />
      </div>
      {PL.map((p, i) => {
        const t = ramp(f, 2 + i * 8, 14, EASE.overshoot);
        const posted = f >= TAP + 8 + i * 7;
        const pt = ramp(f, TAP + 8 + i * 7, 8, EASE.out);
        return (
          <div key={i} style={{ position: 'absolute', left: 70, right: 70, top: 520 + i * 150, height: 124, borderRadius: 22, background: C.card, border: `1px solid ${posted ? C.greenDim : C.line}`,
            display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 36px', opacity: Math.min(1, ramp(f, 2 + i * 8, 6, EASE.out)), transform: `scale(${mix(0.85, 1, t)})` }}>
            <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 44, color: C.text }}>{p}</span>
            <span style={{ fontFamily: MONO, fontSize: 28, color: posted ? C.green : C.faint, opacity: posted ? pt : 1 }}>{posted ? '✓ posted' : 'ready'}</span>
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1300, display: 'flex', justifyContent: 'center', opacity: ramp(f, 60, 10, EASE.out) }}>
        <div style={{ position: 'relative', padding: '26px 64px', borderRadius: 999, background: C.green, color: '#06140B', fontFamily: SANS, fontWeight: 800, fontSize: 50, transform: `scale(${press ? 0.94 : 1})` }}>
          Post 5 now
          {ripple > 0 && ripple < 1 && <div style={{ position: 'absolute', left: '50%', top: '50%', width: 300 * ripple, height: 300 * ripple, marginLeft: -150 * ripple, marginTop: -150 * ripple, borderRadius: '50%', border: `3px solid rgba(233,237,233,${1 - ripple})` }} />}
        </div>
      </div>
    </Stage>
  );
};

type S = { from: number; src: string; volume: number };
const TAPG = B3(4 * 18 + 6);
const SFX3: S[] = [
  { from: 2, src: 'audio/whoosh.wav', volume: 0.3 },
  ...Array.from({ length: 4 }, (_, i) => ({ from: 8 + [0, 4, 12, 16][i] + 26, src: 'audio/tick.wav', volume: 0.3 })),
  { from: B3(4), src: 'audio/impact.wav', volume: 0.45 },
  { from: SH.t1[0] + 2, src: 'audio/whoosh.wav', volume: 0.3 },
  { from: SH.studio[0], src: 'audio/whoosh.wav', volume: 0.5 },
  { from: SH.studio[0] + 118, src: 'audio/whoosh.wav', volume: 0.28 },
  { from: SH.studio[0] + 236, src: 'audio/whoosh.wav', volume: 0.28 },
  ...DAYS.map((_, i) => ({ from: B3(4 * 9 + 2 + i * 2) + 7, src: 'audio/tick.wav', volume: 0.4 })),
  { from: SH.sched[0], src: 'audio/whoosh.wav', volume: 0.55 },
  { from: SH.plat[0] + 2, src: 'audio/whoosh.wav', volume: 0.4 },
  { from: TAPG, src: 'audio/impact.wav', volume: 0.4 },
  ...PL.map((_, i) => ({ from: TAPG + 8 + i * 7, src: 'audio/tick.wav', volume: 0.3 })),
  { from: SH.hero[0] + 2, src: 'audio/whoosh.wav', volume: 0.45 },
  ...Array.from({ length: 13 }, (_, i) => ({ from: SH.hero[0] + 92 + i * 2, src: 'audio/tick.wav', volume: 0.2 })),
  { from: SH.t2[0] + 2, src: 'audio/whoosh.wav', volume: 0.3 },
  { from: SH.outro[0] - 48, src: 'audio/riser.wav', volume: 0.35 },
  { from: SH.outro[0], src: 'audio/impact.wav', volume: 0.6 },
  { from: SH.outro[0] + 58, src: 'audio/sparkle.wav', volume: 0.4 },
  { from: SH.outro[0] + 96, src: 'audio/tick.wav', volume: 0.4 },
];

const SEGS3 = [
  { src: 'vid/drop.mp4', from: 0, len: 110, eb: 'Drop it in', w: words('Drop it in. It stays on your device.', ['your', 'device.'], ['in.']) },
  { src: 'vid/moments.mp4', from: 110, len: 128, eb: 'Scoring', w: words('Every second, scored for energy.', ['energy.'], ['second,']) },
  { src: 'vid/clips.mp4', from: 238, len: 116, eb: 'Clips', w: words('The best parts, cut to 9:16.', ['9:16.'], ['parts,']) },
];

export const Promo3: React.FC<{ bgm?: boolean }> = ({ bgm = true }) => {
  const f = useCurrentFrame();
  const seq = (k: K, node: React.ReactNode, hard = false) => (
    <Sequence from={SH[k][0]} durationInFrames={D(k)}><Exit d={D(k)} hard={hard}>{node}</Exit></Sequence>
  );
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      {seq('open', <Open3 />)}
      {seq('t1', <TitleCard w={words('Turn it into a week of clips.', ['week', 'of', 'clips.'], ['into'])} sub="In your browser" />)}
      {seq('studio', <Studio segs={SEGS3} caption="Processed right in your browser" />)}
      {seq('week', <Week />)}
      {seq('sched', <PhoneShot whip src="vid/schedule.mp4" eb="Schedule" w={words('Pick a day. Pick a time. Done.', ['Done.'], ['day.', 'time.'])} extra={<Chip text="Up to 60 days ahead" at={100} y={1640} />} />)}
      {seq('plat', <Plat />)}
      {seq('hero', <Hero eb="Tomorrow's video" w={words("Find what's trending today.", ['trending', 'today.'], ["what's"])} />)}
      {seq('t2', <TitleCard w={words('Your phone can stay in your pocket.', ['pocket.'], ['stay'])} sub="ClipNow posts on time" />)}
      <Sequence from={SH.outro[0]} durationInFrames={D('outro')}><Outro tag={words('Clip once. Post all week.', ['all', 'week.'], ['once.'])} /></Sequence>
      <div style={{ position: 'absolute', left: 40, top: 120, padding: '8px 18px', borderRadius: 10, background: 'rgba(0,0,0,0.7)', border: `1px solid ${C.faint}`, fontFamily: MONO, fontWeight: 700, fontSize: 32, color: C.text }}>#ad</div>
      {bgm && <Audio src={staticFile('audio/house-vibez.mp3')} volume={(fr) => 0.5 * interpolate(fr, [0, 6, TOTAL3 - 50, TOTAL3], [0, 1, 1, 0], clamp)} />}
      {SFX3.map((s, i) => (
        <Sequence key={i} from={Math.max(0, s.from)} durationInFrames={60} layout="none"><Audio src={staticFile(s.src)} volume={s.volume} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
