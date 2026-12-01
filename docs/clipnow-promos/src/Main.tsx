// ClipNow promo — 1080×1920, 30fps, 60s. Motion grammar from video-shotcraft shot cards
// (brand-ink-open, paper-title-card, spotlight push on a real page, card-stack, pill-slot-cycle,
// shot-transitions whip-pan), re-skinned in ClipNow's own tokens (clipper/index.html :root).
// Deterministic: no Math.random / Date.
import React from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import { EASE, mix, ramp, softShadow } from './Polish';

// ── ClipNow design tokens ──
const C = {
  bg: '#0B0D0B', card: '#141714', card2: '#181C18', line: '#242923', green: '#31C971', greenDeep: '#0F3B23',
  greenDim: '#1E5C38', text: '#E9EDE9', muted: '#96A096', faint: '#6B756B', warn: '#E8B04A',
};
const SERIF = 'Georgia, "Liberation Serif", "Times New Roman", serif';
const SANS = 'Inter, "Liberation Sans", Arial, sans-serif';
const MONO = '"JetBrains Mono", "Liberation Mono", monospace';

// ── Beat grid (bgm-tech-house, 123 BPM; first beat 0.023 s) — every cut sits on a bar ──
export const B = (n: number) => Math.round(0.7 + 14.63 * n);
export const TOTAL = 1800;
export const SHOTS = {
  open: { from: 0, to: B(8) },
  hero: { from: B(8), to: B(20) },
  t1: { from: B(20), to: B(24) },
  studio: { from: B(24), to: B(48) },
  stack: { from: B(48), to: B(60) },
  post: { from: B(60), to: B(72) },
  sched: { from: B(72), to: B(88) },
  t2: { from: B(88), to: B(92) },
  camp: { from: B(92), to: B(104) },
  outro: { from: B(104), to: TOTAL },
};
const dur = (k: keyof typeof SHOTS) => SHOTS[k].to - SHOTS[k].from;

const clamp = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const sp = (f: number, start: number, damping = 14, stiffness = 120) =>
  f < start ? 0 : spring({ frame: f - start, fps: 30, config: { damping, stiffness, mass: 1 } });

// ── Shared stage: ClipNow near-black with a soft green key light from the top ──
const Stage: React.FC<{ children?: React.ReactNode; glowY?: number }> = ({ children, glowY = 28 }) => (
  <AbsoluteFill style={{ background: C.bg }}>
    <AbsoluteFill style={{ background: `radial-gradient(1100px 900px at 50% ${glowY}%, rgba(49,201,113,0.13), rgba(49,201,113,0) 70%)` }} />
    {children}
  </AbsoluteFill>
);

// Exit envelope for every shot: last 7 frames lift + fade (one "voice" for all hand-offs)
const Exit: React.FC<{ d: number; children: React.ReactNode; hard?: boolean }> = ({ d, children, hard }) => {
  const f = useCurrentFrame();
  const o = hard ? 0 : ramp(f, d - 7, 7, EASE.exit);
  return <AbsoluteFill style={{ opacity: 1 - o, transform: `translateY(${-o * 40}px) scale(${1 - o * 0.04})` }}>{children}</AbsoluteFill>;
};

// ── Letterpress words (paper-title-card grammar: 1.28→1, blur 7→0, 9f each, 4f stagger, one accent) ──
type W = { t: string; a?: boolean; br?: boolean };
const Press: React.FC<{ words: W[]; start?: number; size?: number; each?: number; align?: 'center' | 'left'; style?: React.CSSProperties }> = ({
  words, start = 0, size = 96, each = 4, align = 'center', style,
}) => {
  const f = useCurrentFrame();
  return (
    <div style={{ fontFamily: SERIF, fontSize: size, lineHeight: 1.12, color: C.text, letterSpacing: '-0.015em', display: 'flex', flexWrap: 'wrap', justifyContent: align === 'center' ? 'center' : 'flex-start', columnGap: '0.24em', ...style }}>
      {words.map((w, i) => {
        const t = interpolate(f, [start + i * each, start + i * each + 9], [0, 1], { ...clamp, easing: (x) => EASE.out(x) });
        return (
          <React.Fragment key={i}>
            <span style={{ display: 'inline-block', opacity: t, transform: `scale(${1.28 - 0.28 * t})`, filter: `blur(${(1 - t) * 7}px)`, fontStyle: w.a ? 'italic' : 'normal', color: w.a ? C.green : undefined }}>{w.t}</span>
            {w.br && <span style={{ flexBasis: '100%', height: 0 }} />}
          </React.Fragment>
        );
      })}
    </div>
  );
};
const words = (s: string, accent: string[] = [], br: string[] = []): W[] =>
  s.split(' ').map((t) => ({ t, a: accent.includes(t), br: br.includes(t) }));

const Eyebrow: React.FC<{ text: string; start?: number; style?: React.CSSProperties }> = ({ text, start = 0, style }) => {
  const f = useCurrentFrame();
  const n = Math.floor(Math.max(0, f - start) / 0.8);
  return <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.22em', color: C.green, textTransform: 'uppercase', height: 34, ...style }}>{text.slice(0, n)}</div>;
};

