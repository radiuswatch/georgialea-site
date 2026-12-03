#!/usr/bin/env python3
"""Zuri Vale, weekly series #1: The Holiday-Season Movement Plan (20 minutes a day through December)
-> plan.html, then render.cjs -> PDF. Same page system and style.css as ../zuri (one <section class="page"> per US Letter page).
cover.jpg (same folder) is embedded full-bleed on the cover; the cover layout works with any photo."""
import base64, os, re
D = os.path.dirname(os.path.abspath(__file__))
photo = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(D, 'cover.jpg'), 'rb').read()).decode()
TITLE = 'The Holiday-Season Movement Plan'
AILABEL = 'Zuri Vale is an AI-generated digital creator. Not medical advice.'

P = []      # page html (without folio)
TOC = []    # (part, label, page_no)
def page(body, toc=None, part=None, cls=''):
    P.append((cls, body))
    if toc: TOC.append((part, toc, len(P)))

# ---------------------------------------------------------------- cover
page(f'''<img src="{photo}" alt=""><div class="cv">
  <div class="kick">Zuri Vale presents</div>
  <h1>The Holiday-Season<br><em>Movement Plan</em></h1>
  <p class="sub">20 minutes a day through December: simple, home-friendly sessions for more energy and a brighter season</p>
  <div class="chips"><span>20-minute sessions</span><span>Little or no equipment</span><span>Travel &amp; party-week options</span></div></div>
  <div class="aifoot">{AILABEL} Talk to your doctor before starting a new exercise plan.</div>''', cls='cover')

# ---------------------------------------------------------------- welcome
page('''<div class="kick">Welcome</div><h2>Hi, I'm Zuri.</h2>
  <p class="lead">December is my favorite month and my busiest one. The days are short, the calendar is full, and the first thing most of us
  drop is the thing that keeps us feeling good: moving our bodies.</p>
  <p>This book is my answer to that. It is not a challenge, a boot camp or a "before January" crash plan. It is a gentle, realistic way to keep
  moving through the season: <b>twenty minutes a day</b>, in your living room, a hotel room, a guest room or around the block, with almost no
  equipment. Some days you will feel strong and want more. Some days ten minutes and a walk after dinner will be the win. Both count.</p>
  <p>What I hope you notice by the end of the month is not a number. It is steadier energy on busy days, a lighter mood when the evenings get
  dark, better sleep after the parties, and the quiet confidence of having kept a promise to yourself in the busiest weeks of the year.</p>
  <div class="pull">The goal is not to be perfect in December. The goal is to still feel like yourself in January.</div>
  <h3>How to use this book</h3>
  <ul class="ticks">
   <li><b>Read the safety page first</b>, and talk to your doctor if you have a health condition, take medication, are pregnant, or are new to exercise.</li>
   <li><b>Learn the five sessions in Parts 1 and 2.</b> Every day in the plan uses one of them, so after the first week you will not need to look anything up.</li>
   <li><b>Follow the day-by-day plan in Part 3.</b> Day 1 can be any day. Rest days are built in, and so are quick options for travel and party weeks.</li>
   <li><b>Use the trackers in Part 4.</b> Ticking a box every day is surprisingly motivating, and your notes will show you what helps.</li>
  </ul>
  <div class="grid3"><div class="box"><b>20</b><span>minutes a day, warm-up and cool-down included</span></div>
  <div class="box"><b>5</b><span>simple sessions you can do almost anywhere</span></div>
  <div class="box"><b>31</b><span>days, with rest days and busy-day options built in</span></div></div>
  <p class="sig">See you on the mat, Zuri</p>''')

page('__TOC__')

# ---------------------------------------------------------------- safety
page('''<div class="kick">Before you begin</div><h2>Read this first</h2>
  <p class="lead">Moving more is safe and helpful for most people, and the sessions in this book are designed to be gentle to start. Still,
  everyone's body and health are different. Please read this page before your first session.</p>
  <div class="warnbox"><h3>Talk to your doctor before you start if:</h3>
  <ul class="dots">
   <li>You have a heart condition, high blood pressure, diabetes, asthma or other lung disease, kidney disease, or any other ongoing health condition.</li>
   <li>You have ever had chest pain, fainting or dizziness during or after physical activity.</li>
   <li>You are pregnant, have recently given birth, or are recovering from surgery, an injury or an illness.</li>
   <li>You have joint, back or bone problems, or a doctor has ever advised you to limit your activity.</li>
   <li>You take medication that affects your heart rate, blood pressure or blood sugar.</li>
   <li>You have been inactive for a long time and are not sure where to begin, or you are simply unsure. When in doubt, ask.</li>
  </ul></div>
  <div class="two">
   <div class="warnbox" style="margin:0"><h3>Stop right away if you feel:</h3>
    <ul class="dots"><li>Chest pain, pressure or tightness, or pain spreading to the arm, back, neck or jaw</li>
    <li>Dizziness, light-headedness or faintness</li><li>Unusual shortness of breath, or a racing or irregular heartbeat</li>
    <li>Sharp or worsening pain in a joint or muscle</li><li>Nausea or a cold sweat</li></ul>
    <p style="font-size:11.5px;margin:0"><b>Call 911 or your local emergency number</b> for chest pain, fainting or symptoms that do not settle quickly with rest.</p></div>
   <div class="sandbox"><h3 style="margin-top:0">Good habits for every session</h3>
    <ul class="ticks"><li>Always do the warm-up, even on short days</li><li>Clear the floor and use a sturdy, non-rolling chair</li>
    <li>Keep water nearby, even in cold weather</li><li>Work at a pace where you can still talk</li>
    <li>Choose the easier version whenever you are unsure</li><li>Mild muscle soreness for a day or two is common; pain is not. Rest, and get it checked if it persists</li></ul></div>
  </div>
  <p class="small" style="margin-top:12px"><b>Facts checked December 3, 2026.</b> Guidance in this book is based on public health sources listed on the
  sources page. This book is general fitness education, not medical advice, and it does not replace care from a qualified healthcare professional.</p>''',
  toc='Read this first: safety', part='Getting started')

