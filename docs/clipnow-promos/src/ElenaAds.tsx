// Three 30 s ads for Elena's "30-Day Couples Connection Workbook" ($3.33). Every line on screen is taken from the book.
//   ElenaQ     "Try this tonight"      — three real daily questions + small habits (card flip)
//   ElenaDates "12 dates"              — the book's 12 near-free dates (list reveal) + its "attention" line
//   ElenaTalk  "When it gets tense"    — soft start-up rewrite, listen-to-understand steps, repair phrases
import React from 'react';
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import { EASE, mix, ramp, softShadow } from './Polish';
import { BOOKS, BOOK_TOTAL, Book, Exit, Hook, MONO, Outro, Press, Price, SANS, SERIF, Stage, W, clamp, words } from './BookAd';

const E = BOOKS.elena;
const T = E.theme;

// ── shared timeline: hook 4 s · body · price · outro, every cut on a bar ──
type Cfg = { b: Book; body: React.FC<{ d: number }>; hookSec?: number };
const AdFrame: React.FC<Cfg> = ({ b, body: Body }) => {
  const f = useCurrentFrame();
  const bar = 4 * b.beat;
  const cut = (sec: number) => Math.round(Math.round((sec * 30) / bar) * bar);
  const C = [0, cut(4), cut(21), cut(25), BOOK_TOTAL];
  const sfx: { at: number; src: string; v: number }[] = [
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
      {f < 0 && null}
    </AbsoluteFill>
  );
};

const Head: React.FC<{ eb: string; w: W[]; start?: number }> = ({ eb, w, start = 3 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: 'absolute', left: 70, right: 70, top: 290 }}>
      <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.22em', color: T.accent, textTransform: 'uppercase', opacity: ramp(f, 0, 8, EASE.out) }}>{eb}</div>
      <div style={{ marginTop: 16 }}><Press w={w} start={start} size={74} color={T.text} accent={T.accent} align="left" each={3} /></div>
    </div>
  );
};
const Note: React.FC<{ text: string; at?: number }> = ({ text, at = 10 }) => {
  const f = useCurrentFrame();
  return <div style={{ position: 'absolute', left: 70, right: 70, top: 1470, textAlign: 'center', fontFamily: SANS, fontSize: 30, color: T.muted, opacity: ramp(f, at, 10, EASE.out) }}>{text}</div>;
};

