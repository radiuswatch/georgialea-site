#!/usr/bin/env python3
"""Zuri Vale: OMAD, The One Meal A Day Reset (gradual 30-day plan) -> plan.html, then render.cjs -> PDF.
One <section class="page"> per US Letter page. cover.jpg (same folder) is embedded full-bleed on the cover."""
import base64, os
D = os.path.dirname(os.path.abspath(__file__))
photo = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(D, 'cover.jpg'), 'rb').read()).decode()
TITLE = 'OMAD: The One Meal A Day Reset'

P = []      # page html (without folio)
TOC = []    # (part, label, page_no)
def page(body, toc=None, part=None, cls=''):
    P.append((cls, body))
    if toc: TOC.append((part, toc, len(P)))
def pno(label):
    return next(n for _, l, n in TOC if l == label)

# ---------------------------------------------------------------- cover
page(f'''<img src="{photo}" alt=""><div class="cv">
  <div class="kick">Zuri Vale presents</div>
  <h1>OMAD<br><em>The One Meal A Day Reset</em></h1>
  <p class="sub">A gentle 1-to-30-day plan for a calmer, more mindful way to eat</p>
  <div class="chips"><span>30 days, step by step</span><span>One real meal, every day</span><span>Safety first</span></div></div>
  <div class="aifoot">Zuri Vale is an AI-generated digital creator. Not medical advice. Talk to your doctor first.</div>''', cls='cover')

# ---------------------------------------------------------------- welcome
page('''<div class="kick">Welcome</div><h2>Hi, I'm Zuri.</h2>
  <p class="lead">Most of my work is about movement: twenty honest minutes a day, done often enough that it becomes part of who you are.
  This book is about the other half of that rhythm: <b>when</b> and <b>how</b> we eat.</p>
  <p>Many of us eat from the moment we wake until the moment we sleep, often without noticing. A coffee and a pastry on the way out, a
  handful of something at the desk, a late snack in front of a screen. None of that is wrong, but it can leave food feeling like background
  noise. Time-restricted eating is one way to turn the volume down: you choose a window in which you eat, and outside it you let your body
  rest from digesting.</p>
  <p>OMAD, short for <b>One Meal A Day</b>, is the most compact version of that idea. You eat one complete, generous, nourishing meal each
  day. It is not a fast from food. It is not a diet of deprivation. And it is not for everyone, which is why this book spends as much time
  on who should <i>not</i> try it, and on when to step back, as it does on the plan itself.</p>
  <div class="pull">This is not a 30-day fast. You eat every single day of this plan. The only thing that changes, slowly, is the size of your eating window.</div>
  <h3>How to use this book</h3>
  <ul class="ticks">
   <li><b>Read the safety page before anything else</b>, then talk to your doctor. Bring the question list on the worksheets pages.</li>
   <li><b>Read Parts 1 and 2</b> so you understand what you are doing and how to build a meal that can carry a whole day.</li>
   <li><b>Follow the plan one day at a time.</b> Each day has an eating window, one focus and a short check-in.</li>
   <li><b>Use the worksheets.</b> The log and check-ins are how you notice what your body is telling you.</li>
   <li><b>Treat every stage as a valid place to stop.</b> If 14:10 or 16:8 suits you better than OMAD, that is a good outcome, not a failure.</li>
  </ul>
  <div class="grid3"><div class="box"><b>30</b><span>days, in small and reversible steps</span></div>
  <div class="box"><b>1</b><span>complete, nourishing meal at the heart of every day</span></div>
  <div class="box"><b>0</b><span>pressure to reach the end: every stage counts</span></div></div>
  <p class="sig">With care, Zuri</p>''')

page('__TOC__')  # placeholder, filled at the end

# ---------------------------------------------------------------- safety
page('''<div class="kick">Before you begin</div><h2>Read this first</h2>
  <p class="lead">Changing how often you eat affects blood sugar, hydration, medication timing, sleep and mood. For most healthy adults a
  gradual approach is manageable, but for some people it is not safe. Please read this page in full.</p>
  <div class="warnbox"><h3>Talk to your doctor before you start</h3>
  <p style="font-size:12.4px;margin-bottom:6px">Share this plan with a doctor or other qualified healthcare professional and ask whether it is appropriate for you.
  <b>Do not follow this plan</b> if any of the following apply:</p>
  <ul class="dots">
   <li>You are under 18 years old.</li>
   <li>You are pregnant, trying to become pregnant, or breastfeeding.</li>
   <li>You have, or have ever had, an eating disorder or a difficult relationship with food.</li>
   <li>You have diabetes, or take medication that lowers blood sugar (including insulin) or medication for blood pressure.</li>
   <li>You take any medication that must be taken with food or at fixed times through the day, unless your doctor has adjusted it.</li>
   <li>You are underweight, have recently lost weight without trying, or have been told you are malnourished.</li>
   <li>You have kidney disease, a heart condition, or any other condition for which a doctor has advised against fasting.</li>
   <li>You have been advised against fasting or restricted eating for any other reason.</li>
  </ul></div>
  <div class="two">
   <div class="warnbox" style="margin:0"><h3>Stop and get help</h3>
    <p style="font-size:12px;margin-bottom:6px">Stop fasting, eat something, and contact a doctor if you experience:</p>
    <ul class="dots"><li>Dizziness, light-headedness or fainting</li><li>Chest pain, a racing or irregular heartbeat</li>
    <li>Confusion, shakiness or unusual weakness</li><li>Obsessive thoughts about food, guilt about eating, or eating that feels out of control</li></ul>
    <p style="font-size:11.5px;margin:0">For chest pain, fainting or confusion, call your local emergency number.</p></div>
   <div class="sandbox"><h3 style="margin-top:0">Hydration and electrolytes</h3>
    <p>Much of our daily water comes from food, so eating less often can mean drinking less without noticing. Keep water nearby through your
    fasting window and drink to thirst; pale-yellow urine is a reasonable everyday guide.</p>
    <p>Headaches and light-headedness early on can be linked to fluid and salt balance. Include normally seasoned foods, vegetables, beans,
    dairy or fortified alternatives, and potassium-rich foods in your meal. <b>Ask your doctor before using electrolyte supplements</b>,
    especially if you have been told to limit salt or have kidney or heart concerns.</p></div>
  </div>''', toc='Read this first: safety', part='Getting started')

