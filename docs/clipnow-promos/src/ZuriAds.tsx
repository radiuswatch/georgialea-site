// Three 30 s ads for Zuri's "The 20-Minute Everyday Athlete" ($9.99). Every line on screen comes from the book.
// No weight-loss, body-change or medical claims; the book's own "not medical advice" line is on screen.
//   ZuriTwenty  "Your 20 minutes"   — 3 / 15 / 2 split, the week plan, work/rest stepping up
//   ZuriMoves   "Easier or harder"  — five moves with both versions from the move library
//   ZuriFood    "Easy food"         — three habits + five 10-minute ideas
import React from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import { EASE, mix, ramp, softShadow } from './Polish';
import { BOOKS, BOOK_TOTAL, Book, Exit, Hook, MONO, Outro, Press, Price, SANS, SERIF, Stage, W, clamp, words } from './BookAd';

const Z = BOOKS.zuri;
const T = Z.theme;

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
const Note: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  return <div style={{ position: 'absolute', left: 70, right: 70, top: 1480, textAlign: 'center', fontFamily: SANS, fontSize: 30, color: T.muted, opacity: ramp(f, 8, 10, EASE.out) }}>{text}</div>;
};
const FIT = 'General fitness information, not medical advice. Check with your doctor before starting.';

// ═══════ Ad 1 · Your 20 minutes ═══════
const SPLIT = [{ m: 3, t: 'Warm-up' }, { m: 15, t: '3 rounds of 5 moves' }, { m: 2, t: 'Cool-down' }];
const WEEK = [['MON', 'Workout A', 'Legs & Glutes'], ['TUE', 'Workout B', 'Arms & Core'], ['WED', 'Workout C', 'Full-Body Cardio'], ['THU', '20-min walk', '+ 5-min stretch'], ['FRI', 'Workout A', 'Legs & Glutes'], ['SAT', 'Your pick', 'B or C'], ['SUN', 'Rest', 'Stretch if you like']];
const STEPS = [['Week 1', 30, 30], ['Week 2', 35, 25], ['Week 3', 40, 20], ['Week 4', 45, 15]];
const TwentyBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const P1 = Math.round(d * 0.34), P2 = Math.round(d * 0.7);
  const seg = f < P1 ? 0 : f < P2 ? 1 : 2;
  const lf = seg === 0 ? f : seg === 1 ? f - P1 : f - P2;
  return (
    <Stage b={Z1} glowY={45}>
      {seg === 0 && (<>
        <Head eb="How it works" w={words('Every workout is 20 minutes.', ['20', 'minutes.'], ['is'])} />
        <div style={{ position: 'absolute', left: 70, right: 70, top: 680, height: 130, display: 'flex', gap: 12 }}>
          {SPLIT.map((s, k) => {
            const g = ramp(lf, 12 + k * 14, 18, EASE.out);
            return <div key={k} style={{ flex: s.m, borderRadius: 18, background: k === 1 ? T.accent : T.bg2, border: `1px solid ${T.accent}66`, transform: `scaleX(${g})`, transformOrigin: '0 50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 800, fontSize: k === 1 ? 64 : 30, whiteSpace: 'nowrap', color: k === 1 ? T.ink : T.text }}>{g > 0.6 ? `${s.m} min` : ''}</div>;
          })}
        </div>
        <div style={{ position: 'absolute', left: 70, right: 70, top: 840, display: 'flex', gap: 12 }}>
          {SPLIT.map((s, k) => <div key={k} style={{ flex: s.m, minWidth: 160, fontFamily: SANS, fontSize: 32, color: T.muted, opacity: ramp(lf, 30 + k * 14, 10, EASE.out), textAlign: k === 2 ? 'right' : 'left' }}>{s.t}</div>)}
        </div>
        <div style={{ position: 'absolute', left: 70, right: 70, top: 1040, fontFamily: SERIF, fontStyle: 'italic', fontSize: 60, color: T.text, opacity: ramp(lf, 70, 14, EASE.out) }}>“You don't need motivation. You need a 20-minute habit.”</div>
      </>)}
      {seg === 1 && (<>
        <Head eb="Your week" w={words('Three workouts, a walk, and rest.', ['and', 'rest.'], ['workouts,'])} />
        {WEEK.map(([day, a, b2], k) => {
          const at = 8 + k * Math.round(Z1.beat); const r = ramp(lf, at, 10, EASE.overshoot);
          return lf < at ? null : (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 560 + k * 122, height: 104, borderRadius: 18, background: k === 6 ? '#1A1210' : T.bg2, border: `1px solid ${T.accent}44`,
              display: 'flex', alignItems: 'center', gap: 28, padding: '0 30px', opacity: Math.min(1, ramp(lf, at, 5, EASE.out)), transform: `translateX(${(1 - r) * 80}px)` }}>
              <span style={{ width: 90, fontFamily: MONO, fontWeight: 700, fontSize: 30, color: T.accent }}>{day}</span>
              <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, color: T.text }}>{a}</span>
              <span style={{ marginLeft: 'auto', fontFamily: SANS, fontSize: 28, color: T.muted }}>{b2}</span>
            </div>
          );
        })}
      </>)}
      {seg === 2 && (<>
        <Head eb="4 weeks" w={words('A little harder each week.', ['harder'], ['harder'])} />
        {STEPS.map(([w, work, rest], k) => {
          const at = 8 + k * 16; const r = spring({ frame: Math.max(0, lf - at), fps: 30, config: { damping: 14, stiffness: 140 } });
          const wp = (work as number) / 60;
          return lf < at ? null : (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 620 + k * 190, opacity: Math.min(1, r * 1.5) }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 30, color: T.text }}><span>{w}</span><span style={{ color: T.muted }}>{`${work}s work · ${rest}s rest`}</span></div>
              <div style={{ marginTop: 14, height: 56, borderRadius: 14, background: `${T.text}18`, overflow: 'hidden', display: 'flex' }}>
                <div style={{ width: `${wp * 100 * r}%`, background: T.accent }} />
              </div>
            </div>
          );
        })}
      </>)}
      <Note text={FIT} />
    </Stage>
  );
};

