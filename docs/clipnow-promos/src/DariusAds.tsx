// Three 30 s ads for Darius's "AI Side-Hustle Starter Workbook" ($6.66). Every line on screen comes from the book.
// No income claims anywhere (the book's own rule). Disclaimer on screen in every body and on the end card.
//   DariusFlags  "Red flags"          — the book's walk-away list + green flags
//   DariusTen    "Tested honestly"    — the ten hustles, each with its honest catch
//   DariusPlan   "30-day plan"        — pick one, the four weeks, the closing line
import React from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import { EASE, mix, ramp, softShadow } from './Polish';
import { BOOKS, BOOK_TOTAL, Book, Exit, Hook, MONO, Outro, Press, Price, SANS, SERIF, Stage, W, clamp, words } from './BookAd';

const D = BOOKS.darius;
const T = D.theme;
const NOTE = 'No income promises. Results vary, and many side hustles earn little or nothing.';

const AdFrame: React.FC<{ b: Book; body: React.FC<{ d: number }> }> = ({ b, body: Body }) => {
  const bar = 4 * b.beat;
  const cut = (sec: number) => Math.round(Math.round((sec * 30) / bar) * bar);
  const C = [0, cut(4), cut(21), cut(25), BOOK_TOTAL];
  const sfx = [
    { at: 0, src: 'audio/whoosh.wav', v: 0.3 }, { at: C[1], src: 'audio/whoosh.wav', v: 0.45 },
    { at: C[2], src: 'audio/whoosh.wav', v: 0.45 }, { at: C[2] + 30, src: 'audio/impact.wav', v: 0.4 },
    { at: C[3] - 40, src: 'audio/riser.wav', v: 0.28 }, { at: C[3], src: 'audio/impact.wav', v: 0.5 }, { at: C[3] + 10, src: 'audio/sparkle.wav', v: 0.32 },
  ];
  return (
    <AbsoluteFill style={{ background: T.bg }}>
      <Sequence from={C[0]} durationInFrames={C[1] - C[0]}><Exit d={C[1] - C[0]}><Hook b={b} d={C[1] - C[0]} /></Exit></Sequence>
      <Sequence from={C[1]} durationInFrames={C[2] - C[1]}><Exit d={C[2] - C[1]}><Body d={C[2] - C[1]} /></Exit></Sequence>
      <Sequence from={C[2]} durationInFrames={C[3] - C[2]}><Exit d={C[3] - C[2]}><Price b={b} d={C[3] - C[2]} /></Exit></Sequence>
      <Sequence from={C[3]} durationInFrames={BOOK_TOTAL - C[3]}><Outro b={b} /></Sequence>
      <div style={{ position: 'absolute', left: 40, top: 205, padding: '8px 18px', borderRadius: 10, background: 'rgba(0,0,0,0.6)', border: '1px solid rgba(255,255,255,0.25)', fontFamily: MONO, fontWeight: 700, fontSize: 28, color: '#fff' }}>#ad · AI-generated creator</div>
      <Audio src={staticFile(b.music)} startFrom={b.startFrom} volume={(fr) => 0.5 * interpolate(fr, [0, 6, BOOK_TOTAL - 45, BOOK_TOTAL], [0, 1, 1, 0], clamp)} />
      {sfx.map((s, i) => <Sequence key={i} from={Math.max(0, s.at)} durationInFrames={60} layout="none"><Audio src={staticFile(s.src)} volume={s.v} /></Sequence>)}
    </AbsoluteFill>
  );
};
const Head: React.FC<{ eb: string; w: W[] }> = ({ eb, w }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: 'absolute', left: 70, right: 70, top: 290 }}>
      <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.22em', color: T.accent, textTransform: 'uppercase', opacity: ramp(f, 0, 8, EASE.out) }}>{eb}</div>
      <div style={{ marginTop: 16 }}><Press w={w} start={3} size={74} color={T.text} accent={T.accent} align="left" each={3} /></div>
    </div>
  );
};
const Note: React.FC = () => {
  const f = useCurrentFrame();
  return <div style={{ position: 'absolute', left: 70, right: 70, top: 1480, textAlign: 'center', fontFamily: SANS, fontSize: 30, color: T.muted, opacity: ramp(f, 8, 10, EASE.out) }}>{NOTE}</div>;
};

// ═══════ Ad 1 · Red flags (one per beat) → green flags ═══════
const RED = ['You have to pay to "join" before you can earn', '"Guaranteed income", "passive income in days"', 'The money comes from recruiting people', 'Pressure to decide today or use a credit card',
  'They ask for your bank login or ID up front', 'Crypto or "AI trading bots" promising big returns', '$1,000+ "AI business in a box" courses', 'Earnings screenshots you can\'t check'];