const Logo: React.FC<{ size: number }> = ({ size }) => (
  <div style={{ width: size, height: size, borderRadius: size * 0.24, background: C.green, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, fontWeight: 800, fontSize: size * 0.4, color: '#06140B', letterSpacing: '-0.04em' }}>CN</div>
);

// ── Phone frame (real product screens play inside) ──
const Phone: React.FC<{ w: number; h: number; children: React.ReactNode; style?: React.CSSProperties; glow?: number }> = ({ w, h, children, style, glow = 0 }) => (
  <div style={{ position: 'absolute', width: w + 28, height: h + 28, borderRadius: 64, background: '#050605', padding: 14, boxSizing: 'border-box',
    boxShadow: `0 0 0 2px ${C.line}, 0 0 0 ${(3 * glow).toFixed(2)}px rgba(49,201,113,${(0.9 * glow).toFixed(2)}), ${softShadow(48, { color: '#000000', strength: 2.2 })}`, ...style }}>
    <div style={{ width: w, height: h, borderRadius: 50, overflow: 'hidden', position: 'relative', background: C.bg }}>{children}</div>
  </div>
);

// ═════════════ 1 · Brand open (brand-ink-open) ═════════════
const KICK = 'Clip once · Post everywhere';
const Open: React.FC = () => {
  const f = useCurrentFrame();
  const v = interpolate(f, [0, 9], [100, 0], { ...clamp, easing: (x) => EASE.swift(x) });
  const h = interpolate(f, [8, 18], [100, 0], clamp);
  const cross = interpolate(f, [22, 32], [1, 0], clamp);
  const logoT = sp(f, 14, 12, 150);
  const kStart = 40; const kChars = Math.floor(Math.max(0, f - kStart) / 0.8);
  const kDone = kStart + KICK.length * 0.8;
  const cursor = f >= kStart && (f < kDone || (f < 104 && Math.floor((f - kDone) / 5) % 2 === 0));
  return (
    <Stage glowY={46}>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ textAlign: 'center', marginTop: -80 }}>
          <svg width={90} height={90} viewBox="0 0 64 64" style={{ display: 'block', margin: '0 auto -90px', opacity: cross }}>
            <line x1={32} y1={2} x2={32} y2={62} stroke={C.green} strokeWidth={4} strokeLinecap="round" pathLength={100} strokeDasharray={100} strokeDashoffset={v} />
            <line x1={2} y1={32} x2={62} y2={32} stroke={C.green} strokeWidth={4} strokeLinecap="round" pathLength={100} strokeDasharray={100} strokeDashoffset={h} />
          </svg>
          <div style={{ display: 'flex', justifyContent: 'center', opacity: Math.min(1, logoT * 1.5), transform: `scale(${mix(1.7, 1, logoT)})`, filter: `blur(${(1 - Math.min(1, logoT)) * 6}px)` }}>
            <Logo size={150} />
          </div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 150, color: C.text, letterSpacing: '-0.035em', marginTop: 40, display: 'inline-flex' }}>
            {'ClipNow'.split('').map((ch, i) => {
              const d = 20 + i * 3;
              const t = interpolate(f, [d, d + 12], [0, 1], { ...clamp, easing: (x) => EASE.out(x) });
              const g = interpolate(f, [d + 8, d + 12, d + 16], [0, 1, 0], clamp);
              return (
                <span key={i} style={{ position: 'relative', display: 'inline-block', opacity: t, transform: `scale(${1.6 - 0.6 * t})`, transformOrigin: 'center bottom', filter: `blur(${(1 - t) * 6}px)`, color: i >= 4 ? C.green : undefined }}>
                  {ch}
                  <span style={{ position: 'absolute', left: '50%', bottom: -4, transform: 'translateX(-50%)', width: `${g * 100}%`, height: 3, background: C.green, opacity: g, borderRadius: 2 }} />
                </span>
              );
            })}
          </div>
          <div style={{ fontFamily: MONO, fontSize: 30, letterSpacing: '0.2em', color: C.muted, textTransform: 'uppercase', marginTop: 34, height: 40, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
            <span style={{ whiteSpace: 'pre' }}>{KICK.slice(0, kChars)}</span>
            <span style={{ display: 'inline-block', width: 16, height: 30, marginLeft: 6, background: C.green, opacity: cursor ? 0.9 : 0 }} />
          </div>
        </div>
      </AbsoluteFill>
    </Stage>
  );
};