// ═══════ Ad 2 · Easier or harder ═══════
const MOVES: [string, string, string][] = [
  ['Squat', 'Squat to a real chair and stand back up.', 'Pause 2 seconds at the bottom.'],
  ['Push-up', 'Hands on a counter or knees down.', 'Slow 3-second lowering.'],
  ['Reverse lunge', 'Hold a wall or chair for balance.', 'Add a knee drive at the top.'],
  ['Mountain climber', 'Hands on a counter, slow steps.', 'Faster pace.'],
  ['High knees', 'March in place.', 'Faster, higher knees.'],
];
const MovesBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const per = Math.floor(d / MOVES.length);
  const i = Math.min(MOVES.length - 1, Math.floor(f / per));
  const lf = f - i * per;
  const [name, easy, hard] = MOVES[i];
  const nm = spring({ frame: lf, fps: 30, config: { damping: 14, stiffness: 150 } });
  const e = ramp(lf, 12, 12, EASE.overshoot), h = ramp(lf, 22, 12, EASE.overshoot);
  const out = i < MOVES.length - 1 ? ramp(lf, per - 8, 8, EASE.exit) : 0;
  return (
    <Stage b={Z2} glowY={45}>
      <Head eb="Move library" w={words('Make any move easier or harder.', ['easier', 'or', 'harder.'], ['move'])} />
      <div style={{ position: 'absolute', right: 70, top: 300, fontFamily: MONO, fontSize: 30, color: T.muted }}>{`${i + 1} / ${MOVES.length}`}</div>
      <div style={{ opacity: 1 - out, transform: `translateY(${-out * 40}px)` }}>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 620, textAlign: 'center', fontFamily: SERIF, fontSize: 110, color: T.text, transform: `scale(${mix(1.3, 1, nm)})`, opacity: Math.min(1, nm * 1.5) }}>{name}</div>
        {[['EASIER', easy, e, -1], ['HARDER', hard, h, 1]].map(([lab, txt, t, side], k) => (
          <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 840 + k * 280, height: 240, borderRadius: 28, padding: '34px 40px', boxSizing: 'border-box',
            background: k === 0 ? T.bg2 : T.accent, color: k === 0 ? T.text : T.ink, border: `1px solid ${T.accent}66`, boxShadow: softShadow(30, { color: '#000000', strength: 2 }),
            opacity: Math.min(1, (t as number) * 1.5), transform: `translateX(${(1 - (t as number)) * 200 * (side as number)}px)` }}>
            <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 28, letterSpacing: '0.16em', opacity: 0.8 }}>{lab}</div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 48, lineHeight: 1.2, marginTop: 14 }}>{txt}</div>
          </div>
        ))}
      </div>
      <Note text={FIT} />
    </Stage>
  );
};