const GREEN = ['You can see exactly what you sell, and who pays you', 'Clear rules in writing, and you can leave any time', 'Startup cost you can afford to lose', 'Real, checkable reviews'];
const FlagsBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const each = Math.round(2 * D1.beat);
  const redEnd = 10 + RED.length * each;
  const g = f >= redEnd + 24;
  const lf = f - (redEnd + 24);
  return (
    <Stage b={D1} glowY={48}>
      {!g ? (<>
        <Head eb="Protect yourself" w={words('Red flags: walk away.', ['walk', 'away.'], ['flags:'])} />
        {RED.map((t, k) => {
          const at = 10 + k * each; if (f < at) return null;
          const r = ramp(f, at, 10, EASE.overshoot);
          return (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 540 + k * 112, display: 'flex', alignItems: 'center', gap: 22, opacity: Math.min(1, ramp(f, at, 5, EASE.out)), transform: `translateX(${(1 - r) * -50}px)` }}>
              <span style={{ width: 58, height: 58, borderRadius: 14, background: '#3A1416', color: '#FF6B6B', fontSize: 34, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>⚠</span>
              <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 36, color: T.text, lineHeight: 1.2 }}>{t}</span>
            </div>
          );
        })}
      </>) : (<>
        <Head eb="Green flags" w={words('What a real opportunity looks like.', ['real'], ['opportunity'])} />
        {GREEN.map((t, k) => {
          const at = 10 + k * 14; if (lf < at) return null;
          const r = ramp(lf, at, 12, EASE.overshoot);
          return (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 600 + k * 170, display: 'flex', alignItems: 'center', gap: 26, opacity: Math.min(1, ramp(lf, at, 6, EASE.out)), transform: `scale(${mix(0.9, 1, r)})`, transformOrigin: '0 50%' }}>
              <span style={{ width: 72, height: 72, borderRadius: 36, background: '#1E5C38', color: '#7CF0A8', fontSize: 40, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>✓</span>
              <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 42, color: T.text, lineHeight: 1.2 }}>{t}</span>
            </div>
          );
        })}
      </>)}
      <Note />
    </Stage>
  );
};

// ═══════ Ad 2 · Ten hustles, each with the honest catch (two lines per row) ═══════
const TEN: [string, string][] = [
  ['AI clipping', 'Crowded; many clips get few views at first'], ['AI video ads for local businesses', 'You have to find and sell to clients'],
  ['AI spokesperson content', "AI disclosure rules; never copy a real person's face"], ['AI chatbot setup', 'The client must check answers; ongoing upkeep'],
  ['AI-assisted writing', 'Clients pay for editing and judgment, not raw AI text'], ['AI-made digital products', 'Crowded marketplaces; quality and marketing matter'],
  ['AI headshots & product photos', "Needs the person's permission; must look accurate"], ['AI automations', 'You need to learn the tools first'],
  ['AI captions & voiceovers', 'A human must check accuracy'], ['AI websites for local businesses', 'Clients need ongoing support'],
];
const TenBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const per = Math.floor((d - 30) / 5);   // two hustles per page, five pages
  const page = Math.min(4, Math.floor(f / per));
  const lf = f - page * per;
  return (
    <Stage b={D2} glowY={45}>
      <Head eb="Tested honestly" w={words('Ten AI side hustles. Every one has a catch.', ['catch.'], ['hustles.'])} />
      <div style={{ position: 'absolute', right: 70, top: 300, fontFamily: MONO, fontSize: 30, color: T.muted }}>{`${String(page * 2 + 2).padStart(2, '0')} / 10`}</div>
      {[0, 1].map((j) => {
        const k = page * 2 + j; const [name, catchLine] = TEN[k];
        const at = j * 12; const r = spring({ frame: Math.max(0, lf - at), fps: 30, config: { damping: 15, stiffness: 120 } });
        const out = page < 4 ? ramp(lf, per - 8, 8, EASE.exit) : 0;
        return (
          <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 640 + j * 400, height: 360, borderRadius: 30, background: `linear-gradient(160deg, ${T.bg2}, #0D1A36)`, border: `1px solid ${T.accent}44`,
            padding: '44px 48px', boxSizing: 'border-box', boxShadow: softShadow(36, { color: '#000000', strength: 2.2 }),
            opacity: lf < at ? 0 : Math.min(1, r * 1.5) * (1 - out), transform: `translateY(${(1 - r) * 80 - out * 40}px)` }}>
            <div style={{ fontFamily: MONO, fontSize: 28, color: T.accent }}>{String(k + 1).padStart(2, '0')}</div>
            <div style={{ fontFamily: SERIF, fontSize: 62, lineHeight: 1.1, color: T.text, marginTop: 10 }}>{name}</div>
            <div style={{ position: 'absolute', left: 48, right: 48, bottom: 40, display: 'flex', gap: 16, alignItems: 'baseline' }}>
              <span style={{ fontFamily: MONO, fontSize: 24, letterSpacing: '0.14em', color: T.ink, background: T.accent, padding: '4px 12px', borderRadius: 8, flexShrink: 0 }}>THE CATCH</span>
              <span style={{ fontFamily: SANS, fontSize: 36, color: T.text, lineHeight: 1.25 }}>{catchLine}</span>
            </div>
          </div>
        );
      })}
      <Note />
    </Stage>
  );
};