# ---------------------------------------------------------------- part 1
page('''<div class="kick">Part 1 · Why twenty minutes</div><h2>Small sessions, real benefits</h2>
  <p class="lead">You do not need an hour at the gym to look after your body in December. Public health guidance is built around weekly
  totals, and short sessions add up.</p>
  <div class="two stretch">
   <div class="sandbox"><h3 style="margin-top:0">What the guidelines say</h3>
    <p>The U.S. Physical Activity Guidelines for Americans and the World Health Organization recommend that adults aim for
    <b>at least 150 minutes a week of moderate-intensity activity</b> (or 75 minutes of vigorous activity, or a mix), plus
    <b>muscle-strengthening activity on two or more days a week</b> that works the major muscle groups.</p>
    <p>Both also make a hopeful point: <b>every move counts.</b> Any amount of activity is better than none, and there is no longer a rule
    that activity must come in blocks of ten minutes or more to count.</p></div>
   <div class="sandbox"><h3 style="margin-top:0">How this plan fits</h3>
    <p>A typical week in this plan has five or six 20-minute sessions: two strength sessions, plus cardio, brisk walking and mobility. That
    gives you around 100 to 120 minutes of planned movement and both of your weekly strength days.</p>
    <p>Add the everyday movement of the season, such as walking through stores, carrying bags, playing with kids or dancing at a party, and
    many people will reach or come close to the 150-minute mark. If you are starting from very little, any increase is a good step.</p></div>
  </div>
  <h3>Why I chose twenty minutes</h3>
  <ul class="ticks">
   <li><b>It fits a December day.</b> Before work, while dinner is in the oven, or between wrapping and hosting.</li>
   <li><b>It is long enough to feel.</b> Many people notice they feel more awake, calmer and in a better mood after a short session.</li>
   <li><b>It is short enough to repeat.</b> Consistency matters more than any single workout. A session you will actually do beats a perfect one you skip.</li>
   <li><b>It leaves room for life.</b> You still have energy for the people and celebrations that make this season special.</li>
  </ul>
  <div class="note"><p><b>What this plan is about:</b> energy, consistency, mood and enjoying the season. It makes no promises about your body
  shape or size, and it does not ask you to "earn" holiday food. Food and celebrations are part of a good December, not something to work off.</p></div>''',
  toc='Small sessions, real benefits', part='Part 1 · Why twenty minutes')

page('''<div class="kick">Part 1 · Why twenty minutes</div><h2>How every session works</h2>
  <p class="lead">Every session in this book follows the same simple shape, so you always know what comes next.</p>
  <div class="seg"><div class="s1"><b>4 min</b>Warm-up: wake up joints, raise your heart rate gradually</div>
   <div class="s2"><b>13 min</b>Main block: strength, cardio, mobility or a brisk walk, depending on the day</div>
   <div class="s3"><b>3 min</b>Cool-down: slow down, breathe, stretch</div></div>
  <h3>How hard should it feel?</h3>
  <p>The CDC describes two easy ways to judge effort without any gadgets. Use them in every session.</p>
  <div class="two stretch">
   <div class="card"><h3>The talk test</h3><p><b>Moderate effort:</b> you can talk, but you could not sing.</p>
   <p><b>Vigorous effort:</b> you can only say a few words before pausing for a breath.</p>
   <p>Most of this plan sits at moderate effort. Short harder moments are optional.</p></div>
   <div class="card"><h3>The 0 to 10 scale</h3><p>0 is sitting still and 10 is your absolute maximum.</p>
   <p><b>5 to 6</b> is moderate effort. <b>7 to 8</b> is where vigorous effort begins.</p>
   <p>Aim for about 5 to 6 on most days. Note your number in the tracker after each session.</p></div>
  </div>
  <h3>What you need</h3>
  <table class="tbl"><tr><th style="width:32%">Item</th><th>Used for</th></tr>
   <tr><td><b>A little floor space</b></td><td>About the size of a yoga mat, with room to step to each side.</td></tr>
   <tr><td><b>A towel or mat</b></td><td>Floor moves such as bridges, dead bugs and bird dogs.</td></tr>
   <tr><td><b>A sturdy chair</b></td><td>Chair squats and support for balance. Choose one without wheels, placed against a wall.</td></tr>
   <tr><td><b>A wall or kitchen counter</b></td><td>Wall or counter push-ups.</td></tr>
   <tr><td><b>Optional: a backpack or tote</b></td><td>Add a few books or water bottles for rows and squats when you want more challenge.</td></tr>
   <tr><td><b>Supportive shoes and water</b></td><td>For every session, indoors or out.</td></tr>
  </table>
  <p class="small" style="margin-top:8px">No dumbbells, bands or machines are needed. If you already have light weights, you can use them in place of the backpack.</p>''',
  toc='How every session works', part='Part 1 · Why twenty minutes')

page('''<div class="kick">Part 1 · Why twenty minutes</div><h2>Easier, harder: turning the dial</h2>
  <p class="lead">Every session works at three levels. Start at Level 1 unless you already exercise regularly, and move up one dial at a time.</p>
  <div class="lvl">
   <div><b>Level 1</b><span>Gentle start</span><ul><li>30 seconds of work, 30 seconds rest</li><li>Easier version of each move</li><li>Effort about 4 to 5</li><li>One or two rounds</li></ul></div>
   <div class="on"><b>Level 2</b><span>Steady</span><ul><li>40 seconds of work, 20 seconds rest</li><li>Standard version of each move</li><li>Effort about 5 to 6</li><li>Full number of rounds</li></ul></div>
   <div><b>Level 3</b><span>Strong</span><ul><li>45 seconds of work, 15 seconds rest</li><li>Harder version of some moves</li><li>Effort about 6 to 7, short bursts higher</li><li>Full rounds, slower lowering</li></ul></div>
  </div>
  <h3>Five dials you can turn</h3>
  <table class="tbl"><tr><th style="width:28%">Dial</th><th>To make it easier</th><th>To make it harder</th></tr>
   <tr><td><b>Time</b></td><td>Shorter work blocks, longer rests</td><td>Longer work blocks, shorter rests</td></tr>
   <tr><td><b>Range</b></td><td>Smaller movements, e.g. sit fully on the chair</td><td>Deeper movements, e.g. hover above the chair</td></tr>
   <tr><td><b>Leverage</b></td><td>Hands higher (wall, then counter)</td><td>Hands lower (sturdy step, then floor)</td></tr>
   <tr><td><b>Tempo</b></td><td>Smooth, comfortable pace</td><td>Lower slowly for a count of three</td></tr>
   <tr><td><b>Load</b></td><td>Body weight only</td><td>A lightly filled backpack</td></tr>
  </table>
  <h3>When to move up or down</h3>
  <ul class="ticks">
   <li><b>Move up one dial</b> when a session feels like a 4 or below and you finish feeling you had plenty left. Change one thing at a time.</li>
   <li><b>Stay where you are</b> when it feels like a 5 or 6. That is the sweet spot for this plan, and staying there all month is a success.</li>
   <li><b>Move down</b> on days you slept badly, feel run-down, are traveling, or are sore. Easier sessions still count as done.</li>
  </ul>
  <div class="note"><p><b>The two-day rule:</b> if you feel unusually tired, achy or low for two days in a row, take a rest day and drop back a
  level for the next few sessions. If something hurts, or you feel unwell, rest and check with a healthcare professional.</p></div>''',
  toc='Easier, harder: turning the dial', part='Part 1 · Why twenty minutes')