# ---------------------------------------------------------------- part 1: understanding
page('''<div class="kick">Part 1 · Understanding fasting</div><h2>What time-restricted eating is</h2>
  <p class="lead">Time-restricted eating means eating all of your food within a set window of hours each day and taking only water and other
  zero-calorie drinks outside it. The schedules are usually written as two numbers: hours of fasting, then hours of eating.</p>
  <div class="ladder">
   <div style="height:62px"><b>12:12</b><span>12 h fast<br>12 h eating</span></div>
   <div style="height:72px"><b>14:10</b><span>14 h fast<br>10 h eating</span></div>
   <div style="height:82px"><b>16:8</b><span>16 h fast<br>8 h eating</span></div>
   <div style="height:92px"><b>18:6</b><span>18 h fast<br>6 h eating</span></div>
   <div style="height:102px"><b>20:4</b><span>20 h fast<br>4 h eating</span></div>
   <div class="on" style="height:112px"><b>OMAD</b><span>one meal<br>about 1–2 h</span></div>
  </div>
  <table class="tbl" style="margin-top:14px"><tr><th>Schedule</th><th>Example window</th><th>What it usually looks like</th></tr>
   <tr><td><b>12:12</b></td><td>7 am – 7 pm</td><td>Three regular meals and no late-evening eating. Many people already live close to this.</td></tr>
   <tr><td><b>14:10</b></td><td>9 am – 7 pm</td><td>A slightly later breakfast and a fixed kitchen closing time.</td></tr>
   <tr><td><b>16:8</b></td><td>11 am – 7 pm</td><td>Two meals, sometimes with a snack between them. The most widely studied pattern.</td></tr>
   <tr><td><b>18:6</b></td><td>12 pm – 6 pm</td><td>Two meals closer together; the second is usually the main meal.</td></tr>
   <tr><td><b>20:4</b></td><td>2 pm – 6 pm</td><td>A small meal followed by a main meal a few hours later.</td></tr>
   <tr class="hl"><td><b>OMAD</b></td><td>e.g. 5 – 6:30 pm</td><td>One complete meal, eaten calmly, that provides the whole day's nourishment.</td></tr>
  </table>
  <p class="small" style="margin-top:8px">Times are examples only. Choose a window that suits your work, family and sleep. Many people find an
  earlier window easier to sleep on than one that ends just before bed.</p>
  <h3>Three ideas that make it work</h3>
  <ul class="ticks">
   <li><b>Consistency matters more than length.</b> A window you can keep calmly is worth more than a longer fast you dread.</li>
   <li><b>What you eat still matters.</b> A shorter window does not make up for meals that lack protein, fiber and enough energy.</li>
   <li><b>It is a tool, not a test.</b> You can widen the window on any day, for any reason, without "starting over."</li>
  </ul>''', toc='What time-restricted eating is', part='Part 1 · Understanding fasting')

page('''<div class="kick">Part 1 · Understanding fasting</div><h2>What happens in your body</h2>
  <p class="lead">Your body moves between a "fed" state and a "fasted" state every day, including overnight while you sleep.
  Time-restricted eating simply lengthens the part of the day spent in the fasted state.</p>
  <div class="two stretch">
   <div class="card"><h3>After you eat</h3><p>Food is digested and absorbed over several hours. Blood sugar rises, and the hormone insulin
   helps move that sugar into cells to be used or stored, partly as glycogen in the liver and muscles. The body is in "storage mode."</p></div>
   <div class="card"><h3>As the hours pass</h3><p>Once a meal has been absorbed, insulin levels fall. The body draws on its stored glycogen to
   keep blood sugar steady and gradually relies more on other stored energy, including fat. This is an ordinary daily rhythm, not a special state.</p></div>
   <div class="card"><h3>Longer gaps</h3><p>After roughly half a day or more without food, the liver begins producing small amounts of
   ketones, an alternative fuel that the brain and muscles can use. Researchers sometimes call this shift between fuels "metabolic switching."</p></div>
   <div class="card"><h3>Hunger follows habit</h3><p>Hunger is shaped partly by routine: the body learns to expect food at familiar times.
   This is why the first days of a new schedule often feel hardest, and why hunger tends to rise and fall in waves rather than climbing steadily.</p></div>
  </div>
  <h3>A word about popular claims</h3>
  <p>You may read that fasting "resets" metabolism, triggers deep cellular cleaning (autophagy) or reverses aging. Some of these ideas come
  from interesting laboratory and animal research, but much less is known about what happens in people following everyday schedules like
  16:8 or OMAD. It is honest to say the processes exist; it is not honest to promise that a particular schedule will produce a particular
  benefit for you.</p>
  <p>Individual responses also vary. Age, sex, sleep, stress, activity level, medications and health conditions all change how a person
  feels on a given schedule. Some people notice that hunger and energy vary across the menstrual cycle; using a wider window on those days is
  entirely reasonable.</p>
  <div class="note"><p><b>The short version:</b> fasting for part of the day is a normal human rhythm. Lengthening that period is a choice some
  people find helpful, and others do not. Neither response is a sign of willpower or of failure.</p></div>''',
  toc='What happens in your body', part='Part 1 · Understanding fasting')

page('''<div class="kick">Part 1 · Understanding fasting</div><h2>What the research does and doesn't show</h2>
  <p class="lead">Interest in time-restricted eating has grown quickly, and research on it is still evolving. Here is a balanced summary of where
  things stand, written for everyday readers.</p>
  <div class="two stretch">
   <div class="sandbox"><h3 style="margin-top:0">What studies suggest</h3>
    <ul class="dots"><li>Many people find a defined eating window a simple structure that reduces evening snacking and mindless eating.</li>
    <li>Some short-term trials have reported modest changes in certain markers, such as blood sugar or blood pressure, in some participants.</li>
    <li>When researchers compare time-restricted eating with other ways of eating that provide a similar amount of food, the differences
    are often small. Much of the effect may come from the structure and the overall quality of the diet.</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">What remains uncertain</h3>
    <ul class="dots"><li>Most studies are short, involve relatively small groups, and use windows of 6 to 10 hours rather than one meal.</li>
    <li>Long-term effects of very short eating windows, including OMAD, are not well understood. Some observational findings have raised
    questions that have not yet been settled.</li>
    <li>Results in one group of people may not apply to others, especially older adults, people with health conditions, or athletes.</li></ul></div>
  </div>
  <h3>Why this plan is cautious</h3>
  <p>Because the evidence for one meal a day is limited, this book does not present OMAD as the goal everyone should reach. The plan moves in
  small steps so that you can notice how each stage affects your energy, sleep, mood and relationship with food, and stop at the stage that
  works best for you. Many people will settle comfortably at 14:10 or 16:8.</p>
  <h3>Why it isn't for everyone</h3>
  <p>Eating less often can make it harder to get enough protein, fiber, vitamins and minerals, especially for older adults trying to maintain
  muscle, people with high energy needs, and anyone with a medical condition. Long gaps can affect blood sugar and medication timing. And for
  people with a history of disordered eating, rules about when food is "allowed" can be harmful. These are serious reasons, not footnotes;
  please revisit the safety page if any of them apply to you.</p>
  <div class="note"><p><b>Reading tip:</b> be wary of any source, including social media, that promises specific results from fasting. Good
  information acknowledges uncertainty, explains trade-offs and encourages you to involve your doctor.</p></div>''',
  toc="What the research does and doesn't show", part='Part 1 · Understanding fasting')