// ═══════ Ad 1 · "Try this tonight": three real days, each card flips in (card-flip-reveal) ═══════
const DAYS = [
  { day: 'Day 1', q: "What's one small thing I did recently that you liked?", h: 'Say "thank you" for one specific thing today.' },
  { day: 'Day 5', q: "What's your favorite memory of us from this year?", h: 'A 20-second hug when you see each other again.' },
  { day: 'Day 16', q: 'What song reminds you of us?', h: 'Make a shared playlist with 5 songs each.' },
];
const QBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const step = Math.floor((d - 10) / DAYS.length);
  const i = Math.min(DAYS.length - 1, Math.floor(f / step));
  const lf = f - i * step;
  const flip = spring({ frame: lf, fps: 30, config: { damping: 15, stiffness: 110 } });
  const out = i < DAYS.length - 1 ? ramp(lf, step - 10, 10, EASE.exit) : 0;
  const ry = mix(-90, 0, flip) + out * 90;
  const x = DAYS[i];
  const hab = ramp(lf, 34, 12, EASE.out);
  return (
    <Stage b={E} glowY={50}>
      <Head eb="Try this tonight" w={words('One question. Ten minutes. Phones down.', ['Phones', 'down.'], ['Ten'])} />
      <div style={{ position: 'absolute', left: 70, right: 70, top: 640, height: 760, perspective: 2000 }}>
        <div style={{ position: 'absolute', inset: 0, transform: `rotateY(${ry}deg)`, borderRadius: 34, background: `linear-gradient(165deg, ${T.bg2}, #24091C)`, border: `1px solid ${T.accent}55`,
          boxShadow: softShadow(50, { color: '#000000', strength: 2.4 }), padding: '60px 60px', boxSizing: 'border-box', opacity: Math.abs(ry) > 88 ? 0 : 1 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 30, letterSpacing: '0.16em', color: T.accent, textTransform: 'uppercase' }}>
            <span>{x.day}</span><span style={{ color: T.muted }}>Ask each other</span>
          </div>
          <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 74, lineHeight: 1.15, color: T.text, marginTop: 46 }}>“{x.q}”</div>
          <div style={{ position: 'absolute', left: 60, right: 60, bottom: 60, opacity: hab, transform: `translateY(${(1 - hab) * 20}px)` }}>
            <div style={{ height: 2, background: `${T.accent}55`, marginBottom: 30 }} />
            <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.16em', color: T.accent, textTransform: 'uppercase' }}>Small habit today</div>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 42, lineHeight: 1.25, color: T.text, marginTop: 14 }}>{x.h}</div>
          </div>
        </div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1430, display: 'flex', justifyContent: 'center', gap: 13 }}>
        {Array.from({ length: 30 }, (_, k) => {
          const today = [0, 4, 15][i];
          return <div key={k} style={{ width: 18, height: 18, borderRadius: 9, background: k <= today ? T.accent : `${T.text}22`, transform: k === today ? `scale(${1 + 0.6 * (1 - ramp(lf, 0, 14, EASE.out))})` : undefined }} />;
        })}
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1470, textAlign: 'center', fontFamily: MONO, fontSize: 26, letterSpacing: '0.14em', color: T.muted }}>30 DAYS · ONE QUESTION + ONE SMALL HABIT</div>
    </Stage>
  );
};

// ═══════ Ad 2 · "12 dates that cost almost nothing": rows drop in on the beat (list-reveal) ═══════
const DATES: [string, string][] = [
  ['Living-room picnic', 'Blanket on the floor, finger food, no TV.'], ['Cook-off', 'Same ingredients, two dishes, taste test.'],
  ['Memory lane', 'Old photos and the stories behind them.'], ['Board game night', 'Loser makes breakfast.'],
  ['Stargazing', 'Backyard, balcony or the car with the roof open.'], ['Dance in the kitchen', 'Your playlist from Day 16.'],
  ['Coffee-shop morning', 'Make fancy coffee at home and talk.'], ['Learn something', 'A free online class or video, together.'],
  ['Walk and talk', 'Same route, new questions.'], ['Movie remake', 'Re-watch the first movie you saw together.'],
  ['Letter night', 'Write each other a short letter, read them out loud.'], ['Plan a someday trip', 'Pick the place, the food, the first day.'],
];
const DatesBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const each = Math.round(2 * E2.beat);      // one row every two beats
  const listEnd = 14 + DATES.length * each;
  const quote = ramp(f, listEnd + 20, 14, EASE.out);
  const RH = 78, TOP = 520;
  return (
    <Stage b={E2} glowY={45}>
      <Head eb="At-home date night" w={words('12 dates that cost almost nothing.', ['almost', 'nothing.'], ['cost'])} />
      <div style={{ opacity: 1 - quote * 0.75, filter: `blur(${quote * 3}px)` }}>
        {DATES.map(([t, s], k) => {
          const at = 14 + k * each;
          const r = ramp(f, at, 12, EASE.overshoot);
          if (f < at) return null;
          return (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: TOP + k * RH, height: RH - 10, display: 'flex', alignItems: 'center', gap: 22, borderBottom: `1px solid ${T.text}1A`,
              opacity: Math.min(1, ramp(f, at, 6, EASE.out)), transform: `translateX(${(1 - r) * 60}px)` }}>
              <span style={{ width: 52, fontFamily: MONO, fontWeight: 700, fontSize: 28, color: T.accent }}>{String(k + 1).padStart(2, '0')}</span>
              <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 36, color: T.text, whiteSpace: 'nowrap' }}>{t}</span>
              <span style={{ flex: 1, fontFamily: SANS, fontSize: 27, color: T.muted, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', textAlign: 'right' }}>{s}</span>
            </div>
          );
        })}
      </div>
      {quote > 0 && (
        <AbsoluteFill style={{ justifyContent: 'center', padding: '0 80px', opacity: quote }}>
          <div style={{ marginTop: 280 }}>
            <Sequence from={listEnd + 20} layout="none"><Press w={words("Connection isn't about money. It's about attention.", ['attention.'], ['money.'])} start={0} size={96} color={T.text} accent={T.accent} /></Sequence>
            <div style={{ textAlign: 'center', fontFamily: MONO, fontSize: 26, letterSpacing: '0.16em', color: T.muted, marginTop: 30 }}>FROM THE WORKBOOK</div>
          </div>
        </AbsoluteFill>
      )}
    </Stage>
  );
};