// ═══════ Ad 3 · Easy food, no perfect diet ═══════
const HABITS = ['Water first thing', 'Protein at every meal', 'A plate that’s half vegetables when you can'];
const IDEAS: [string, string][] = [['Green smoothie', 'Banana, spinach, Greek yogurt, milk, ice.'], ['Overnight oats', 'Oats, milk, yogurt, berries. Fridge overnight.'], ['Egg & veggie scramble', '2–3 eggs, spinach, any leftover veg.'], ['Tuna or bean wrap', 'Whole-grain wrap, greens, a little yogurt sauce.'], ['Sheet-pan dinner', 'Chicken or tofu, sweet potato, frozen veg. 5 min of your time.']];
const FoodBody: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const P1 = Math.round(d * 0.36);
  const lf = f - P1;
  return (
    <Stage b={Z3} glowY={45}>
      {f < P1 ? (<>
        <Head eb="Fuel simple" w={words('Three simple habits.', ['habits.'], ['simple'])} />
        {HABITS.map((t, k) => {
          const at = 10 + k * Math.round(2 * Z3.beat); const r = ramp(f, at, 12, EASE.overshoot);
          return f < at ? null : (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 620 + k * 250, display: 'flex', alignItems: 'center', gap: 34, opacity: Math.min(1, ramp(f, at, 6, EASE.out)), transform: `scale(${mix(0.9, 1, r)})`, transformOrigin: '0 50%' }}>
              <div style={{ width: 110, height: 110, borderRadius: 55, background: T.accent, color: T.ink, fontFamily: SANS, fontWeight: 800, fontSize: 56, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>{k + 1}</div>
              <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 54, lineHeight: 1.15, color: T.text }}>{t}</div>
            </div>
          );
        })}
      </>) : (<>
        <Head eb="Five 10-minute ideas" w={words('Easy food. No perfect diet.', ['No', 'perfect', 'diet.'], ['food.'])} />
        {IDEAS.map(([t, s], k) => {
          const at = 8 + k * Math.round(2 * Z3.beat); const r = ramp(lf, at, 12, EASE.overshoot);
          return lf < at ? null : (
            <div key={k} style={{ position: 'absolute', left: 70, right: 70, top: 560 + k * 172, height: 150, borderRadius: 22, background: T.bg2, border: `1px solid ${T.accent}44`, padding: '22px 32px', boxSizing: 'border-box',
              opacity: Math.min(1, ramp(lf, at, 6, EASE.out)), transform: `translateX(${(1 - r) * 80}px)` }}>
              <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 44, color: T.text }}><span style={{ fontFamily: MONO, color: T.accent, fontSize: 32, marginRight: 16 }}>{k + 1}</span>{t}</div>
              <div style={{ fontFamily: SANS, fontSize: 30, color: T.muted, marginTop: 8 }}>{s}</div>
            </div>
          );
        })}
      </>)}
      <Note text="General ideas, not a meal plan or medical advice." />
    </Stage>
  );
};

const Z1: Book = { ...Z, hook: words('Your whole workout fits in 20 minutes.', ['20', 'minutes.'], ['workout']), music: 'audio/cat-walk.mp3', startFrom: 451, beat: 13.847 };
const Z2: Book = { ...Z, hook: words('Every move has an easier and a harder version.', ['easier', 'harder'], ['has']), music: 'audio/house-vibez.mp3', startFrom: 3, beat: 14.754 };
const Z3: Book = { ...Z, hook: words('Easy food. No perfect diet.', ['No', 'perfect', 'diet.'], ['food.']), music: 'audio/tonight-hiphop.mp3', startFrom: 11, beat: 17.145 };

export const ZuriTwenty: React.FC = () => <AdFrame b={Z1} body={TwentyBody} />;
export const ZuriMoves: React.FC = () => <AdFrame b={Z2} body={MovesBody} />;
export const ZuriFood: React.FC = () => <AdFrame b={Z3} body={FoodBody} />;