# ---------------------------------------------------------------- part 2: the plate
plate_svg = '''<svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="98" fill="#efe3cc"/><circle cx="100" cy="100" r="86" fill="#fff"/>
  <path d="M100 100 L100 18 A82 82 0 0 1 100 182 Z" fill="#7cc4a4"/>
  <path d="M100 100 L100 182 A82 82 0 0 1 22 75 Z" fill="#0f7a7c"/>
  <path d="M100 100 L22 75 A82 82 0 0 1 100 18 Z" fill="#e2b66c"/>
  <circle cx="100" cy="100" r="15" fill="#f3dfb8" stroke="#fff" stroke-width="3"/>
  <text x="146" y="128" font-family="Inter" font-weight="700" font-size="11" fill="#123a40" text-anchor="middle">Vegetables</text>
  <text x="62" y="146" font-family="Inter" font-weight="700" font-size="11" fill="#fff" text-anchor="middle">Protein</text>
  <text x="66" y="66" font-family="Inter" font-weight="700" font-size="10" fill="#123a40" text-anchor="middle">Fiber-rich</text>
  <text x="66" y="78" font-family="Inter" font-weight="700" font-size="10" fill="#123a40" text-anchor="middle">carbs</text>
  <text x="100" y="103" font-family="Inter" font-weight="700" font-size="8" fill="#123a40" text-anchor="middle">Fats</text></svg>'''
page(f'''<div class="kick">Part 2 · The OMAD plate</div><h2>Building one complete meal</h2>
  <p class="lead">When one meal has to carry the whole day, it needs to be complete and generous. Think of it as a full dinner plate, plus
  sides, rather than a light lunch.</p>
  <div class="plate">{plate_svg}
   <div class="legend">
    <div><i style="background:#7cc4a4"></i><p><b>Vegetables, about half the plate.</b> Mix colors: leafy greens, roasted roots, peppers,
    tomatoes, broccoli, mushrooms. Add a side salad or soup.</p></div>
    <div><i style="background:#0f7a7c"></i><p><b>Protein, a generous portion.</b> Fish, chicken, eggs, tofu, tempeh, beans, lentils, Greek
    yogurt. In one meal you need more than a single palm-sized serving.</p></div>
    <div><i style="background:#e2b66c"></i><p><b>Fiber-rich carbohydrates.</b> Brown rice, quinoa, potatoes with skin, whole-grain bread or
    pasta, oats, fruit. They provide steady energy and help the meal last.</p></div>
    <div><i style="background:#f3dfb8"></i><p><b>Healthy fats.</b> Olive oil, avocado, nuts, seeds, oily fish. A little goes a long way and
    makes the meal more satisfying.</p></div>
   </div></div>
  <h3>Enough is part of the plan</h3>
  <p>OMAD is not meant to reduce your food to almost nothing. Your one meal should provide roughly the energy and nutrients you would
  otherwise have eaten across the day. For many adults that is a large meal, often with a second course or dessert such as fruit and
  yogurt. If you regularly finish your meal hungry, feel cold or tired, or your sleep worsens, you are probably not eating enough, and a
  wider window may suit you better.</p>
  <div class="two">
   <div class="sandbox"><h3 style="margin-top:0">A simple checklist</h3><ul class="ticks">
    <li>Two or more colors of vegetables</li><li>A protein you enjoy, in a generous portion</li><li>A fiber-rich carbohydrate</li>
    <li>A source of healthy fat</li><li>A calcium source (dairy or fortified alternative, leafy greens, tofu)</li><li>Water with the meal</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">If you have special needs</h3>
    <p>Older adults, very active people, vegetarians and vegans, and anyone with a medical diet may find it difficult to meet their needs in
    one meal. A registered dietitian can help you plan, and a two-meal schedule may be the better fit.</p></div>
  </div>''', toc='Building one complete meal', part='Part 2 · The OMAD plate')

page('''<div class="kick">Part 2 · The OMAD plate</div><h2>Sample meals</h2>
  <p class="lead">These are examples to show balance and size, not prescriptions. Adjust portions to your appetite and any guidance from your
  doctor or dietitian.</p>
  <table class="tbl"><tr><th style="width:26%">Meal</th><th>On the plate</th></tr>
   <tr><td><b>Salmon traybake</b></td><td>Baked salmon, roasted sweet potato wedges, broccoli and red onion with olive oil; a green salad with seeds; Greek yogurt with berries to finish.</td></tr>
   <tr><td><b>Chicken grain bowl</b></td><td>Sliced chicken, quinoa and brown rice, roasted peppers and zucchini, cucumber, hummus, a handful of nuts; an orange afterwards.</td></tr>
   <tr><td><b>Lentil &amp; vegetable stew</b></td><td>Red lentils, chickpeas, tomatoes, carrots and spinach with warming spices; whole-grain bread; a side of plain yogurt or a soy alternative.</td></tr>
   <tr><td><b>Tofu stir-fry</b></td><td>Firm tofu or tempeh, edamame, bok choy, mushrooms and snap peas with ginger and garlic; brown rice or noodles; sesame seeds; fruit.</td></tr>
   <tr><td><b>Breakfast-for-dinner</b></td><td>Three-egg omelet with spinach and feta, roasted potatoes, sliced tomato and avocado, whole-grain toast; a glass of milk or fortified plant milk.</td></tr>
   <tr><td><b>Bean chili</b></td><td>Turkey or extra beans with tomatoes, peppers and corn; topped with avocado and cheese or yogurt; a large side salad; a baked potato or rice.</td></tr>
  </table>
  <h3>Starters and second courses that help</h3>
  <p>One meal can feel like a lot of food to eat at once. Spreading it into courses over an hour or so is easier on digestion and helps you
  reach enough: a broth-based soup or salad to begin, the main plate, then fruit, yogurt, nuts or a small dessert you enjoy. Dessert is not
  off-limits; it is simply part of the same meal.</p>
  <h3>Practical tips</h3>
  <ul class="ticks">
   <li><b>Cook once, eat calmly.</b> Batch-cook grains, beans and roasted vegetables so your one meal never depends on willpower at 6 pm.</li>
   <li><b>Keep it familiar.</b> You do not need special foods. The meals your family already enjoys usually work with bigger vegetable and protein portions.</li>
   <li><b>Plan the week.</b> Use the meal planner in the worksheets to check that every meal covers all four parts of the plate.</li>
  </ul>''', toc='Sample meals', part='Part 2 · The OMAD plate')