# ---------------------------------------------------------------- part 2: moves and sessions
page('''<div class="kick">Part 2 · The moves</div><h2>Warm-up and cool-down</h2>
  <p class="lead">Never skip these, especially in cold weather and on mornings when you feel stiff. They are part of your twenty minutes.</p>
  <h3 style="margin-top:4px">The 4-minute warm-up (30 seconds each)</h3>
  <table class="tbl"><tr><th style="width:30%">Move</th><th>How</th></tr>
   <tr><td><b>1. March in place</b></td><td>Easy march, swinging your arms. Gradually lift your knees a little higher.</td></tr>
   <tr><td><b>2. Shoulder rolls</b></td><td>Roll both shoulders slowly backward, then forward. Keep breathing.</td></tr>
   <tr><td><b>3. Arm swings</b></td><td>Swing your arms across your chest and open wide, like a big hug and release.</td></tr>
   <tr><td><b>4. Hip circles</b></td><td>Hands on hips, draw slow circles in each direction.</td></tr>
   <tr><td><b>5. Step-touch</b></td><td>Step side to side, tapping the free foot in. Add arm reaches overhead.</td></tr>
   <tr><td><b>6. Mini squats</b></td><td>Sit your hips back a few inches and stand. Use the chair back for balance if you like.</td></tr>
   <tr><td><b>7. Heel digs and toe taps</b></td><td>Alternate tapping a heel forward and a toe back to wake up ankles and calves.</td></tr>
   <tr><td><b>8. Reach and twist</b></td><td>Feet hip-width apart, reach one arm across your body and turn gently from your middle. Alternate sides.</td></tr>
  </table>
  <h3>The 3-minute cool-down</h3>
  <div class="two">
   <div class="sandbox"><ul class="ticks" style="margin:0"><li><b>1 minute:</b> slow march or walk, breathing out longer than you breathe in</li>
    <li><b>30 seconds:</b> calf stretch against the wall, each side</li><li><b>30 seconds:</b> standing thigh stretch, holding the chair, each side</li></ul></div>
   <div class="sandbox"><ul class="ticks" style="margin:0"><li><b>30 seconds:</b> chest opener, hands clasped behind you or on a doorframe</li>
    <li><b>30 seconds:</b> hands on knees, round and arch your back slowly</li><li>Finish with three slow breaths. Note your effort number.</li></ul></div>
  </div>
  <p class="small" style="margin-top:10px">Stretch to a gentle pull, never to pain, and hold still rather than bouncing.</p>''',
  toc='Warm-up and cool-down', part='Part 2 · Moves and sessions')

def movepage(kick, title, lead, rows, note):
    r = ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td class="e"><b>Easier</b>{c}</td><td class="h"><b>Harder</b>{d}</td></tr>' for a, b, c, d in rows)
    return (f'''<div class="kick">{kick}</div><h2>{title}</h2><p class="lead">{lead}</p>
      <table class="tbl mv"><tr><th>Move</th><th>How to do it</th><th>Easier</th><th>Harder</th></tr>{r}</table>
      <div class="note"><p>{note}</p></div>''')

page(movepage('Part 2 · The moves', 'Strength moves',
  'These eight moves cover your legs, hips, back, chest, shoulders, arms and middle. Move slowly and with control; quality beats speed.',
  [('Chair squat', 'Stand in front of the chair, feet hip-width. Sit your hips back to lightly touch the seat, then stand tall, pressing through your whole foot.', 'Sit fully, then stand; use hands on thighs', 'Hover above the seat; hold the backpack at your chest'),
   ('Wall or counter push-up', 'Hands on the wall or counter at shoulder height, body in a straight line. Bend your elbows to bring your chest toward your hands, then press away.', 'Use the wall and stand closer', 'Hands on a sturdy step or the floor, knees down or up'),
   ('Glute bridge', 'Lie on your back, knees bent, feet flat. Press through your heels to lift your hips until your body forms a line from shoulders to knees. Lower slowly.', 'Smaller lift; pause at the top', 'Hold for 3 counts; or march your feet slowly at the top'),
   ('Backpack row', 'Hold the backpack with both hands, hinge forward from the hips with a long back and soft knees. Pull the bag toward your ribs, then lower.', 'Empty bag, or squeeze shoulder blades with no bag', 'Add books; lower for a count of three'),
   ('Reverse lunge', 'Holding the chair back, step one foot back and lower both knees gently, then push through the front foot to return. Alternate sides.', 'Shorter step, shallow bend', 'No hand support; slower lowering'),
   ('Dead bug', 'Lie on your back, knees bent above hips, arms toward the ceiling. Slowly reach one arm back and the opposite leg out, keeping your lower back steady. Alternate.', 'Move only your arms, or only your legs', 'Straighten the leg further; slow count of four'),
   ('Bird dog', 'On hands and knees, reach one arm forward and the opposite leg back, keeping your hips level. Return and switch.', 'Slide one hand or one foot only', 'Pause for 3 counts at full reach'),
   ('Calf raise', 'Holding the chair, rise onto the balls of your feet, then lower slowly.', 'Small lift, both hands on chair', 'Slower lowering, or one foot at a time')],
  '<b>Breathe out on the effort</b> (as you stand, push or lift) and never hold your breath. If any move causes joint pain, swap it for its easier version or skip it.'),
  toc='Strength moves', part='Part 2 · Moves and sessions')

page(movepage('Part 2 · The moves', 'Cardio and mobility moves',
  'Cardio moves raise your heart rate; mobility moves help you feel looser after long car rides, desk days and big meals. Every cardio move has a no-jump version.',
  [('March with reach', 'March briskly in place, reaching alternate arms overhead.', 'Slower march, arms at chest height', 'High knees at a quicker pace'),
   ('Step jack', 'Step one foot out to the side while raising both arms, step back in, then switch sides.', 'Arms to shoulder height only', 'Jumping jack, if your joints like it'),
   ('Skater step', 'Step wide to the right and sweep the left foot behind, then step left. Keep a gentle rhythm.', 'Smaller step, tap behind', 'Wider step with a small hop'),
   ('Shadow boxing', 'Soft knees, light punches across and forward while shifting your weight from foot to foot.', 'Slower punches, feet still', 'Faster punches with a bounce'),
   ('Stair or step-ups', 'Step up onto the bottom stair or a sturdy step with the whole foot, then down. Hold the rail. Switch the lead foot every 30 seconds.', 'Lower step, slower pace', 'Quicker pace; add an arm drive'),
   ('Cat-cow', 'On hands and knees, slowly round your back toward the ceiling, then let your chest drop forward and lift your gaze.', 'Seated, hands on knees', 'Add a slow side bend each way'),
   ('Lunge and reach', 'From a short lunge with the back knee on a towel, reach the same-side arm up and lean gently to open the front of the hip.', 'Hold a chair for balance', 'Add a slow twist toward the front leg'),
   ('Open book', 'Lie on your side with knees bent, arms out in front. Lift the top arm and open it across to the other side, following it with your eyes.', 'Smaller arc', 'Hold the open position for two breaths')],
  '<b>No-jump days:</b> in a hotel, apartment or guest room, or when your knees prefer it, always choose the easier version. You will still get your heart rate up.'),
  toc='Cardio and mobility moves', part='Part 2 · Moves and sessions')