// ═══════ Ad 3 · "When it gets tense": strike the blame line, write the soft one; listen; repair ═══════
const STEPS = [['Let them finish', 'No interrupting, no planning your reply.'], ['Say back what you heard', '"So you felt… because…"'], ['Ask', '"Did I get that right?"']];
const REPAIR = ['"I\'m sorry, I said that wrong. Let me try again."', '"I see your point."', '"Can we start over?"', '"I\'m on your side."'];
const TalkBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const P1 = Math.round(d * 0.38), P2 = Math.round(d * 0.68);
  const strike = ramp(f, 34, 14, EASE.swift);
  const soft = ramp(f, 54, 14, EASE.out);
  const seg = f < P1 ? 0 : f < P2 ? 1 : 2;
  const lf = seg === 0 ? f : seg === 1 ? f - P1 : f - P2;
  return (
    <Stage b={E3} glowY={48}>
      {seg === 0 && (<>
        <Head eb="Tools for hard talks" w={words('Start softly.', ['softly.'])} />
        <div style={{ position: 'absolute', left: 70, right: 70, top: 560 }}>
          <div style={{ fontFamily: MONO, fontSize: 28, letterSpacing: '0.16em', color: T.muted }}>INSTEAD OF</div>
          <div style={{ position: 'relative', display: 'inline-block', marginTop: 14, fontFamily: SERIF, fontSize: 84, color: T.text, opacity: mix(1, 0.45, strike) }}>
            “You never help.”
            <div style={{ position: 'absolute', left: -6, top: '52%', height: 8, borderRadius: 4, background: '#E5484D', width: `${strike * 104}%` }} />
          </div>
          <div style={{ fontFamily: MONO, fontSize: 28, letterSpacing: '0.16em', color: T.accent, marginTop: 70, opacity: soft }}>TRY</div>
          <div style={{ marginTop: 14, padding: '36px 40px', borderRadius: 28, background: `${T.bg2}`, border: `1px solid ${T.accent}66`, opacity: soft, transform: `translateY(${(1 - soft) * 40}px)`, boxShadow: softShadow(30, { color: '#000000', strength: 2 }) }}>
            <Sequence from={54} layout="none"><Press w={words('"I feel overwhelmed about the dishes, and I need us to split them."', ['overwhelmed', 'need'])} start={0} size={60} color={T.text} accent={T.accent} align="left" each={2} /></Sequence>
          </div>
          <div style={{ marginTop: 34, fontFamily: SANS, fontWeight: 600, fontSize: 34, color: T.muted, opacity: ramp(f, 110, 12, EASE.out) }}>Feeling + the situation + what you need.</div>
        </div>
      </>)}
      {seg === 1 && (<>
        <Head eb="Listen to understand" w={words('Three steps. No fixing.', ['No', 'fixing.'], ['steps.'])} />
        {STEPS.map(([a, b], k) => {
          const at = 14 + k * 26; const r = ramp(lf, at, 14, EASE.overshoot);
          return lf < at ? null : (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 620 + k * 230, display: 'flex', gap: 34, alignItems: 'flex-start', opacity: Math.min(1, ramp(lf, at, 8, EASE.out)), transform: `scale(${mix(0.9, 1, r)})`, transformOrigin: '0 50%' }}>
              <div style={{ width: 96, height: 96, borderRadius: 48, background: T.accent, color: T.ink, fontFamily: SANS, fontWeight: 800, fontSize: 50, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>{k + 1}</div>
              <div><div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 52, color: T.text }}>{a}</div><div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 40, color: T.muted, marginTop: 8 }}>{b}</div></div>
            </div>
          );
        })}
      </>)}
      {seg === 2 && (<>
        <Head eb="Repair" w={words('Words that bring you back.', ['back.'], ['that'])} />
        {REPAIR.map((t, k) => {
          const at = 12 + k * 18; const r = ramp(lf, at, 12, EASE.overshoot);
          return lf < at ? null : (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 600 + k * 190, opacity: Math.min(1, ramp(lf, at, 6, EASE.out)), transform: `translateY(${(1 - r) * 40}px)` }}>
              <div style={{ display: 'inline-block', padding: '28px 40px', borderRadius: 999, background: k % 2 ? `${T.accent}` : T.bg2, color: k % 2 ? T.ink : T.text, border: `1px solid ${T.accent}66`,
                fontFamily: SANS, fontWeight: 700, fontSize: 42, boxShadow: softShadow(20, { color: '#000000', strength: 2 }), maxWidth: 900 }}>{t}</div>
            </div>
          );
        })}
      </>)}
      <Note text="Everyday connection for couples who feel safe together. Not therapy or counseling." at={8} />
    </Stage>
  );
};