page('''<div class="kick">Part 2 · The OMAD plate</div><h2>Drinks, and breaking a fast gently</h2>
  <div class="two stretch">
   <div class="sandbox"><h3 style="margin-top:0">In the fasting window</h3>
    <ul class="ticks"><li><b>Water</b>, still or sparkling, as your main drink</li><li><b>Plain tea</b>: black, green or herbal</li>
    <li><b>Black coffee</b>, in moderation</li><li>A slice of lemon or cucumber in water is fine</li></ul>
    <p><b>Leave for your meal:</b> juice, smoothies, milky coffees, sweetened drinks, "fasting" products with calories, and alcohol.</p>
    <p class="small">Caffeine on an empty stomach can cause jitters, heartburn or poor sleep. Keep it modest and avoid it late in the day.
    Some people choose zero-calorie sweetened drinks; plain options are simplest.</p></div>
   <div class="sandbox"><h3 style="margin-top:0">With your meal</h3>
    <ul class="ticks"><li>A glass of water before and with the meal</li><li>Milk or a fortified plant milk if you enjoy it, for calcium and protein</li>
    <li>If you drink alcohol, keep it small and never on an empty stomach</li></ul>
    <p>Because you are eating less often, it is easy to drink less overall. Check your log: if your water column is light, set reminders.</p></div>
  </div>
  <h3>Breaking your fast gently</h3>
  <p>The fasts in this plan are no longer than about a day, so you do not need special "refeeding" foods. What helps is pace and order.
  Going from long hunger to a very large, fast meal can leave you uncomfortable, sleepy or bloated.</p>
  <ol class="dots" style="padding-left:20px;margin:0 0 10px">
   <li style="font-size:12.6px;line-height:1.55;margin-bottom:4px"><b>Pause.</b> Sit down, drink a glass of water and take a few slow breaths.</li>
   <li style="font-size:12.6px;line-height:1.55;margin-bottom:4px"><b>Start soft.</b> Begin with soup, a salad, vegetables or a little protein rather than sweets or a large portion of bread.</li>
   <li style="font-size:12.6px;line-height:1.55;margin-bottom:4px"><b>Slow down.</b> Put your fork down between bites. Aim for the meal to take at least 20 to 30 minutes.</li>
   <li style="font-size:12.6px;line-height:1.55;margin-bottom:4px"><b>Check in halfway.</b> Ask yourself how hungry you still are, then continue until you are comfortably satisfied.</li>
   <li style="font-size:12.6px;line-height:1.55;margin-bottom:4px"><b>Finish fully.</b> Ending the meal still hungry makes the next fasting window harder. Add more protein or carbohydrate if you need it.</li>
  </ol>
  <div class="note"><p><b>Hunger vs. habit.</b> When hunger appears during the fasting window, drink water and give it ten minutes while you do
  something else. Habit hunger often passes. Real, persistent hunger, weakness or irritability is information: it is fine to eat, and it may
  mean your window is too short for you right now.</p></div>''', toc='Drinks, and breaking a fast gently', part='Part 2 · The OMAD plate')

# ---------------------------------------------------------------- part 3: the plan
page('''<div class="kick">Part 3 · The 30-day plan</div><h2>Your 30-day roadmap</h2>
  <p class="lead">The plan widens your fasting time by small steps over four weeks. Every stage includes real meals, and every stage is a
  valid place to stay.</p>
  <table class="tbl"><tr><th>Week</th><th>Days</th><th>Schedule</th><th>Meals in the window</th><th>Main aim</th></tr>
   <tr><td class="nw"><b>Week 1</b></td><td class="nw">1 – 7</td><td>12:12 → 13:11 → 14:10</td><td>Three meals, no late snacks</td><td>Close the kitchen in the evening; notice hunger.</td></tr>
   <tr><td class="nw"><b>Week 2</b></td><td class="nw">8 – 14</td><td>16:8</td><td>Two complete meals, optional snack</td><td>Build balanced meals; find a steady morning routine.</td></tr>
   <tr><td class="nw"><b>Week 3</b></td><td class="nw">15 – 21</td><td>18:6 → 20:4</td><td>Two meals, the second is main</td><td>Eat enough in less time; protect sleep.</td></tr>
   <tr class="hl"><td class="nw"><b>Week 4+</b></td><td class="nw">22 – 30</td><td>OMAD most days</td><td>One complete meal; two meals on flexible days</td><td>Calm, complete meals; listen and adjust.</td></tr>
  </table>
  <h3>How to read the daily pages</h3>
  <ul class="ticks">
   <li><b>Window:</b> the schedule for the day and an example time range. Shift the times to fit your life; keep the length.</li>
   <li><b>Focus:</b> one idea or small practice for the day. Read it in the morning.</li>
   <li><b>Check-in:</b> rate energy, hunger and mood from 1 (low) to 5 (high), then tick the box when the day is complete. Record more detail in the daily log.</li>
   <li><b>Flexible two-meal days</b> are shaded. From Week 4 onward you have at least one each week. They are part of the plan, not a break from it.</li>
  </ul>
  <div class="warnbox"><h3>The step-back rule</h3>
   <p style="font-size:12.4px;margin-bottom:6px"><b>Stop the plan and seek medical help</b> for any warning sign on the safety page: dizziness,
   fainting, chest pain, confusion, or obsessive thoughts about food.</p>
   <p style="font-size:12.4px;margin:0"><b>Step back one stage</b> and stay there for at least three to five days if, for two days in a row, you
   notice poor sleep, low energy, irritability, headaches, difficulty concentrating, or hunger that does not settle. You can stay at any
   stage for as long as you like. Moving forward is optional; listening is not.</p></div>''',
  toc='Your 30-day roadmap', part='Part 3 · The 30-day plan')