// ═════════════ 2 · Real home page in a phone, push into search (spotlight push + type) ═════════════
const PW = 620, PH = 1250, PS = PW / 430; // phone screen; page CSS px → screen px
const QUERY = 'fave streamer'; // generic, not a real handle
const Hero: React.FC = () => {
  const f = useCurrentFrame();
  const rise = sp(f, 4, 16, 90);
  const push = ramp(f, 58, 34, EASE.smooth) * (1 - ramp(f, 150, 22, EASE.smooth) * 0.55);
  const zoom = 1 + 0 * push; // no push: zooming cropped page text mid-word
  const typed = QUERY.slice(0, Math.max(0, Math.floor((f - 92) / 2)));
  const caretOn = f >= 88 && f < 135 && Math.floor(f / 8) % 2 === 0;
  const tap = ramp(f, 126, 14, EASE.out);
  const press = f >= 124 && f < 130;
  // search box (CSS px): input x23 y573 w290 h52; button x321 y573 w86 h52
  const ox = 215 * PS, oy = (599 - 104) * PS; // page shifted up 104 CSS px: affiliate banner cropped out
  return (
    <Stage>
      <div style={{ position: 'absolute', top: 190, left: 70, right: 70 }}>
        <Eyebrow text="Find" start={2} />
        <Press words={words("Type a name. See today's top videos.", ['top', 'videos.'], ['name.'])} start={6} size={84} align="left" style={{ marginTop: 18 }} />
      </div>
      <div style={{ position: 'absolute', left: (1080 - PW - 28) / 2, top: 500, width: PW + 28, height: PH + 28, transform: `translateY(${(1 - rise) * 900}px) perspective(1600px) rotateX(${(1 - rise) * 18}deg)`, transformOrigin: '50% 0%' }}>
        <Phone w={PW} h={PH}>
          <div style={{ position: 'absolute', inset: 0, transform: `scale(${zoom.toFixed(4)})`, transformOrigin: `${ox}px ${oy}px` }}>
            <div style={{ position: 'absolute', left: 0, top: 0, width: 430, height: 932, transform: `translateY(${-104 * PS}px) scale(${PS})`, transformOrigin: '0 0' }}>
              <Img src={staticFile('tex/home.png')} style={{ width: 430, height: 932, display: 'block' }} />
              {f >= 86 && (
                <div style={{ position: 'absolute', left: 26, top: 576, width: 284, height: 46, background: '#141714', display: 'flex', alignItems: 'center', paddingLeft: 10, fontFamily: SANS, fontSize: 17, color: C.text }}>
                  {typed}
                  <span style={{ width: 2, height: 20, background: C.green, marginLeft: 1, opacity: caretOn ? 1 : 0 }} />
                </div>
              )}
              <div style={{ position: 'absolute', left: 321, top: 573, width: 86, height: 52, borderRadius: 12, background: press ? 'rgba(0,0,0,0.18)' : 'transparent' }} />
              {tap > 0 && tap < 1 && (
                <div style={{ position: 'absolute', left: 364 - 40 * tap, top: 599 - 40 * tap, width: 80 * tap, height: 80 * tap, borderRadius: '50%', border: `2px solid rgba(233,237,233,${(1 - tap) * 0.9})` }} />
              )}
            </div>
          </div>
        </Phone>
      </div>
    </Stage>
  );
};

// ═════════════ Title card (paper-title-card on ClipNow dark) ═════════════
const TitleCard: React.FC<{ w: W[]; sub: string; note?: string }> = ({ w, sub, note }) => {
  const f = useCurrentFrame();
  const u = ramp(f, 16, 18, EASE.swift);
  return (
    <Stage glowY={45}>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', padding: '0 70px' }}>
        <div style={{ marginTop: -120, width: '100%' }}>
          <Press words={w} start={3} size={124} />
          <div style={{ height: 6, width: 220, margin: '44px auto 0', borderRadius: 3, background: C.green, transform: `scaleX(${u})` }} />
          <div style={{ fontFamily: MONO, fontSize: 28, letterSpacing: '0.18em', color: C.muted, textTransform: 'uppercase', textAlign: 'center', marginTop: 36, opacity: ramp(f, 12, 10, EASE.out) }}>{sub}</div>
          {note && <div style={{ fontFamily: SANS, fontSize: 32, color: C.muted, textAlign: 'center', marginTop: 40, opacity: ramp(f, 6, 8, EASE.out) }}>{note}</div>}
        </div>
      </AbsoluteFill>
    </Stage>
  );
};