// ═══════ the three books' variants (same book, different music/hook) ═══════
const E1: Book = { ...E, hook: words('Try one question tonight. It takes ten minutes.', ['ten', 'minutes.'], ['tonight.']), music: 'audio/g-eazy-nba-type.mp3', startFrom: 451, beat: 20.884 };
const E2: Book = { ...E, photo: 'book/elena-cover-photo.jpg', hook: words('Date night does not have to cost a thing.', ['cost', 'a', 'thing.'], ['have']), music: 'audio/cat-walk.mp3', startFrom: 451, beat: 13.847 };
const E3: Book = { ...E, hook: words('Most fights are about not feeling heard.', ['not', 'feeling', 'heard.'], ['about']), music: 'audio/house-vibez.mp3', startFrom: 3, beat: 14.754 };

export const ElenaQ: React.FC = () => <AdFrame b={E1} body={QBody} />;
export const ElenaDates: React.FC = () => <AdFrame b={E2} body={DatesBody} />;
export const ElenaTalk: React.FC = () => <AdFrame b={E3} body={TalkBody} />;

// ═══════ Set 2 (Dec 2): three more angles from the book ═══════
// Ad 4 · Week 1 "Notice each other": the seven real questions, one per beat, then the week's line
const WEEK1: [string, string][] = [
  ['Day 1', "What's one small thing I did recently that you liked?"], ['Day 2', 'When did you first know you liked me?'],
  ['Day 3', 'What are you proud of yourself for this month?'], ['Day 4', "What's a little thing that makes you feel cared for?"],
  ['Day 5', "What's your favorite memory of us from this year?"], ['Day 6', "What's one of my habits you secretly like?"], ['Day 7', 'What made you smile this week?'],
];
const NoticeBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const each = Math.round(3 * E4.beat);
  const listEnd = 12 + WEEK1.length * each;
  const q = ramp(f, listEnd + 10, 14, EASE.out);
  return (
    <Stage b={E4} glowY={45}>
      <Head eb="Week 1" w={words('Notice each other.', ['each', 'other.'], [])} />
      <div style={{ opacity: 1 - q * 0.8, filter: `blur(${q * 3}px)` }}>
        {WEEK1.map(([day, t], k) => {
          const at = 12 + k * each; if (f < at) return null;
          const r = ramp(f, at, 12, EASE.overshoot);
          return (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 520 + k * 128, display: 'flex', gap: 24, alignItems: 'baseline', opacity: Math.min(1, ramp(f, at, 6, EASE.out)), transform: `translateX(${(1 - r) * 60}px)` }}>
              <span style={{ width: 110, flexShrink: 0, fontFamily: MONO, fontWeight: 700, fontSize: 28, color: T.accent }}>{day.toUpperCase()}</span>
              <span style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 44, lineHeight: 1.15, color: T.text }}>{t}</span>
            </div>
          );
        })}
      </div>
      {q > 0 && (
        <AbsoluteFill style={{ justifyContent: 'center', padding: '0 80px', opacity: q }}>
          <div style={{ marginTop: 260 }}>
            <Sequence from={listEnd + 10} layout="none"><Press w={words('Small, specific appreciation is the fastest way to feel close again.', ['feel', 'close', 'again.'], ['appreciation'])} start={0} size={86} color={T.text} accent={T.accent} /></Sequence>
            <div style={{ textAlign: 'center', fontFamily: MONO, fontSize: 26, letterSpacing: '0.16em', color: T.muted, marginTop: 30 }}>FROM THE WORKBOOK</div>
          </div>
        </AbsoluteFill>
      )}
    </Stage>
  );
};