// ═══════ Ad 3 · The 30-day plan: four week cards fill in, checks tick on the beat ═══════
const WEEKS: [string, string[]][] = [
  ['Learn the tool', ['Pick one main AI tool', 'Make 3 sample pieces', 'Write your one-sentence offer']],
  ['First reps', ['Do the work every scheduled block', 'Get your first customer or post out', 'Write down every hour and dollar']],
  ['Improve', ['Look at what worked', 'Ask for feedback', 'Change one thing, not five']],
  ['Decide', ['Add up hours, money in and out', 'Score it again', 'Keep going, change it, or switch']],
];
const PlanBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const per = Math.floor((d - 70) / 4);
  const endQ = 4 * per + 6;
  return (
    <Stage b={D3} glowY={45}>
      {f < endQ ? (<>
        <Head eb="Your 30-day launch plan" w={words('Pick one hustle. Not three.', ['Not', 'three.'], ['hustle.'])} />
        {WEEKS.map(([title, items], k) => {
          const at = k * per; if (f < at) return null;
          const lf = f - at; const r = spring({ frame: lf, fps: 30, config: { damping: 15, stiffness: 130 } });
          const active = f < at + per || k === 3;
          return (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 560 + k * 225, height: 205, borderRadius: 24, background: active ? T.bg2 : '#0C1730', border: `1px solid ${active ? T.accent : T.accent + '33'}`,
              padding: '24px 34px', boxSizing: 'border-box', transform: `translateX(${(1 - r) * 120}px)`, opacity: Math.min(1, r * 1.4) }}>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: 18 }}>
                <span style={{ fontFamily: MONO, fontSize: 26, color: T.accent, letterSpacing: '0.12em' }}>WEEK {k + 1}</span>
                <span style={{ fontFamily: SERIF, fontSize: 46, color: T.text }}>{title}</span>
              </div>
              <div style={{ marginTop: 10 }}>
                {items.map((t, j) => {
                  const on = lf > 14 + j * Math.round(D3.beat);
                  return (
                    <div key={j} style={{ display: 'flex', alignItems: 'center', gap: 14, fontFamily: SANS, fontSize: 28, color: on ? T.text : T.muted, lineHeight: 1.45 }}>
                      <span style={{ width: 26, height: 26, borderRadius: 6, border: `2px solid ${T.accent}`, background: on ? T.accent : 'transparent', color: T.ink, fontSize: 20, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{on ? '✓' : ''}</span>{t}
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </>) : (
        <AbsoluteFill style={{ justifyContent: 'center', padding: '0 80px' }}>
          <div style={{ marginTop: -60 }}>
            <Sequence from={endQ} layout="none"><Press w={words('AI does the heavy lifting. You still do the work.', ['still', 'do', 'the', 'work.'], ['lifting.'])} start={0} size={100} color={T.text} accent={T.accent} /></Sequence>
            <div style={{ textAlign: 'center', fontFamily: MONO, fontSize: 28, letterSpacing: '0.16em', color: T.muted, marginTop: 34 }}>— DARIUS</div>
          </div>
        </AbsoluteFill>
      )}
      <Note />
    </Stage>
  );
};

const D1: Book = { ...D, hook: words("If it sounds too good to be true, it's a sales pitch.", ['sales', 'pitch.'], ['good']), music: 'audio/tonight-hiphop.mp3', startFrom: 11, beat: 17.145 };
const D2: Book = { ...D, photo: 'book/darius-cover-photo.jpg', hook: words('Ten AI side hustles. Tested honestly. No income hype.', ['honestly.'], ['hustles.', 'honestly.']), music: 'audio/bgm-tech-house.mp3', startFrom: 454, beat: 14.63 };
const D3: Book = { ...D, hook: words('Pick one AI side hustle. Give it 30 honest days.', ['30', 'honest', 'days.'], ['hustle.']), music: 'audio/g-eazy-nba-type.mp3', startFrom: 451, beat: 20.884 };

export const DariusFlags: React.FC = () => <AdFrame b={D1} body={FlagsBody} />;
export const DariusTen: React.FC = () => <AdFrame b={D2} body={TenBody} />;
export const DariusPlan: React.FC = () => <AdFrame b={D3} body={PlanBody} />;