page('''<div class="kick">Part 2 · The sessions</div><h2>Your five sessions</h2>
  <p class="lead">Each one is 20 minutes: the 4-minute warm-up, a 13-minute main block, and the 3-minute cool-down. Times below are for Level 2.</p>
  <div class="sess">
   <div class="card"><div class="tag">Session A · Strength</div><h3><span class="letter">A</span>Full-body strength</h3>
    <p>40 seconds work, 20 seconds rest. Two rounds (10 min), then a 3-minute finisher.</p>
    <ol><li>Chair squat</li><li>Wall or counter push-up</li><li>Glute bridge</li><li>Backpack row</li><li>Dead bug</li></ol>
    <p style="margin-top:4px"><b>Finisher:</b> 1 min reverse lunges, 1 min calf raises, 1 min bird dog.</p></div>
   <div class="card"><div class="tag">Session B · Cardio</div><h3><span class="letter">B</span>Living-room cardio</h3>
    <p>30 seconds work, 30 seconds easy march. Two rounds of six moves (12 min), then 1 minute easy.</p>
    <ol><li>March with reach</li><li>Step jack</li><li>Skater step</li><li>Shadow boxing</li><li>Step-ups</li><li>Your favorite of the five, to music</li></ol></div>
   <div class="card"><div class="tag">Session C · Mobility &amp; core</div><h3><span class="letter">C</span>Unwind and steady</h3>
    <p>Slow and calm. About 1 minute each, then repeat the list once.</p>
    <ol><li>Cat-cow</li><li>Lunge and reach (each side)</li><li>Open book (each side)</li><li>Bird dog</li><li>Glute bridge with a 3-count hold</li></ol>
    <p style="margin-top:4px">Breathe slowly through your nose. This is the session for stressful days.</p></div>
   <div class="card"><div class="tag">Session D · Walk</div><h3><span class="letter">D</span>Brisk walk</h3>
    <p>Outdoors, in a mall, along a hallway, or marching in place to music.</p>
    <ol><li>Use the 4-minute warm-up, or walk easily</li><li>13 minutes at talk-test pace: you can talk, not sing</li><li>Optional: 3 × 1 minute a little faster</li><li>Slow down and do the cool-down stretches</li></ol></div>
   <div class="card"><div class="tag">Session E · Express</div><h3><span class="letter">E</span>10 + 10 busy-day split</h3>
    <p><b>Morning 10:</b> 3-minute warm-up, then 2 rounds of chair squat, wall push-up and glute bridge, 40 seconds each, with a short stretch to finish.</p>
    <p><b>Later 10:</b> a 10-minute walk, ideally after a meal. Only one half done? It still counts.</p></div>
   <div class="card" style="background:var(--sand)"><div class="tag">Rest day</div><h3><span class="letter r">R</span>Rest and restore</h3>
    <p>Rest days are part of the plan, not a break from it. Your body adapts and recovers between sessions.</p>
    <p>If you would like to move, keep it easy: a relaxed stroll, a few cool-down stretches, or play with the kids. No effort above 3.</p></div>
  </div>''', toc='Your five sessions', part='Part 2 · Moves and sessions')

page('''<div class="kick">Part 2 · The sessions</div><h2>Travel and party-week options</h2>
  <p class="lead">December rarely goes to plan. These swaps keep you moving without stress. On any day of the plan you may replace the
  session with one of these and tick the box.</p>
  <table class="tbl"><tr><th style="width:30%">Situation</th><th>Try this</th></tr>
   <tr><td><b>Hotel or guest room</b></td><td>Session A with no jumping, using the bed edge for squats and the desk or wall for push-ups. Use a towel as your mat. Choose no-jump versions to keep things quiet for neighbors.</td></tr>
   <tr><td><b>Travel day</b></td><td>Session E: 10 minutes of mobility before you leave, and a 10-minute walk at a rest stop or through the airport. On long trips, stand and stretch your calves and hips when it is safe to do so.</td></tr>
   <tr><td><b>Hosting all day</b></td><td>A 10-minute warm-up and strength mini-circuit before guests arrive, then invite everyone on a walk after the meal.</td></tr>
   <tr><td><b>Party tonight</b></td><td>Move earlier in the day, while you have time and energy. Dancing at the party is a perfectly good bonus.</td></tr>
   <tr><td><b>Short on sleep</b></td><td>Session C or a gentle walk. Keep effort around 3 to 4. Sleep is part of your plan too.</td></tr>
   <tr><td><b>Feeling run-down or unwell</b></td><td>Rest. If you have a fever, chest symptoms or feel ill, skip exercise until you have recovered, and ease back in at Level 1.</td></tr>
   <tr><td><b>Kids at home</b></td><td>Turn Session B into a dance party: each child picks a song and a move. Everyone gets a turn.</td></tr>
   <tr><td><b>Snow to clear</b></td><td>Shoveling is real exertion, especially in cold air. See the cold-weather page before you count it as your session.</td></tr>
  </table>
  <h3>The never-miss-twice rule</h3>
  <p>Missing a day is normal; it happens to everyone in December. The trick is to make the next day happen, even if it is only ten minutes.
  There is no "starting over" in this plan. You simply pick up at the next day.</p>
  <div class="note"><p><b>Food and drink:</b> enjoy the celebrations. Drink water through the day, especially when traveling, in heated rooms,
  or if you drink alcohol, and avoid hard sessions after a late night or a large meal. A gentle walk after a meal is a lovely tradition to start.</p></div>''',
  toc='Travel and party-week options', part='Part 2 · Moves and sessions')