// ═════════════ 4 · Studio: real explainer footage on a side-angle card ═════════════
const SEG = [
  { src: 'vid/drop.mp4', from: 0, len: 112, eb: 'Drop it in', w: words('One upload. Right in your browser.', ['browser.'], ['upload.']) },
  { src: 'vid/moments.mp4', from: 112, len: 122, eb: 'AI picks', w: words('ClipNow finds the best moments.', ['best', 'moments.'], ['finds']) },
  { src: 'vid/clips.mp4', from: 234, len: 118, eb: 'Clips', w: words('Vertical clips, titled by AI.', ['titled', 'by', 'AI.'], ['clips,']) },
];
const Studio: React.FC = () => {
  const f = useCurrentFrame();
  const enter = sp(f, 0, 18, 80);
  const rx = mix(26, 8, enter) - ramp(f, 30, 300, EASE.smooth) * 6;
  const ry = mix(-22, -8, enter) + ramp(f, 30, 300, EASE.smooth) * 8;
  const sc = mix(0.7, 1, enter) * mix(1, 1.06, ramp(f, 20, 330, EASE.smooth));
  const CW = 1040, CH = 520;
  return (
    <Stage glowY={40}>
      {SEG.map((s, i) => (
        <Sequence key={i} from={s.from} durationInFrames={s.len} layout="none">
          <div style={{ position: 'absolute', top: 200, left: 70, right: 70 }}>
            <Eyebrow text={s.eb} start={1} />
            <Press words={s.w} start={3} size={84} align="left" style={{ marginTop: 18 }} />
          </div>
        </Sequence>
      ))}
      <div style={{ position: 'absolute', left: (1080 - CW) / 2, top: 760, width: CW, height: CH, perspective: 1800 }}>
        <div style={{ position: 'absolute', inset: 0, transform: `rotateX(${rx}deg) rotateY(${ry}deg) scale(${sc})`, transformStyle: 'preserve-3d', borderRadius: 26, overflow: 'hidden',
          border: `1px solid ${C.line}`, boxShadow: `0 0 0 1px rgba(49,201,113,0.25), ${softShadow(56, { color: '#000000', strength: 2.4 })}`, background: C.bg }}>
          {SEG.map((s, i) => {
            const o = i === 0 ? 1 : ramp(f, s.from - 4, 8, EASE.smooth);
            return (
              <Sequence key={i} from={i === 0 ? 0 : s.from - 4} durationInFrames={s.len + 8} layout="none">
                <OffthreadVideo src={staticFile(s.src)} muted style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: o }} />
              </Sequence>
            );
          })}
        </div>
      </div>
      <div style={{ position: 'absolute', top: 1340, left: 0, right: 0, textAlign: 'center', fontFamily: MONO, fontSize: 26, letterSpacing: '0.12em', color: C.faint, textTransform: 'uppercase', opacity: ramp(f, 20, 12, EASE.out) }}>
        Streams · Podcasts · YouTube links
      </div>
    </Stage>
  );
};