CI = '<td class="ci">Energy <i></i><br>Hunger <i></i><br>Mood <i></i></td><td class="ok"></td>'
def week_page(n, title, bar, lead, days, tip, tight=False):
    rows = ''
    for d, sched, times, head, text, flex in days:
        rows += (f'<tr class="{"flex" if flex else ""}"><td class="d">{d}</td><td class="w"><b>{sched}</b><span>{times}</span></td>'
                 f'<td class="f"><b>{head}</b>{text}</td>{CI}</tr>')
    bars = ''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in bar)
    return (f'''<div class="kick">Part 3 · Week {n}</div><h2>{title}</h2><div class="wkbar">{bars}</div>
      <p style="font-size:12.6px">{lead}</p>
      <table class="week{" tight" if tight else ""}"><tr><th>Day</th><th>Window</th><th>Focus for today</th><th>Check-in (1–5)</th><th>Done</th></tr>{rows}</table>
      <p class="small" style="margin-top:8px">{tip}</p>''')

W1 = [
 (1, '12:12', 'e.g. 7 am – 7 pm', 'Choose your closing time.', 'Pick a time when the kitchen closes each evening and write it down. Otherwise, eat as you normally would.', 0),
 (2, '12:12', 'e.g. 7 am – 7 pm', 'Water first.', 'Drink a glass of water when you wake and another before each meal. Note it in your log.', 0),
 (3, '12:12', 'e.g. 7 am – 7 pm', 'Notice hunger.', 'When hunger appears, rate it from 1 to 5 and note the time. You may see that it comes in waves.', 0),
 (4, '13:11', 'e.g. 8 am – 7 pm', 'Move breakfast one hour later.', 'Build your first meal around protein, such as eggs, yogurt or beans, to help it last.', 0),
 (5, '13:11', 'e.g. 8 am – 7 pm', 'Replace the late snack.', 'If evenings are hard, try herbal tea, a short walk, a shower or an earlier bedtime.', 0),
 (6, '14:10', 'e.g. 9 am – 7 pm', 'Practice the plate.', 'Use the OMAD plate guide for your main meal today, even though you are still eating several times.', 0),
 (7, '14:10', 'e.g. 9 am – 7 pm', 'Review your first week.', 'Read your log. What felt easy and what felt hard? Repeat 14:10 for another week if you need to.', 0),
]
W2 = [
 (8, '16:8', 'e.g. 11 am – 7 pm', 'Two satisfying meals.', 'Plan two complete meals rather than grazing. Add a small snack between them if you need one.', 0),
 (9, '16:8', 'e.g. 11 am – 7 pm', 'Build a calm morning.', 'Water, tea or black coffee, daylight and a short walk can make the morning feel full without food.', 0),
 (10, '16:8', 'e.g. 11 am – 7 pm', 'Hunger is not an emergency.', 'Wait ten minutes with water and a task. If real hunger stays, eat. Note which it was.', 0),
 (11, '16:8', 'e.g. 11 am – 7 pm', 'Protein and fiber check.', 'Does each meal include a generous protein, vegetables and a fiber-rich carbohydrate?', 0),
 (12, '16:8', 'e.g. 11 am – 7 pm', 'Move lightly.', 'A walk or gentle mobility session works well. Save harder workouts for after a meal for now.', 0),
 (13, '16:8', 'e.g. 11 am – 7 pm', 'Plan for social meals.', 'Eating out or with family? Shift the window to fit the occasion rather than skipping it.', 0),
 (14, '16:8', 'e.g. 11 am – 7 pm', 'Review your second week.', 'Are energy, sleep and mood steady? If not, stay at 16:8 next week. That is a good outcome.', 0),
]
W3 = [
 (15, '18:6', 'e.g. 12 – 6 pm', 'Two meals, one main.', 'Eat a balanced first meal at the start of the window and make the second your largest.', 0),
 (16, '18:6', 'e.g. 12 – 6 pm', 'Mind your fluids and salt.', 'Headache or light-headed? Drink water and include normally seasoned food in your meals.', 0),
 (17, '18:6', 'e.g. 12 – 6 pm', 'Eat slowly.', 'Put your fork down between bites and let the main meal take at least 20 minutes.', 0),
 (18, '18:6', 'e.g. 12 – 6 pm', 'Protect your sleep.', 'Finish eating two to three hours before bed. Note how you slept in your log.', 0),
 (19, '20:4', 'e.g. 2 – 6 pm', 'Light meal, then main meal.', 'Start with a protein-rich light meal, then a full plate about two to three hours later.', 0),
 (20, '20:4', 'e.g. 2 – 6 pm', 'Check your energy honestly.', 'If focus, mood or movement clearly dip, return to 18:6. Nothing is lost by doing so.', 0),
 (21, '20:4', 'e.g. 2 – 6 pm', 'Decide on Week 4.', 'Complete the readiness questions on the worksheets page. Stopping here is a valid choice.', 0),
]
W4 = [
 (22, 'OMAD', 'one meal<br>e.g. 5 – 6:30 pm', 'Your first one-meal day.', 'Build the full plate, eat in courses, and stop when comfortably satisfied, not stuffed.', 0),
 (23, 'OMAD', 'one meal<br>e.g. 5 – 6:30 pm', 'Make it enough.', 'This meal carries the whole day. If you finish hungry, add more protein or carbohydrate.', 0),
 (24, 'OMAD', 'one meal<br>e.g. 5 – 6:30 pm', 'Gentle movement only.', 'Walk, stretch or do mobility. Save harder training for flexible days or after your meal.', 0),
 (25, 'Flexible', 'two meals<br>16:8 or 18:6', 'Recovery day.', 'Enjoy two complete meals. Notice how your energy compares with one-meal days.', 1),
 (26, 'OMAD', 'one meal<br>e.g. 5 – 6:30 pm', 'A mindful meal.', 'Eat without screens. Notice taste, texture and the moment you begin to feel full.', 0),
 (27, 'OMAD', 'one meal<br>e.g. 5 – 6:30 pm', 'Body check.', 'Complete the how-I-feel check-in. Look honestly for any warning signs.', 0),
 (28, 'OMAD', 'one meal<br>e.g. 5 – 6:30 pm', 'Be flexible with plans.', 'If a social meal or busy day conflicts, swap in a two-meal day. That is what flexibility is for.', 0),
 (29, 'Flexible', 'two meals<br>16:8 or 18:6', 'Second recovery day.', 'Two complete meals. Every week from here includes at least one day like this.', 1),
 (30, 'Your choice', 'OMAD or the window that suits you', 'Choose your rhythm.', 'Review your 30 days and decide which schedule you want to keep. See the next page.', 0),
]
page(week_page(1, 'Closing the kitchen', [('12:12 → 14:10', 'schedule'), ('3', 'meals a day'), ('7', 'days')],
  'This week is about awareness more than restriction. Most of the change happens in the evening: you choose a time when eating ends and keep it.',
  W1, 'Times are examples. Keep the length of the window and move it to suit your day. If 12:12 already feels like a stretch, stay there.'),
  toc='Week 1 · Days 1–7: 12:12 to 14:10', part='Part 3 · The 30-day plan')