page('''<div class="kick">Part 2 · The sessions</div><h2>Moving safely in cold weather</h2>
  <p class="lead">A winter walk in daylight can lift a dark-afternoon mood like nothing else. A little planning keeps it safe and comfortable.</p>
  <div class="two stretch">
   <div class="sandbox"><h3 style="margin-top:0">Before you go</h3><ul class="ticks">
    <li><b>Check the temperature and wind chill.</b> In extreme cold, wind or ice, choose an indoor session instead.</li>
    <li><b>Dress in layers</b> you can remove as you warm up: a thin base layer that moves sweat away from your skin, a warm middle layer, and a wind- or water-resistant outer layer.</li>
    <li><b>Cover your head, hands and ears.</b> Gloves or mittens, a hat and a scarf or neck warmer.</li>
    <li><b>Warm up indoors</b> for a few minutes first.</li>
    <li><b>Be seen.</b> On dark afternoons and evenings, wear bright or reflective clothing and carry a light.</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">While you're out</h3><ul class="ticks">
    <li><b>Watch your footing.</b> Choose cleared, salted paths and shoes with good grip. Shorter steps help on slippery ground.</li>
    <li><b>Drink water.</b> You can lose fluid in cold, dry air even when you do not feel thirsty.</li>
    <li><b>Stay dry.</b> Wet clothing and skin lose heat quickly. Head home if you get soaked.</li>
    <li><b>Walk into the wind first,</b> so it is at your back on the way home when you may be sweaty.</li>
    <li><b>Tell someone your route,</b> or walk with a friend.</li></ul></div>
  </div>
  <div class="warnbox"><h3>Know the warning signs</h3>
   <p style="font-size:12.2px;margin-bottom:6px"><b>Frostbite:</b> numbness, loss of feeling, or skin that looks pale, waxy or hard, often on fingers, toes, ears, nose or cheeks.
   Get out of the cold right away and warm the area gently. Do not rub it. Seek medical care.</p>
   <p style="font-size:12.2px;margin:0"><b>Hypothermia:</b> intense shivering, slurred speech, clumsiness or loss of coordination, and unusual tiredness or confusion.
   This is an emergency: get indoors and call 911 or your local emergency number.</p></div>
  <h3>A note on snow shoveling</h3>
  <p>The American Heart Association warns that heavy snow shoveling in cold air puts real strain on the heart, especially for people who are
  not used to exercise or who have heart disease or its risk factors. If that is you, ask your doctor first, or ask someone else to clear the
  snow. Otherwise, warm up, push rather than lift where you can, take light loads and frequent breaks, and <b>stop immediately</b> for chest
  pain or pressure, light-headedness, or a racing or irregular heartbeat.</p>''',
  toc='Moving safely in cold weather', part='Part 2 · Moves and sessions')

# ---------------------------------------------------------------- part 3: the plan
page('''<div class="kick">Part 3 · The December plan</div><h2>Your 31-day roadmap</h2>
  <p class="lead">Four short phases take you from finding your rhythm to finishing the year feeling good. Every day has a session letter, one
  small focus and a check-in.</p>
  <table class="tbl"><tr><th>Week</th><th>Days</th><th>Theme</th><th>Suggested level</th><th>Main aim</th></tr>
   <tr><td class="nw"><b>Week 1</b></td><td class="nw">1 – 7</td><td>Find your twenty</td><td>Level 1</td><td>Learn the moves; make twenty minutes feel normal.</td></tr>
   <tr><td class="nw"><b>Week 2</b></td><td class="nw">8 – 14</td><td>Build the habit</td><td>Level 1 → 2</td><td>Anchor sessions to your day; practice the busy-day split.</td></tr>
   <tr class="hl"><td class="nw"><b>Week 3</b></td><td class="nw">15 – 21</td><td>The holiday week</td><td>Any level</td><td>Keep moving through travel, hosting and parties.</td></tr>
   <tr><td class="nw"><b>Week 4</b></td><td class="nw">22 – 31</td><td>Finish strong, gently</td><td>Your level</td><td>Return to rhythm; choose the habits you'll keep.</td></tr>
  </table>
  <h3>Choosing your Day 1</h3>
  <p>Day 1 can be any day. If you start on <b>Wednesday, December 9</b>, Week 3 falls on December 23 to 29 and Day 23 lands on New Year's Eve,
  with the last week carrying you gently into January. Starting at the beginning of December? Day 31 is New Year's Eve. Starting later?
  Simply follow the days in order. Use the December calendar in Part 4 to write in your own dates.</p>
  <h3>How to read the daily pages</h3>
  <ul class="ticks">
   <li><b>Session:</b> the letter (A to E, or R for rest) and the session name. Turn back to "Your five sessions" if you need a reminder.</li>
   <li><b>Focus:</b> one small idea for the day. Read it in the morning.</li>
   <li><b>Check-in:</b> rate energy and mood from 1 (low) to 5 (high) and your effort from 0 to 10, then tick the box. Shaded rows are rest days.</li>
   <li><b>Swaps are allowed.</b> Move sessions around your week, or swap in a travel or party-week option. The aim is about five sessions a week, with two of them strength.</li>
  </ul>
  <div class="note"><p><b>Rest days matter.</b> Take an extra one whenever you feel run-down, sore or short on sleep. Then pick up at the next
  day of the plan. Nothing is lost.</p></div>''',
  toc='Your 31-day roadmap', part='Part 3 · The December plan')

CI = '<td class="ci">Energy <i></i><br>Mood <i></i><br>Effort <i></i></td><td class="ok"></td>'
NAMES = {'A': 'Strength', 'B': 'Cardio', 'C': 'Mobility &amp; core', 'D': 'Brisk walk', 'E': '10 + 10 express', 'R': 'Rest day', '*': 'Your choice'}
def week_page(n, title, bar, lead, days, tip, tight=False):
    rows = ''
    for d, s, sub, head, text in days:
        cls = 'flex' if s == 'R' else ''
        rows += (f'<tr class="{cls}"><td class="d">{d}</td><td class="w"><b>{NAMES[s] if s == '*' else s + ' · ' + NAMES[s]}</b><span>{sub}</span></td>'
                 f'<td class="f"><b>{head}</b>{text}</td>{CI}</tr>')
    bars = ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in bar)
    return (f'''<div class="kick">Part 3 · Week {n}</div><h2>{title}</h2><div class="wkbar">{bars}</div>
      {f'<p style="font-size:12.6px">{lead}</p>' if lead else ''}
      <table class="week{" tight" if tight else ""}"><tr><th>Day</th><th>Session</th><th>Focus for today</th><th>Check-in</th><th>Done</th></tr>{rows}</table>
      <p class="small" style="margin-top:8px">{tip}</p>''')