// Ad 5 · Week 4 "Build your future": question + habit cards (same card-flip grammar as Ad 1)
const WEEK4 = [
  { day: 'Day 22', q: 'Where do you see us one year from now?', h: 'Write three shared goals.' },
  { day: 'Day 23', q: 'What does "being a team" mean to you?', h: 'Tackle one small task together, start to finish.' },
  { day: 'Day 27', q: "What's a hard time we got through together?", h: 'Thank them for how they showed up.' },
  { day: 'Day 28', q: 'What do you want our home to feel like?', h: 'Change one small thing at home together.' },
];
const FutureBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const step = Math.floor((d - 10) / WEEK4.length);
  const i = Math.min(WEEK4.length - 1, Math.floor(f / step));
  const lf = f - i * step;
  const flip = spring({ frame: lf, fps: 30, config: { damping: 15, stiffness: 110 } });
  const out = i < WEEK4.length - 1 ? ramp(lf, step - 10, 10, EASE.exit) : 0;
  const ry = mix(-90, 0, flip) + out * 90;
  const x = WEEK4[i];
  const hab = ramp(lf, 30, 12, EASE.out);
  return (
    <Stage b={E5} glowY={50}>
      <Head eb="Week 4 · Build your future" w={words("You're a team. Plan like one.", ['Plan', 'like', 'one.'], ['team.'])} />
      <div style={{ position: 'absolute', left: 70, right: 70, top: 640, height: 760, perspective: 2000 }}>
        <div style={{ position: 'absolute', inset: 0, transform: `rotateY(${ry}deg)`, borderRadius: 34, background: `linear-gradient(165deg, ${T.bg2}, #24091C)`, border: `1px solid ${T.accent}55`,
          boxShadow: softShadow(50, { color: '#000000', strength: 2.4 }), padding: '60px', boxSizing: 'border-box', opacity: Math.abs(ry) > 88 ? 0 : 1 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 30, letterSpacing: '0.16em', color: T.accent, textTransform: 'uppercase' }}>
            <span>{x.day}</span><span style={{ color: T.muted }}>Ask each other</span>
          </div>
          <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 74, lineHeight: 1.15, color: T.text, marginTop: 46 }}>“{x.q}”</div>
          <div style={{ position: 'absolute', left: 60, right: 60, bottom: 60, opacity: hab, transform: `translateY(${(1 - hab) * 20}px)` }}>
            <div style={{ height: 2, background: `${T.accent}55`, marginBottom: 30 }} />
            <div style={{ fontFamily: MONO, fontSize: 26, letterSpacing: '0.16em', color: T.accent, textTransform: 'uppercase' }}>Small habit today</div>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 42, lineHeight: 1.25, color: T.text, marginTop: 14 }}>{x.h}</div>
          </div>
        </div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1470, textAlign: 'center', fontFamily: MONO, fontSize: 26, letterSpacing: '0.14em', color: T.muted }}>4 WEEKS · NOTICE · TALK · PLAY · BUILD</div>
    </Stage>
  );
};