page(week_page(2, 'Two good meals', [('16:8', 'schedule'), ('2', 'meals, optional snack'), ('7', 'days')],
  'Sixteen hours includes your sleep, so most of the fast happens overnight. The new skill this week is building two meals that genuinely satisfy you.',
  W2, 'If mornings are very difficult, try a slightly earlier window, for example 9 am to 5 pm, which many people find easier to sleep on.'),
  toc='Week 2 · Days 8–14: 16:8', part='Part 3 · The 30-day plan')
page(week_page(3, 'A shorter window', [('18:6 → 20:4', 'schedule'), ('2', 'meals, second is main'), ('7', 'days')],
  'Your window narrows this week, so the quality and size of your meals matter more than ever. Watch your fluids, your sleep and your mood.',
  W3, 'Step-back rule: two days in a row of poor sleep, low energy, irritability or persistent hunger means returning to the previous stage for three to five days.'),
  toc='Week 3 · Days 15–21: 18:6 to 20:4', part='Part 3 · The 30-day plan')
page(week_page(4, 'One complete meal', [('OMAD', 'most days'), ('1+', 'flexible two-meal day each week'), ('9', 'days')],
  'From Day 22 you eat one complete meal on most days, with at least one flexible two-meal day each week. Shaded rows are flexible days.',
  W4, 'If one meal a day does not feel good after a few days, return to 18:6 or 16:8. Choosing the schedule that suits your body is the whole point of this plan.', tight=True),
  toc='Week 4+ · Days 22–30: OMAD', part='Part 3 · The 30-day plan')

page('''<div class="kick">Part 3 · The 30-day plan</div><h2>Stepping back, and after Day 30</h2>
  <p class="lead">Knowing when to ease off is as important as knowing how to start. You never have to earn a wider window.</p>
  <table class="tbl"><tr><th style="width:34%">If you notice…</th><th>Do this</th></tr>
   <tr><td><b>Dizziness, fainting, chest pain, confusion, a racing heart</b></td><td>Stop fasting, eat, and seek medical help. Call your local emergency number for chest pain, fainting or confusion.</td></tr>
   <tr><td><b>Obsessive thoughts about food, guilt about eating, bingeing, or hiding your eating</b></td><td>Stop the plan and talk to your doctor or an eating-disorder support service. These are signs that restriction is not helping you.</td></tr>
   <tr><td><b>Two days in a row of poor sleep, low energy, headaches, irritability or hunger that won't settle</b></td><td>Step back one stage for at least three to five days. Stay there as long as you like.</td></tr>
   <tr><td><b>Illness, travel, a demanding week, or your period</b></td><td>Use a wider window, or eat normally, until you feel yourself again. Resume at an earlier stage.</td></tr>
   <tr><td><b>A social meal or celebration</b></td><td>Move the window or make it a flexible day. Shared meals matter more than any schedule.</td></tr>
  </table>
  <h3>After Day 30: choose your rhythm</h3>
  <p>At the end of the plan, look back over your log and check-ins. Ask which stage left you with the steadiest energy, the best sleep and the
  most relaxed relationship with food. That is your rhythm. For some people it will be OMAD on a few days a week; for many it will be 14:10 or
  16:8 every day; for others it will be a return to regular meals with a clear evening cut-off. All of these are good outcomes.</p>
  <div class="two">
   <div class="sandbox"><h3 style="margin-top:0">If you continue with OMAD</h3><ul class="ticks">
    <li>Keep at least one, and preferably two, two-meal days each week</li><li>Check in again with your doctor, especially about long-term use</li>
    <li>Repeat the how-I-feel check-in monthly</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">If you prefer a wider window</h3><ul class="ticks">
    <li>Keep the habits that helped: closing time, water first, the complete plate</li><li>Use OMAD occasionally only if it feels good</li>
    <li>Return to the plan any time, starting from Week 1</li></ul></div>
  </div>''', toc='Stepping back, and after Day 30', part='Part 3 · The 30-day plan')

# ---------------------------------------------------------------- part 4: mindful living
page('''<div class="kick">Part 4 · Mindful living</div><h2>Movement and sleep</h2>
  <h3 style="margin-top:4px">Moving while you adjust</h3>
  <p>Movement and time-restricted eating can work well together, but timing and intensity matter while your body adapts. In the early weeks,
  keep activity in your fasting window light: walking, stretching, yoga, mobility work or an easy bike ride.</p>
  <p>If you follow my 20-minute workouts, schedule the more demanding sessions for your eating window, ideally an hour or two after a meal,
  or on your flexible two-meal days. Do not attempt hard or long workouts while fasted until you have adapted and know how your body responds,
  and stop immediately if you feel light-headed or weak. Bring water to every session.</p>
  <div class="two">
   <div class="sandbox"><h3 style="margin-top:0">Good fasting-window movement</h3><ul class="ticks">
    <li>A 20-minute walk, outside if you can</li><li>Gentle yoga or a stretching routine</li><li>Mobility drills for hips, back and shoulders</li><li>Easy cycling or swimming</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">Better after you have eaten</h3><ul class="ticks">
    <li>High-intensity intervals</li><li>Heavy strength training</li><li>Long runs, rides or sports matches</li><li>Anything new or unfamiliar</li></ul></div>
  </div>
  <p class="small" style="margin-top:8px">On OMAD days your one meal also needs to cover recovery: include enough protein and carbohydrate, especially after training.</p>
  <h3>Sleep</h3>
  <p>Sleep and eating patterns influence each other. A large meal right before bed can make it harder to fall asleep, while going to bed very
  hungry can wake you in the night. Many people find they sleep better when they finish eating two to three hours before bedtime.</p>
  <ul class="ticks">
   <li><b>Fit the window to your sleep,</b> not the other way around. An earlier window often suits early sleepers.</li>
   <li><b>Watch caffeine.</b> Coffee late in a long fasting window can affect sleep that night.</li>
   <li><b>Track it.</b> If your sleep worsens for more than two nights, widen your window. Rest comes first.</li>
  </ul>
  <div class="note"><p><b>A simple evening routine:</b> finish your meal, take a short walk or tidy the kitchen, make a caffeine-free tea,
  dim the lights and put screens away a little earlier. Closing the kitchen and winding down for the night can become one gentle habit.</p></div>''', toc='Movement and sleep', part='Part 4 · Mindful living')