W1 = [
 (1, 'A', 'Level 1', 'Meet the moves.', 'Do one round slowly, then a second if it feels good. Learn the shapes before you add any speed.'),
 (2, 'D', '20 min', 'Find your talk-test pace.', 'Walk briskly enough that you can talk but could not sing. That is your pace for the month.'),
 (3, 'C', 'Level 1', 'Breathe and loosen.', 'Move slowly and breathe through your nose. Notice which spots feel tight.'),
 (4, 'R', 'optional stretch', 'Rest on purpose.', 'Look at your week ahead and write down the time you will move on each training day.'),
 (5, 'B', 'no-jump version', 'Choose your version.', 'Use the easier version of every move today, then rate your effort from 0 to 10.'),
 (6, 'A', 'Level 1', 'Same session, smoother.', 'Repeat Day 1. Notice one thing that already feels easier.'),
 (7, 'R', 'review', 'Review Week 1.', 'Read your tracker. Keep Level 1 or nudge one dial for Week 2.'),
]
W2 = [
 (8, 'A', 'Level 1 or 2', 'Anchor it to a cue.', 'Move right after something you already do daily, such as your morning coffee or the school run.'),
 (9, 'B', 'Level 1 or 2', 'Turn the music up.', 'Make a 20-minute playlist of songs you love. One song per block makes the time fly.'),
 (10, 'D', '20 min', 'Walk in the light.', 'Get outside in daylight if you can, or take an evening walk to see the lights, wearing reflective gear.'),
 (11, 'C', 'Level 1 or 2', 'Desk-day reset.', 'Long day sitting or shopping? Spend extra time on the lunge and reach and the open book.'),
 (12, 'A', 'try Level 2', 'Nudge one dial.', 'Change just one thing: longer work blocks, slower lowering, or a harder version of one move.'),
 (13, 'E', '10 + 10', 'Rehearse the busy day.', 'Practice the split now, so it is easy to use on a hectic day later.'),
 (14, 'R', 'review', 'Review Week 2.', 'Fill in the weekly check-in and the holiday planner page for the week ahead.'),
]
W3 = [
 (15, 'B', 'quiet version', 'Pack your plan.', 'Choose your travel or hosting sessions now. Pack shoes and a pair of socks you can move in.'),
 (16, 'E', 'or just 10', 'Busy-day minimum.', 'Do the morning ten. If the walk happens too, wonderful. Ten minutes still gets a tick.'),
 (17, 'D', 'with company', 'Make it social.', 'Invite family or friends for a walk after a meal. Conversation is the talk test.'),
 (18, 'R', 'rest', 'Rest without guilt.', 'Enjoy the day. Sleep in if you can. Rest is part of the plan.'),
 (19, 'C', 'travel reset', 'Unwind the stiffness.', 'After a long drive, flight or day on your feet, focus on hips, back and calves.'),
 (20, 'A', 'quiet room', 'Guest-room strength.', 'No jumping and no equipment: bed-edge squats, desk push-ups and a towel for floor moves.'),
 (21, 'R', 'review', 'How do you feel?', 'Rate your energy and mood for the week. Notice what helped on the busiest days.'),
]
W4 = [
 (22, 'A', 'your level', 'Back to your rhythm.', 'Return to your usual time and place. It may feel easy again; that is a good sign.'),
 (23, 'B', 'your level', 'Add one round.', 'If you feel good, add an extra minute or two of your favorite move. Optional.'),
 (24, 'D', '20 min', 'Notice the season.', 'Leave your phone in your pocket for five minutes. Look, listen and breathe.'),
 (25, 'C', 'calm', 'Breath and posture.', 'Finish with one minute of slow breathing, breathing out longer than you breathe in.'),
 (26, 'R', 'rest', 'Rest and recover.', 'Gentle stroll or stretches only if you feel like it.'),
 (27, 'A', 'your level', 'Count your reps.', 'Count your chair squats in one work block and write the number down for next month.'),
 (28, 'E', 'or B', 'Your flexible day.', 'Busy? Use the split. More time? Do Session B in full.'),
 (29, 'D', '20 min', 'Walk and plan.', 'Think about which sessions you enjoyed most and when they fit best in a normal week.'),
 (30, 'C', 'gentle', 'Slow down.', 'Take your time with every stretch. Notice how your body feels compared with Day 3.'),
 (31, '*', 'your favorite', 'Celebrate.', 'Choose the session you liked best. Then fill in your reflection page.'),
]
page(week_page(1, 'Find your twenty', [('A B C D', 'sessions'), ('2', 'rest days'), ('Level 1', 'suggested')],
  'This week is about learning the moves and discovering that twenty minutes really is enough. Go gently: you are building a habit, not testing yourself.',
  W1, 'Shaded rows are rest days. Swap days around to fit your week; aim for two strength sessions (A) in every week of the plan.'),
  toc='Week 1 · Days 1–7: Find your twenty', part='Part 3 · The December plan')
page(week_page(2, 'Build the habit', [('A B C D E', 'sessions'), ('1', 'rest day'), ('Level 1 → 2', 'when ready')],
  'Now we make movement part of your day. The biggest win this week is choosing a reliable time and place, and practicing the busy-day split.',
  W2, 'Only move up to Level 2 if Level 1 has felt like a 4 or less. Staying at Level 1 for the whole month is completely fine.'),
  toc='Week 2 · Days 8–14: Build the habit', part='Part 3 · The December plan')
page(week_page(3, 'The holiday week', [('Flexible', 'sessions'), ('2', 'rest days'), ('Any level', 'go by feel')],
  'This is the week the plan bends rather than breaks. Use the travel and party-week options freely. Ten minutes on a full day is a real success.',
  W3, 'Starting on December 9? This week falls on December 23 to 29. Move the rest days onto your busiest days, wherever they land.'),
  toc='Week 3 · Days 15–21: The holiday week', part='Part 3 · The December plan')
page(week_page(4, 'Finish strong, gently', [('All five', 'sessions'), ('1+', 'rest day, more if needed'), ('Your level', 'by feel')],
  '',
  W4, 'This last stretch is about returning to your rhythm and choosing the habits to carry into the new year. Tired from the season? Add rest days or use Session C more often.', tight=True),
  toc='Week 4 · Days 22–31: Finish strong', part='Part 3 · The December plan')