// Ad 6 · "Take a pause": the pause-word steps, then "Not today"
const PAUSE = [['Use your pause word', 'Agree on one word together (Day 14).'], ['Take 20 minutes apart', 'Do something calming.'], ['Come back and finish', 'The talk, not the fight.']];
const PauseBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const P1 = Math.round(d * 0.55);
  const lf = f - P1;
  return (
    <Stage b={E6} glowY={48}>
      {f < P1 ? (<>
        <Head eb="Tools for hard talks" w={words('If voices rise, take a pause.', ['take', 'a', 'pause.'], ['rise,'])} />
        {PAUSE.map(([a, b], k) => {
          const at = 14 + k * Math.round(2 * E6.beat); const r = ramp(f, at, 14, EASE.overshoot);
          return f < at ? null : (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 620 + k * 240, display: 'flex', gap: 34, alignItems: 'flex-start', opacity: Math.min(1, ramp(f, at, 8, EASE.out)), transform: `scale(${mix(0.9, 1, r)})`, transformOrigin: '0 50%' }}>
              <div style={{ width: 96, height: 96, borderRadius: 48, background: T.accent, color: T.ink, fontFamily: SANS, fontWeight: 800, fontSize: 50, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>{k + 1}</div>
              <div><div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 54, color: T.text }}>{a}</div><div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 40, color: T.muted, marginTop: 8 }}>{b}</div></div>
            </div>
          );
        })}
      </>) : (<>
        <Head eb="Not today" w={words('Big topics go better when you are both rested and fed.', ['rested', 'and', 'fed.'], ['better'])} />
        <div style={{ position: 'absolute', left: 70, right: 70, top: 760, padding: '40px 46px', borderRadius: 30, background: T.bg2, border: `1px solid ${T.accent}66`,
          opacity: ramp(lf, 30, 12, EASE.out), transform: `translateY(${(1 - ramp(lf, 30, 14, EASE.overshoot)) * 40}px)`, boxShadow: softShadow(30, { color: '#000000', strength: 2 }) }}>
          <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 64, lineHeight: 1.2, color: T.text }}>“Can we talk about this tonight at 8?”</div>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 38, color: T.accent, marginTop: 24 }}>is a good answer.</div>
        </div>
      </>)}
      <Note text="Everyday connection for couples who feel safe together. Not therapy or counseling." at={8} />
    </Stage>
  );
};

const E4: Book = { ...E, hook: words('When did you last notice the little things?', ['little', 'things?'], ['notice']), music: 'audio/bgm-tech-house.mp3', startFrom: 454, beat: 14.63 };
const E5: Book = { ...E, photo: 'book/elena-cover-photo.jpg', hook: words("You're a team. This week, plan like one.", ['plan', 'like', 'one.'], ['team.']), music: 'audio/tonight-hiphop.mp3', startFrom: 11, beat: 17.145 };
const E6: Book = { ...E, hook: words('When voices rise, try a pause word.', ['pause', 'word.'], ['rise,']), music: 'audio/cat-walk.mp3', startFrom: 451, beat: 13.847 };

export const ElenaNotice: React.FC = () => <AdFrame b={E4} body={NoticeBody} />;
export const ElenaFuture: React.FC = () => <AdFrame b={E5} body={FutureBody} />;
export const ElenaPause: React.FC = () => <AdFrame b={E6} body={PauseBody} />;