page('''<div class="kick">Part 4 · Mindful living</div><h2>Stress, social meals and listening to your body</h2>
  <h3 style="margin-top:4px">Stress</h3>
  <p>A long gap without food is a mild stress for the body. On calm days that is easy to manage, but on a day that is already full of
  pressure, a long fast can add to it. When work, family or health demands rise, widen your window. A steady routine is more useful than a
  strict one.</p>
  <p>Simple practices can help in the fasting window: three minutes of slow breathing, a walk, writing down what is on your mind, or a few
  minutes outside in daylight. If you notice that you are using fasting to feel in control during difficult times, that is worth discussing
  with someone you trust or a professional.</p>
  <h3>Social meals</h3>
  <p>Food is how we celebrate, welcome and care for one another. No eating window should keep you from a birthday dinner, a holiday table or
  lunch with a friend who needs you. Move your window, take a flexible day, or simply eat normally and pick up again tomorrow. You do not need
  to explain your schedule to anyone, and you never need to start over.</p>
  <h3>Listening to your body</h3>
  <p>The most important skill in this book is noticing. Over 30 days your log will show patterns: which windows leave you calm and focused,
  and which leave you tired, irritable or preoccupied with food.</p>
  <div class="two">
   <div class="sandbox"><h3 style="margin-top:0">Signs a schedule suits you</h3><ul class="ticks">
    <li>Steady energy and mood through the day</li><li>Hunger that is noticeable but manageable</li><li>Good sleep</li>
    <li>Meals that feel relaxed and satisfying</li><li>Food takes up less of your attention, not more</li></ul></div>
   <div class="sandbox"><h3 style="margin-top:0">Signs to widen the window</h3><ul class="ticks">
    <li>Frequent headaches, fatigue or feeling cold</li><li>Irritability or low mood</li><li>Poor sleep</li>
    <li>Eating quickly and past fullness at your meal</li><li>Constant thoughts about food or the clock</li></ul></div>
  </div>
  <div class="note"><p><b>Be kind to yourself.</b> This plan is meant to make your relationship with food calmer. If it is doing the opposite,
  stop, eat normally, and talk to your doctor. That is not quitting; it is exactly what a thoughtful person would do.</p></div>''',
  toc='Stress, social meals and listening to your body', part='Part 4 · Mindful living')

# ---------------------------------------------------------------- part 5: worksheets
page('''<div class="kick">Part 5 · Worksheets</div><h2>Readiness checklist</h2>
  <p class="lead">Complete this before Day 1, and again before Week 4. If you cannot tick every box, talk to your doctor before continuing,
  or stay at a wider window.</p>
  <h3 style="margin-top:6px">Before Day 1</h3>
  <ul class="chk">
   <li>I am 18 or older, and I am not pregnant, trying to become pregnant, or breastfeeding.</li>
   <li>I have no current or past eating disorder, and I do not feel anxious or guilty about food.</li>
   <li>I do not have diabetes, and I do not take blood-sugar or blood-pressure medication.</li>
   <li>I am not underweight, and I have no kidney or heart condition.</li>
   <li>I have spoken with my doctor about this plan, including any medications I take.</li>
   <li>I know the warning signs that mean I should stop and get help.</li>
   <li>I have a reasonably settled few weeks ahead, without major exams, illness, travel or heavy training.</li>
   <li>I can plan and prepare complete, balanced meals.</li>
  </ul>
  <h3>Before Week 4: ready for one meal a day?</h3>
  <ul class="chk">
   <li>At 18:6 or 20:4 my energy, mood and sleep have been steady.</li>
   <li>I am finishing meals comfortably satisfied, not still hungry and not overfull.</li>
   <li>I have not had headaches, dizziness or unusual weakness this week.</li>
   <li>I am curious about OMAD, not anxious about "falling behind." I know stopping earlier is a good result.</li>
  </ul>
  <p class="small" style="margin-top:10px">If any statement does not fit you, stay at the stage that feels right, or return to regular meals.</p>
  <h3>My starting point</h3>
  <div class="two">
   <div><p style="font-size:12px;margin-bottom:2px"><b>Why I want to try this</b></p><div class="lines"><div></div><div></div><div></div></div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>My usual mealtimes today</b></p><div class="lines"><div></div><div></div><div></div></div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>Someone I can talk to if it gets hard</b></p><div class="lines"><div></div></div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>My start date</b></p><div class="lines"><div></div></div></div>
  </div>''',
  toc='Readiness checklist', part='Part 5 · Worksheets')

page('''<div class="kick">Part 5 · Worksheets</div><h2>Questions to ask your doctor</h2>
  <p class="lead">Take this page, and this book, to your appointment. Write the answers down so you can refer to them during the plan.</p>
  <ol class="dots" style="padding-left:20px">
   <li>Is time-restricted eating, and one meal a day in particular, appropriate for me given my health and history?</li>
   <li>Do any of my medications or supplements need to be taken with food or at particular times? Would any need adjusting?</li>
   <li>Is there a fasting window you would advise me not to go beyond?</li>
   <li>Are there any blood tests or check-ups you recommend before I start, or while I follow the plan?</li>
   <li>How much protein and energy do I need each day, and can I realistically get that in one meal?</li>
   <li>Should I limit or add salt, or use electrolyte supplements?</li>
   <li>Which symptoms should make me stop and contact you?</li>
   <li>Is it safe for me to exercise while fasting? Which kinds of activity, and when?</li>
   <li>Would it help to see a registered dietitian?</li>
  </ol>
  <h3>Notes from my appointment</h3>
  <p class="small" style="margin:-2px 0 4px">Date: ______________ &nbsp;&nbsp; Healthcare professional: ___________________________</p>
  <div class="lines">''' + '<div></div>' * 12 + '</div>', toc='Questions to ask your doctor', part='Part 5 · Worksheets')