page('''<div class="kick">Part 3 · The December plan</div><h2>Energy, mood and rest in winter</h2>
  <p class="lead">Short days, late nights and full calendars can leave anyone feeling flat. Movement is one of the simplest tools you have to
  feel a little brighter, and it works best alongside rest.</p>
  <h3 style="margin-top:4px">Move for your mood</h3>
  <p>Many people notice they feel calmer and more upbeat after even a short session, and regular activity is linked with better mood and
  sleep in public health guidance. On low days, lower the bar: a ten-minute walk outside in daylight still counts.</p>
  <div class="two">
   <div class="sandbox"><h3 style="margin-top:0">Seasonal energy boosters</h3><ul class="ticks">
    <li>Move in the morning or at lunch to catch daylight</li><li>Take a walk after your biggest meal of the day</li>
    <li>Stand up and stretch once an hour during long sitting</li><li>Put on music for chores and wrapping</li>
    <li>Move with someone you love: a walk, a dance, a snowball fight</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">Protect your sleep</h3><ul class="ticks">
    <li>Keep hard sessions earlier in the day if they make you restless at night</li><li>Use Session C as part of a wind-down routine</li>
    <li>Aim for a regular wake time, even after late nights</li><li>Short on sleep? Choose a gentle session or rest</li></ul></div>
  </div>
  <h3>Rest days are training days</h3>
  <p>Your body gets stronger between sessions, not only during them. Rest days help prevent the aches and fatigue that make people quit.
  If you like to move on rest days, keep it easy enough to chat and sing at the same time.</p>
  <h3>When the season feels heavy</h3>
  <p>December can bring grief, loneliness or stress alongside the celebrations. Movement can help you feel a little better, but it is not a
  substitute for support. If low mood lasts more than two weeks, or you are struggling to cope, please talk to your doctor or someone you trust.
  In the United States you can call or text <b>988</b> any time to reach the 988 Suicide &amp; Crisis Lifeline.</p>
  <div class="note"><p><b>Be kind to yourself.</b> A missed day, a big dinner or a lazy morning does not undo anything. The next session is
  always the right place to start.</p></div>''', toc='Energy, mood and rest in winter', part='Part 3 · The December plan')

# ---------------------------------------------------------------- part 4: trackers
cells, d = '', 1
weeks = [[None, None, 1, 2, 3, 4, 5], [6, 7, 8, 9, 10, 11, 12], [13, 14, 15, 16, 17, 18, 19], [20, 21, 22, 23, 24, 25, 26], [27, 28, 29, 30, 31, None, None]]
notes = {21: 'Shortest day', 31: "New Year's Eve"}
for w in weeks:
    cells += '<tr>' + ''.join('<td class="x"></td>' if x is None else
                              f'<td>{x}{"<small>" + notes[x] + "</small>" if x in notes else ""}<span class="bx"></span></td>' for x in w) + '</tr>'
page(f'''<div class="kick">Part 4 · Trackers</div><h2 style="margin-bottom:8px">My December calendar</h2>
  <p style="font-size:12px;margin-bottom:4px">Write the session letter for each day (A, B, C, D, E or R for rest), add your own celebrations and travel days,
  and tick the box when you have moved. Stick it on the fridge.</p>
  <table class="cal"><tr><th>Sun</th><th>Mon</th><th>Tue</th><th>Wed</th><th>Thu</th><th>Fri</th><th>Sat</th></tr>{cells}</table>
  <div class="two" style="margin-top:14px">
   <div><p style="font-size:12px;margin-bottom:2px"><b>My usual session time</b></p><div class="lines"><div></div></div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>My Day 1 date</b></p><div class="lines"><div></div></div></div>
  </div>
  <p class="small" style="margin-top:10px">December 2026. Shaded cells fall outside the month. Continuing into January? Keep going in the daily tracker.</p>''',
  toc='My December calendar', part='Part 4 · Trackers')

logrows = ''.join(f'<tr><td style="color:var(--ink)">{d}</td>' + '<td></td>' * 7 + '</tr>' for d in range(1, 32))
page(f'''<div class="kick">Part 4 · Trackers</div><h2 style="margin-bottom:6px">Daily movement tracker</h2>
  <p style="font-size:11.3px;margin-bottom:6px">One row each day. Energy and mood: 1 (low) to 5 (high). Effort: 0 to 10. Level: 1, 2 or 3.</p>
  <table class="log"><tr><th style="width:5%">Day</th><th style="width:9%">Date</th><th style="width:9%">Session</th><th style="width:8%">Minutes</th><th style="width:7%">Level</th>
   <th style="width:9%">Effort</th><th style="width:14%">Energy / mood</th><th>Notes: how I felt, what helped</th></tr>{logrows}</table>''',
  toc='Daily movement tracker (31 days)', part='Part 4 · Trackers')

circ = ''.join(f'<span>{i}</span>' for i in range(1, 6))
rows = ''.join(f'<tr><td>{q}</td>' + f'<td>{circ}</td>' * 5 + '</tr>' for q in ['Energy', 'Mood', 'Sleep quality', 'Stress (5 = very calm)', 'Enjoying the season'])
page(f'''<div class="kick">Part 4 · Trackers</div><h2>Weekly check-in</h2>
  <p style="font-size:12.4px">At the end of each week, circle a number for each area: 1 is low, 5 is high. "Before" is your starting point. Look for trends rather than single days.</p>
  <table class="scale"><tr><th>Area</th><th>Before</th><th>Week 1</th><th>Week 2</th><th>Week 3</th><th>Week 4</th></tr>{rows}</table>
  <h3>Sessions completed</h3>
  <table class="scale"><tr><th>Week</th><th>Week 1</th><th>Week 2</th><th>Week 3</th><th>Week 4</th><th>Total</th></tr>
   <tr><td>Sessions done</td><td>___ / 5</td><td>___ / 6</td><td>___ / 5</td><td>___ / 9</td><td>___</td></tr>
   <tr><td>Strength days (A or E)</td><td>___ / 2</td><td>___ / 2</td><td>___ / 2</td><td>___ / 2</td><td>___</td></tr></table>
  <h3>Reflection</h3>
  <div class="two">
   <div><p style="font-size:12px;margin-bottom:2px"><b>What helped me show up?</b></p><div class="lines">''' + '<div></div>' * 4 + '''</div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>What got in the way?</b></p><div class="lines">''' + '<div></div>' * 4 + '''</div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>My favorite session, and why</b></p><div class="lines">''' + '<div></div>' * 4 + '''</div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>What I'll keep doing in January</b></p><div class="lines">''' + '<div></div>' * 4 + '''</div></div>
  </div>''', toc='Weekly check-in and reflection', part='Part 4 · Trackers')

prow = ''.join(f'<tr><td style="color:var(--ink)">{x}</td><td></td><td></td><td></td></tr>' for x in ['Travel day', 'Hosting day', 'Party or event', 'Party or event', 'Work deadline', 'Other'])
page(f'''<div class="kick">Part 4 · Trackers</div><h2>My holiday-season planner</h2>
  <p class="lead">Ten minutes of planning now saves a lot of "I'll start again in January" later. Fill this in before Week 3.</p>
  <h3 style="margin-top:4px">My busiest days</h3>
  <table class="mp"><tr><th style="width:22%">What</th><th style="width:18%">Date</th><th>My plan for moving that day</th><th style="width:28%">Backup (10 minutes)</th></tr>{prow}</table>
  <div class="two" style="margin-top:14px">
   <div class="sandbox"><h3 style="margin-top:0">My travel kit</h3><ul class="chk">
    <li>Shoes I can move in</li><li>Comfortable clothes and socks</li><li>Water bottle</li><li>This book or a photo of my sessions</li><li>Headphones and my playlist</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">My support</h3>
    <p style="font-size:12px;margin-bottom:2px"><b>Someone who will move with me</b></p><div class="lines"><div></div></div>
    <p style="font-size:12px;margin:10px 0 2px"><b>My reward for finishing the month</b> (not food, just fun)</p><div class="lines"><div></div></div>
    <p style="font-size:12px;margin:10px 0 2px"><b>My go-to 10-minute session</b></p><div class="lines"><div></div></div></div>
  </div>''', toc='My holiday-season planner', part='Part 4 · Trackers')