// ═════════════ 5 · A week of clips (card-stack) ═════════════
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const HOOKS = ['Wait for it…', 'Nobody expected this', 'This changed everything', 'He really said that', 'Watch till the end', 'The comeback', 'Best reaction ever'];
const GRADS = [['#7B2FF7', '#C43BE0'], ['#F2662B', '#F5A53A'], ['#14A3B8', '#4FD6C4'], ['#EB5A2A', '#F59A3A'], ['#1FB57A', '#14A0AE'], ['#D9367A', '#F06A9A'], ['#3366F0', '#4FA3F7']];
const N = 7, CWD = 236, CHT = 420, CX = 540, CY = 1010, ROT = 6.5, TX = 84, FEAT = 3;
const rand = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const START = Array.from({ length: N }, (_, i) => 2 + Math.round(40 * EASE.out(i / (N - 1))));
const Stack: React.FC = () => {
  const f = useCurrentFrame();
  const inAt = (fr: number, i: number) => (fr < START[i] ? 0 : spring({ frame: fr - START[i], fps: 30, config: { damping: 13, stiffness: 150 } }));
  const dip = START.reduce((d, s) => d + Math.sin(Math.min(1, Math.max(0, (f - s - 6) / 9)) * Math.PI) * 5, 0);
  const squeeze = 1 - 0.02 * Math.sin(Math.min(1, Math.max(0, (f - 62) / 10)) * Math.PI);
  const fan = f < 68 ? 0 : spring({ frame: f - 68, fps: 30, config: { damping: 20, stiffness: 95 } });
  const cam = mix(mix(1, 1.06, ramp(f, 0, 64, EASE.smooth)), 0.9, ramp(f, 64, 42, EASE.smooth)) * mix(1, 1.017, ramp(f, 122, 50, EASE.smooth));
  const lift = ramp(f, 102, 18, EASE.overshoot);
  const ring = ramp(f, 104, 12, EASE.out);
  const sheen = ramp(f, 108, 22, EASE.smooth);
  const DROP = 1200;
  const landed = START.filter((s) => f >= s + 6).length;
  return (
    <Stage glowY={50}>
      <div style={{ position: 'absolute', top: 200, left: 70, right: 70 }}>
        <Eyebrow text="Stack them up" start={1} />
        <div style={{ marginTop: 18, minHeight: 200 }}>
          <Press words={words('One video. A week of clips.', ['week', 'of', 'clips.'], ['video.'])} start={6} size={84} align="left" />
        </div>
      </div>
      <div style={{ position: 'absolute', right: 70, top: 200, fontFamily: MONO, fontSize: 26, letterSpacing: '0.16em', color: C.muted }}>{`${String(landed).padStart(2, '0')} / 07`}</div>
      <AbsoluteFill style={{ transform: `scale(${cam.toFixed(4)})`, transformOrigin: `${CX}px ${CY + 120}px` }}>
        <div style={{ position: 'absolute', left: CX - mix(200, 820, fan) / 2, top: CY + CHT / 2 - 20 + dip, width: mix(200, 820, fan), height: 70, borderRadius: '50%', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0) 70%)' }} />
        <div style={{ position: 'absolute', inset: 0, perspective: '1800px' }}>
          {Array.from({ length: N }, (_, i) => {
            if (f < START[i]) return null;
            const p = inAt(f, i);
            const y = (1 - p) * DROP;
            const k = i - (N - 1) / 2;
            const rot = mix((rand(i * 3 + 1) - 0.5) * 6.4 + (i % 2 ? 1 : -1) * 9 * (y / DROP), k * ROT, fan);
            const tx = mix((rand(i * 5 + 2) - 0.5) * 22, k * TX, fan);
            const feat = i === FEAT;
            const ly = feat ? -80 * lift : 0;
            return (
              <div key={i} style={{ position: 'absolute', left: CX - CWD / 2, top: CY - CHT / 2, width: CWD, height: CHT, transformOrigin: '50% 130%', transform: `translate3d(${tx.toFixed(2)}px, ${(y + dip + ly).toFixed(2)}px, ${i * 2}px) rotate(${rot.toFixed(3)}deg) scale(${squeeze.toFixed(4)})`, zIndex: i }}>
                <div style={{ position: 'absolute', inset: 0, borderRadius: 22, overflow: 'hidden', background: `linear-gradient(160deg, ${GRADS[i][0]}, ${GRADS[i][1]})`,
                  boxShadow: `inset 0 1px 0 rgba(255,255,255,0.35), ${softShadow(10 + (y / DROP) * 50 + (feat ? 30 * lift : 0), { color: '#000000', strength: 2 })}` + (feat && ring > 0 ? `, 0 0 0 ${(4 * ring).toFixed(2)}px rgba(49,201,113,${(0.95 * ring).toFixed(2)})` : '') }}>
                  <div style={{ position: 'absolute', left: 14, top: 14, padding: '4px 10px', borderRadius: 8, background: 'rgba(0,0,0,0.35)', fontFamily: MONO, fontSize: 15, color: '#E9FFE9' }}>✦ AI title</div>
                  <div style={{ position: 'absolute', left: 16, right: 16, top: 62, fontFamily: SANS, fontWeight: 800, fontSize: 27, lineHeight: 1.08, color: '#fff', textTransform: 'uppercase', textAlign: 'center', textShadow: '0 2px 8px rgba(0,0,0,0.3)' }}>{HOOKS[i]}</div>
                  <div style={{ position: 'absolute', left: '50%', top: 250, width: 92, height: 92, marginLeft: -46, borderRadius: '50%', background: 'rgba(255,255,255,0.28)' }} />
                  <div style={{ position: 'absolute', left: 16, bottom: 16, fontFamily: MONO, fontWeight: 700, fontSize: 22, color: '#fff', letterSpacing: '0.1em' }}>{DAYS[i].toUpperCase()}</div>
                  <div style={{ position: 'absolute', right: 14, bottom: 16, padding: '3px 8px', borderRadius: 6, background: 'rgba(0,0,0,0.45)', fontFamily: MONO, fontSize: 16, color: '#fff' }}>{`0:${String(22 + ((i * 7) % 12)).padStart(2, '0')}`}</div>
                  {feat && sheen > 0 && sheen < 1 && (
                    <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(105deg, transparent ${mix(-30, 110, sheen) - 18}%, rgba(255,255,255,0.55) ${mix(-30, 110, sheen)}%, transparent ${mix(-30, 110, sheen) + 18}%)` }} />
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </Stage>
  );
};

// ═════════════ 6 · Post everywhere (pill-slot-cycle) + real "Post 5 now" footage ═════════════
const PLAT = ['TikTok', 'YouTube Shorts', 'Instagram Reels', 'Facebook Reels', 'X'];
const PBEAT = B(2) - B(0); // pill swaps every 2 beats
const PINTRO = 10, PSWAP = 8;
const PFIN = PINTRO + PLAT.length * PBEAT;
const Pill: React.FC<{ label: string; lift?: number }> = ({ label, lift = 0 }) => (
  <div style={{ display: 'inline-flex', alignItems: 'center', gap: 16, padding: '12px 30px 12px 14px', borderRadius: 999, background: `linear-gradient(180deg, ${C.card2}, ${C.card})`,
    border: `1px solid rgba(49,201,113,0.45)`, boxShadow: `inset 0 1px 0 rgba(255,255,255,0.06), ${softShadow(6 + lift * 30, { color: '#000000', strength: 2 })}`,
    fontFamily: SANS, fontWeight: 700, fontSize: 56, letterSpacing: '-0.025em', color: C.text, whiteSpace: 'nowrap' }}>
    <span style={{ width: 54, height: 54, borderRadius: 16, background: C.greenDeep, color: C.green, display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
      <svg width={28} height={28} viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" /></svg>
    </span>
    {label}
  </div>
);
const Post: React.FC = () => {
  const f = useCurrentFrame();
  const stemT = ramp(f, 0, PINTRO, EASE.out);
  const idx = Math.min(PLAT.length - 1, Math.max(0, Math.floor((f - PINTRO) / PBEAT)));
  const bf = f - PINTRO - idx * PBEAT;
  const fin = f >= PFIN;
  const finT = ramp(f, PFIN, 12, EASE.snappy);
  const card = sp(f, 18, 18, 90);
  return (
    <Stage glowY={34}>
      <div style={{ position: 'absolute', top: 200, left: 70, right: 70 }}>
        <Eyebrow text="Post" start={1} />
      </div>
      <div style={{ position: 'absolute', top: 290, left: 70, right: 40, height: 260 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 26, opacity: stemT, transform: `translateY(${(1 - stemT) * 20}px)` }}>
          <span style={{ fontFamily: SERIF, fontSize: 96, color: C.text, letterSpacing: '-0.015em', whiteSpace: 'nowrap' }}>Post</span>
          {!fin && <span style={{ fontFamily: SERIF, fontSize: 96, color: C.text }}>to</span>}
          {fin && <span style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 96, color: C.green, opacity: finT, transform: `translateY(${(1 - finT) * 50}px)`, display: 'inline-block' }}>everywhere.</span>}
        </div>
        <div style={{ position: 'relative', height: 110, marginTop: 18, perspective: 1400 }}>
          {!fin && f >= PINTRO && (() => {
            const inT = ramp(bf, 0, PSWAP, EASE.snappy);
            const outT = idx < PLAT.length - 1 ? 0 : 0;
            const nextOut = ramp(bf, PBEAT - PSWAP, PSWAP - 1, EASE.exit);
            const y = mix(110, 0, inT) + mix(0, -120, idx < PLAT.length - 1 ? nextOut : ramp(f, PFIN - PSWAP, PSWAP, EASE.exit)) + outT;
            const rx = mix(-38, 0, inT) + 34 * (idx < PLAT.length - 1 ? nextOut : ramp(f, PFIN - PSWAP, PSWAP, EASE.exit));
            const o = inT * (1 - (idx < PLAT.length - 1 ? nextOut : ramp(f, PFIN - PSWAP, PSWAP, EASE.exit)));
            return <div style={{ position: 'absolute', left: 0, top: 0, transform: `translateY(${y}px) rotateX(${rx}deg)`, opacity: o }}><Pill label={PLAT[idx]} lift={1 - inT} /></div>;
          })()}
          {fin && <div style={{ fontFamily: MONO, fontSize: 30, letterSpacing: '0.18em', color: C.muted, textTransform: 'uppercase', marginTop: 20, opacity: ramp(f, PFIN + 6, 10, EASE.out) }}>Select all · One tap</div>}
        </div>
      </div>
      <div style={{ position: 'absolute', left: 40, top: 760, width: 1000, height: 500, transform: `translateY(${(1 - card) * 900}px) perspective(1800px) rotateX(${mix(20, 6, card)}deg)`, transformOrigin: '50% 0%',
        borderRadius: 26, overflow: 'hidden', border: `1px solid ${C.line}`, boxShadow: `0 0 0 1px rgba(49,201,113,0.25), ${softShadow(56, { color: '#000000', strength: 2.4 })}` }}>
        <Sequence from={18} layout="none">
          <OffthreadVideo src={staticFile('vid/post.mp4')} muted style={{ width: '100%', height: '100%' }} />
        </Sequence>
      </div>
    </Stage>
  );
};

// ═════════════ Phone shots with real recordings (schedule / campaigns) ═════════════
const VW = 600, VH = Math.round(600 * 16 / 9);
const PhoneShot: React.FC<{ src: string; eb: string; w: W[]; top?: number; extra?: React.ReactNode; whip?: boolean }> = ({ src, eb, w, top = 560, extra, whip }) => {
  const f = useCurrentFrame();
  const t = whip ? ramp(f, 0, 14, EASE.snappy) : sp(f, 2, 16, 90);
  const x = whip ? mix(1100, 0, t) : 0;
  const y = whip ? 0 : (1 - t) * 900;
  const blur = whip ? Math.min(14, Math.abs(1100 * (ramp(f + 0.5, 0, 14, EASE.snappy) - ramp(f - 0.5, 0, 14, EASE.snappy))) * 0.12) : 0;
  return (
    <Stage>
      <div style={{ position: 'absolute', top: 200, left: 70, right: 70 }}>
        <Eyebrow text={eb} start={2} />
        <Press words={w} start={4} size={84} align="left" style={{ marginTop: 18 }} />
      </div>
      <div style={{ position: 'absolute', left: (1080 - VW - 28) / 2, top, transform: `translate(${x}px, ${y}px)`, filter: blur > 0.5 ? `blur(${blur.toFixed(1)}px)` : undefined }}>
        <Phone w={VW} h={VH}>
          <OffthreadVideo src={staticFile(src)} muted style={{ width: VW, height: VH }} />
        </Phone>
      </div>
      {extra}
    </Stage>
  );
};
const Chip: React.FC<{ text: string; at: number; y: number; tone?: 'green' | 'muted' }> = ({ text, at, y, tone = 'green' }) => {
  const f = useCurrentFrame();
  const t = ramp(f, at, 14, EASE.overshoot);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: Math.min(1, ramp(f, at, 8, EASE.out)), transform: `translateY(${(1 - t) * 30}px) scale(${mix(0.9, 1, t)})` }}>
      <div style={{ padding: '18px 30px', borderRadius: 999, background: tone === 'green' ? C.green : C.card2, color: tone === 'green' ? '#06140B' : C.muted, border: tone === 'green' ? 'none' : `1px solid ${C.line}`,
        fontFamily: SANS, fontWeight: tone === 'green' ? 700 : 500, fontSize: tone === 'green' ? 38 : 30, boxShadow: softShadow(24, { color: '#000000', strength: 2 }) }}>{text}</div>
    </div>
  );
};

const CampExtra: React.FC = () => {
  const f = useCurrentFrame();
  return (<>
    <div style={{ position: 'absolute', left: 70, right: 70, top: 500, fontFamily: SANS, fontSize: 30, color: C.muted, opacity: ramp(f, 14, 10, EASE.out) }}>Earnings depend on views and aren't guaranteed.</div>
    <Chip text="Top-paying campaigns, every day" at={70} y={1660} />
  </>);
};

// ═════════════ 10 · Outro ═════════════
const Outro: React.FC = () => {
  const f = useCurrentFrame();
  const logo = sp(f, 0, 12, 150);
  const btn = ramp(f, 58, 14, EASE.overshoot);
  const url = ramp(f, 70, 12, EASE.out);
  const bio = ramp(f, 96, 16, EASE.overshoot);
  const bob = Math.sin(((f - 96) / 30) * Math.PI * 2 * 1.1) * 8 * ramp(f, 112, 10, EASE.out);
  const glow = 0.5 + 0.5 * Math.sin((f / 30) * Math.PI * 1.2);
  return (
    <Stage glowY={40}>
      <AbsoluteFill style={{ alignItems: 'center' }}>
        <div style={{ marginTop: 420, display: 'flex', alignItems: 'center', gap: 34, opacity: Math.min(1, logo * 1.5), transform: `scale(${mix(1.5, 1, logo)})`, filter: `blur(${(1 - Math.min(1, logo)) * 6}px)` }}>
          <Logo size={130} />
          <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 130, letterSpacing: '-0.035em', color: C.text }}>Clip<span style={{ color: C.green }}>Now</span></span>
        </div>
        <div style={{ marginTop: 70, width: 960 }}>
          <Press words={words('One long video. A week of clips.', ['week', 'of', 'clips.'], ['video.'])} start={6} size={86} />
        </div>
        <div style={{ marginTop: 70, opacity: Math.min(1, ramp(f, 58, 8, EASE.out)), transform: `scale(${mix(0.8, 1, btn)})` }}>
          <div style={{ padding: '26px 60px', borderRadius: 999, background: C.green, color: '#06140B', fontFamily: SANS, fontWeight: 800, fontSize: 54, boxShadow: `0 0 ${30 + 30 * glow}px rgba(49,201,113,${0.25 + 0.2 * glow})` }}>Try it free</div>
        </div>
        <div style={{ marginTop: 36, fontFamily: MONO, fontSize: 40, letterSpacing: '0.06em', color: C.text, opacity: url, transform: `translateY(${(1 - url) * 16}px)` }}>clipnow.vip</div>
        <div style={{ marginTop: 70, opacity: Math.min(1, ramp(f, 96, 8, EASE.out)), transform: `translateY(${(1 - bio) * 40 + bob}px) scale(${mix(0.85, 1, bio)})`, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{ width: 0, height: 0, borderLeft: '26px solid transparent', borderRight: '26px solid transparent', borderBottom: `30px solid ${C.warn}` }} />
          <div style={{ padding: '22px 52px', borderRadius: 999, background: C.warn, color: '#0E1A0E', fontFamily: SANS, fontWeight: 800, fontSize: 52, letterSpacing: '-0.01em' }}>The link is in my bio</div>
        </div>
      </AbsoluteFill>
    </Stage>
  );
};

// ═════════════ Sound ═════════════
type S = { from: number; src: string; volume: number; len?: number };
export const SFX: S[] = [
  { from: SHOTS.open.from + 0, src: 'audio/whoosh.wav', volume: 0.35 }, // crosshair draws
  { from: SHOTS.open.from + 16, src: 'audio/impact.wav', volume: 0.55 }, // logo stamps
  { from: SHOTS.hero.from + 2, src: 'audio/whoosh.wav', volume: 0.5 }, // phone rises
  ...Array.from({ length: QUERY.length }, (_, i) => ({ from: SHOTS.hero.from + 92 + i * 2, src: 'audio/tick.wav', volume: 0.2 - i * 0.008 })), // typing
  { from: SHOTS.hero.from + 125, src: 'audio/tick.wav', volume: 0.45 }, // tap Search
  { from: SHOTS.t1.from + 2, src: 'audio/whoosh.wav', volume: 0.3 },
  { from: SHOTS.studio.from, src: 'audio/whoosh.wav', volume: 0.5 }, // card swings in
  { from: SHOTS.studio.from + 108, src: 'audio/whoosh.wav', volume: 0.28 },
  { from: SHOTS.studio.from + 230, src: 'audio/whoosh.wav', volume: 0.28 },
  ...START.map((s, i) => ({ from: SHOTS.stack.from + s + 6, src: 'audio/tick.wav', volume: 0.35 - i * 0.03 })), // cards land
  { from: SHOTS.stack.from + 66, src: 'audio/whoosh.wav', volume: 0.45 }, // fan open
  { from: SHOTS.stack.from + 104, src: 'audio/sparkle.wav', volume: 0.35 }, // featured card lifts
  ...PLAT.map((_, i) => ({ from: SHOTS.post.from + PINTRO + i * PBEAT, src: 'audio/tick.wav', volume: 0.32 })), // pill swaps
  { from: SHOTS.post.from + PFIN, src: 'audio/impact.wav', volume: 0.4 },
  { from: SHOTS.sched.from, src: 'audio/whoosh.wav', volume: 0.55 }, // whip-pan
  { from: SHOTS.t2.from + 2, src: 'audio/whoosh.wav', volume: 0.3 },
  { from: SHOTS.camp.from + 2, src: 'audio/whoosh.wav', volume: 0.45 },
  { from: SHOTS.outro.from - 48, src: 'audio/riser.wav', volume: 0.35 }, // build into the end card
  { from: SHOTS.outro.from, src: 'audio/impact.wav', volume: 0.65 },
  { from: SHOTS.outro.from + 58, src: 'audio/sparkle.wav', volume: 0.4 }, // Try it free
  { from: SHOTS.outro.from + 96, src: 'audio/tick.wav', volume: 0.4 },
];

// ═════════════ Timeline ═════════════
export const Promo: React.FC<{ bgm?: boolean }> = ({ bgm = true }) => {
  const f = useCurrentFrame();
  const adT = ramp(f, 4, 10, EASE.out);
  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <Sequence from={SHOTS.open.from} durationInFrames={dur('open')}><Exit d={dur('open')}><Open /></Exit></Sequence>
      <Sequence from={SHOTS.hero.from} durationInFrames={dur('hero')}><Exit d={dur('hero')}><Hero /></Exit></Sequence>
      <Sequence from={SHOTS.t1.from} durationInFrames={dur('t1')}><Exit d={dur('t1')}><TitleCard w={words('Drop in one long video.', ['one', 'long', 'video.'], ['in'])} sub="Stream · Podcast · YouTube link" /></Exit></Sequence>
      <Sequence from={SHOTS.studio.from} durationInFrames={dur('studio')}><Exit d={dur('studio')}><Studio /></Exit></Sequence>
      <Sequence from={SHOTS.stack.from} durationInFrames={dur('stack')}><Exit d={dur('stack')}><Stack /></Exit></Sequence>
      <Sequence from={SHOTS.post.from} durationInFrames={dur('post')}><Exit d={dur('post')} hard><Post /></Exit></Sequence>
      <Sequence from={SHOTS.sched.from} durationInFrames={dur('sched')}><Exit d={dur('sched')}>
        <PhoneShot whip src="vid/schedule.mp4" eb="Schedule" w={words('Schedule up to 60 days out.', ['60', 'days', 'out.'], ['to'])} extra={<Chip text="Posts on time, even with your phone off" at={118} y={1640} tone="muted" />} />
      </Exit></Sequence>
      <Sequence from={SHOTS.t2.from} durationInFrames={dur('t2')}><Exit d={dur('t2')}><TitleCard w={words('Get paid to clip.', ['paid'])} sub="Join paid clipping campaigns" note="Earnings depend on views and aren't guaranteed." /></Exit></Sequence>
      <Sequence from={SHOTS.camp.from} durationInFrames={dur('camp')}><Exit d={dur('camp')}>
        <PhoneShot src="vid/campaign.mp4" eb="Campaigns" top={600} w={words('Creators pay clippers for views.', ['for', 'views.'], ['clippers'])}
          extra={<CampExtra />} />
      </Exit></Sequence>
      <Sequence from={SHOTS.outro.from} durationInFrames={dur('outro')}><Outro /></Sequence>

      {/* #ad label, whole video */}
      <div style={{ position: 'absolute', left: 40, top: 120, padding: '8px 18px', borderRadius: 10, background: 'rgba(0,0,0,0.7)', border: `1px solid ${C.faint}`, fontFamily: MONO, fontWeight: 700, fontSize: 32, color: C.text }}>#ad</div>

      {bgm && <Audio src={staticFile('audio/bgm-tech-house.mp3')} volume={(fr) => 0.5 * interpolate(fr, [0, 8, TOTAL - 50, TOTAL], [0, 1, 1, 0], clamp)} />}
      {SFX.map((s, i) => (
        <Sequence key={i} from={Math.max(0, s.from)} durationInFrames={s.len ?? 60} layout="none"><Audio src={staticFile(s.src)} volume={s.volume} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