logrows = ''.join(f'<tr><td style="color:var(--ink)">{d}</td>' + '<td></td>' * 8 + '</tr>' for d in range(1, 31))
page(f'''<div class="kick">Part 5 · Worksheets</div><h2 style="margin-bottom:8px">Daily fasting log</h2>
  <p style="font-size:11.5px;margin-bottom:8px">Fill in one row each evening. Energy, hunger and mood: 1 (low) to 5 (high). Water: glasses.</p>
  <table class="log"><tr><th style="width:5%">Day</th><th style="width:9%">Date</th><th style="width:10%">Planned window</th><th style="width:9%">First bite</th><th style="width:9%">Last bite</th>
   <th style="width:7%">Water</th><th style="width:13%">Energy / hunger / mood</th><th style="width:8%">Sleep (hrs)</th><th>What I ate and how I felt</th></tr>{logrows}</table>''',
  toc='Daily fasting log (30 days)', part='Part 5 · Worksheets')

mprows = ''.join(f'<tr><td style="color:var(--ink)">{d}</td>' + '<td></td>' * 5 + '</tr>' for d in ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
page(f'''<div class="kick">Part 5 · Worksheets</div><h2>Weekly meal planner</h2>
  <p style="font-size:12.4px">Plan your main meal for each day using the four parts of the plate. Copy this page for each week. Mark flexible two-meal days with an <b>F</b>.</p>
  <table class="mp"><tr><th>Day</th><th>Protein</th><th>Vegetables</th><th>Fiber-rich carbs</th><th>Healthy fats</th><th>Extras, drinks, notes</th></tr>{mprows}</table>
  <h3>Shopping list</h3>
  <div class="two"><div class="lines">''' + '<div></div>' * 5 + '</div><div class="lines">' + '<div></div>' * 5 + '</div></div>',
  toc='Weekly meal planner', part='Part 5 · Worksheets')

circ = ''.join(f'<span>{i}</span>' for i in range(1, 6))
def scale_rows():
    return ''.join(f'<tr><td>{q}</td>' + f'<td>{circ}</td>' * 5 + '</tr>' for q in
                   ['Energy', 'Mood', 'Sleep quality', 'Hunger (5 = very hungry)', 'Calm around food'])
page(f'''<div class="kick">Part 5 · Worksheets</div><h2>How I feel: weekly check-in</h2>
  <p style="font-size:12.4px">At the end of each week, circle a number for each area: 1 is low, 5 is high. Before Day 1 counts as your starting point.
  Look for trends rather than single days.</p>
  <table class="scale"><tr><th>Area</th><th>Before Day 1</th><th>Week 1</th><th>Week 2</th><th>Week 3</th><th>Week 4</th></tr>{scale_rows()}</table>
  <h3>Reflection</h3>
  <div class="two">
   <div><p style="font-size:12px;margin-bottom:2px"><b>What felt good this month?</b></p><div class="lines">''' + '<div></div>' * 5 + '''</div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>What was difficult?</b></p><div class="lines">''' + '<div></div>' * 5 + '''</div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>Which window suits me best, and why?</b></p><div class="lines">''' + '<div></div>' * 5 + '''</div></div>
   <div><p style="font-size:12px;margin-bottom:2px"><b>Anything to discuss with my doctor?</b></p><div class="lines">''' + '<div></div>' * 5 + '''</div></div>
  </div>
  <p class="small" style="margin-top:12px">If "Calm around food" drops, or "Hunger" stays high for a week, widen your window and talk to your doctor.</p>''',
  toc='How I feel: weekly check-in', part='Part 5 · Worksheets')

# ---------------------------------------------------------------- closing
page('''<div class="kick">A closing note</div><h2>One meal, many good days</h2>
  <p class="lead">If you have reached this page, you have spent a month paying close attention to something most of us do on autopilot. Whatever
  schedule you settled on, that attention is the real result.</p>
  <p>Some of you will have found that one meal a day brings a quiet simplicity you want to keep. Others will have discovered that two meals,
  or an earlier closing time, leave them calmer and stronger. Some will have learned that fasting is not for them at all, and that is just as
  valuable to know. The goal was never a number of hours. It was a way of eating that supports the life you want to live.</p>
  <p>Keep the habits that served you: water first, complete plates, slow meals, an evening that ends without grazing, and the willingness to
  change course when your body asks. And keep moving, twenty minutes at a time.</p>
  <div class="quote" style="margin-top:48px">"Eat with intention, rest without guilt,<br>and let your body have the final word."<span>Zuri</span></div>
  <div class="legal"><b>Important information.</b> This book provides general wellness education only. It is not medical, nutritional or
  dietary advice and is not a substitute for diagnosis, treatment or advice from a qualified healthcare professional. Consult your doctor or
  another qualified healthcare professional before changing how you eat, and follow their guidance over anything in this book. Do not follow
  this plan if any of the conditions on the safety page apply to you. No particular results are promised or implied; individual needs and
  responses vary. Stop and seek medical help if you feel unwell.<br><br>
  Zuri Vale is an AI-generated digital creator; she and her story are fictional. © 2026 App Planet USA. All rights reserved. For personal use
  only; please do not copy, share or resell.</div>''')

# ---------------------------------------------------------------- toc
parts, rows = None, ''
for part, label, n in TOC:
    if part != parts:
        rows += f'<tr class="part"><td colspan="2">{part}</td></tr>'; parts = part
    rows += f'<tr><td>{label}</td><td class="n">{n}</td></tr>'
toc_html = f'''<div class="kick">Inside this book</div><h2>Contents</h2><table class="toc">{rows}
  <tr class="part"><td colspan="2">Closing</td></tr><tr><td>One meal, many good days</td><td class="n">{len(P)}</td></tr></table>'''
P = [(c, toc_html if b == '__TOC__' else b) for c, b in P]

import re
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
    folio = '' if cls == 'cover' else f'<div class="folio"><span>{TITLE}</span><span>{i}</span></div>'
    out.append(f'<section class="page {cls}">{body}{folio}</section>')
css = open(os.path.join(D, 'style.css')).read()
open(os.path.join(D, 'plan.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>{"".join(out)}</body></html>')
print('pages', len(P))