page('''<div class="kick">Sources</div><h2>Where this guidance comes from</h2>
  <p class="lead">I checked the guidance in this book against these public health sources. <b>Facts checked December 3, 2026.</b></p>
  <ol class="dots src" style="padding-left:20px">
   <li><b>U.S. Department of Health and Human Services. <i>Physical Activity Guidelines for Americans</i>, 2nd edition (2018).</b>
    Adults: at least 150 minutes of moderate activity a week (or 75 vigorous) plus muscle-strengthening on 2 or more days; any amount of activity
    has benefits; activity no longer needs to come in 10-minute bouts. Still the current edition as of this date; HHS has announced a supplement on
    step counts and muscle-strengthening for 2027.<span>odphp.health.gov/our-work/nutrition-physical-activity/physical-activity-guidelines</span></li>
   <li><b>Centers for Disease Control and Prevention. "Adult Activity: An Overview."</b> 150 minutes a week of moderate activity, such as 30 minutes on
    5 days, and muscle-strengthening on at least 2 days working all major muscle groups.<span>cdc.gov/physical-activity-basics/guidelines/adults.html</span></li>
   <li><b>Centers for Disease Control and Prevention. "How to Measure Physical Activity Intensity."</b> The talk test (moderate: can talk, not sing;
    vigorous: only a few words) and the 0 to 10 effort scale (5 to 6 moderate, 7 to 8 vigorous).<span>cdc.gov/physical-activity-basics/measuring</span></li>
   <li><b>World Health Organization. <i>WHO guidelines on physical activity and sedentary behaviour</i> (2020).</b> 150 to 300 minutes of moderate
    activity a week, muscle-strengthening on 2 or more days, and "every move counts."<span>who.int/news/item/25-11-2020-every-move-counts-towards-better-health-says-who</span></li>
   <li><b>Mayo Clinic. "Exercising outdoors in winter" and "Exercise safety in cold weather."</b> Layering, checking wind chill, staying dry,
    hydration, and the warning signs of frostbite and hypothermia.<span>sportsmedicine.mayoclinic.org/news/exercising-outdoors-in-winter</span></li>
   <li><b>American Heart Association. "Snow shoveling can be hazardous to your heart."</b> Strain of shoveling in cold air, who should avoid it,
    safer habits and warning signs.<span>newsroom.heart.org/news/snow-shoveling-can-be-hazardous-to-your-heart</span></li>
   <li><b>988 Suicide &amp; Crisis Lifeline.</b> Free, confidential support in the United States by call or text, 24 hours a day.<span>988lifeline.org</span></li>
  </ol>
  <div class="note"><p><b>About the sessions:</b> the specific workouts, moves and the 31-day schedule are Zuri's own general fitness suggestions,
  designed around the guidance above. They are not individual exercise prescriptions. If your doctor or another healthcare
  professional has given you different advice, follow theirs.</p></div>''', toc='Sources', part='Closing')

# ---------------------------------------------------------------- closing
page('''<div class="kick">A closing note</div><h2>Twenty minutes, a whole season</h2>
  <p class="lead">If you have reached this page, you kept moving through the busiest, darkest, most delicious weeks of the year. However many
  boxes you ticked, that is something to be proud of.</p>
  <p>Maybe you discovered that a morning strength session sets you up for the whole day. Maybe the after-dinner walk became a family tradition.
  Maybe you learned that ten minutes on a hectic day is so much better than nothing. Keep whatever served you. You do not need a dramatic
  New Year's resolution; you already have a habit.</p>
  <p>This book is the first in my weekly series, so there is more to come. Until then, keep your shoes by the door and your playlist ready,
  and keep moving, twenty minutes at a time.</p>
  <div class="quote" style="margin-top:44px">"You don't have to do it all.<br>You just have to keep showing up for yourself."<span>Zuri</span></div>
  <div class="legal"><b>Important information.</b> This book provides general fitness and wellness education only. It is not medical advice and
  is not a substitute for diagnosis, treatment or advice from a qualified healthcare professional. Consult your doctor before starting any new
  exercise program, especially if you have a health condition, take medication, are pregnant or have been inactive, and follow their guidance over
  anything in this book. Stop exercising and seek medical help if you feel pain, dizziness, chest discomfort or shortness of breath. You exercise
  at your own risk. No particular results are promised or implied; individual responses vary.<br><br>
  Zuri Vale is an AI-generated digital creator; she and her story are fictional. © 2026 App Planet USA. All rights reserved. For personal use
  only; please do not copy, share or resell.</div>''')

# ---------------------------------------------------------------- toc
parts, rows = None, ''
for part, label, n in TOC:
    if part != parts:
        rows += f'<tr class="part"><td colspan="2">{part}</td></tr>'; parts = part
    rows += f'<tr><td>{label}</td><td class="n">{n}</td></tr>'
rows += f'<tr><td>Twenty minutes, a whole season</td><td class="n">{len(P)}</td></tr>'
toc_html = f'''<div class="kick">Inside this book</div><h2>Contents</h2><table class="toc">{rows}</table>'''
P = [(c, toc_html if b == '__TOC__' else b) for c, b in P]

def smart(html):  # curly quotes in text nodes only (tags, attributes, CSS and the data URI are left alone)
    parts = re.split(r'(<[^>]+>)', html)
    for k, t in enumerate(parts):
        if t.startswith('<') or ('"' not in t and "'" not in t): continue
        t = re.sub(r'(^|[\s(\[])"', '\\1\u201c', t)
        parts[k] = t.replace('"', '\u201d').replace("'", '\u2019')
    return ''.join(parts)
P = [(c, b if c == 'cover' else smart(b)) for c, b in P]
out = []
for i, (cls, body) in enumerate(P, 1):
    folio = '' if cls == 'cover' else f'<div class="folio"><span>{TITLE} · {AILABEL}</span><span>{i}</span></div>'
    out.append(f'<section class="page {cls}">{body}{folio}</section>')
css = open(os.path.join(D, 'style.css')).read()
open(os.path.join(D, 'plan.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>{"".join(out)}</body></html>')
print('pages', len(P))
