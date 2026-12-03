#!/usr/bin/env python3
"""Elena Brooks, weekly series week 1: Holiday Stress as a Couple -> plan.html (render with render.cjs).

Modeled on ../elena/build.py (same style.css and page system). Facts checked December 3, 2026; sources on the sources page.
"""
import os
import re
D = os.path.dirname(os.path.abspath(__file__))
css = open(os.path.join(D, 'style.css'), encoding='utf-8').read()
TITLE = 'Holiday Stress as a Couple'
AI = 'Elena Brooks is an AI-generated digital creator.'

# a few additions for this book only (style.css stays identical to Elena's first book)
EXTRA = '''
.plan{margin:6px 0 4px}
.plan th{text-align:left;font:700 10px Inter;letter-spacing:.08em;color:var(--muted);text-transform:uppercase;padding:6px 8px;border-bottom:2px solid var(--ink)}
.plan td{border-bottom:1px solid var(--line);padding:7px 8px;font-size:11.6px;line-height:1.45;vertical-align:top}
.plan td.d{width:.62in;font:700 italic 15px 'Playfair Display',serif;color:var(--gold);white-space:nowrap}
.plan td.f{width:1.55in;font-weight:700;color:var(--ink)}
.grid14{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin:6px 0 4px}
.grid14 div{border:1.4px solid #c9b2b9;border-radius:10px;height:.7in;padding:4px 7px}
.grid14 div span{font:700 10.5px Inter;color:var(--coral)}
ol.src{margin:4px 0 0;padding-left:18px}
ol.src li{font-size:11.2px;line-height:1.5;margin:0 0 7px;color:#4a3442}
ol.src li i{color:var(--ink)}
ol.src li span{color:var(--muted)}
.stat{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:8px 0 6px}
.stat div{background:var(--ivory);border:1px solid var(--gold2);border-radius:12px;padding:10px 12px;font-size:11px;line-height:1.4;color:#5b4552}
.stat b{display:block;font:800 26px 'Playfair Display',serif;color:var(--coral);margin-bottom:2px}
.checked{display:inline-block;font:700 10px Inter;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);border:1px solid var(--gold2);border-radius:20px;padding:4px 11px;margin:2px 0 10px}
'''

P = []        # page HTML, in order
TOC = []      # (part, label, title, page number)
NUM = {}      # key -> page number, for cross references


def page(body, cls='', toc=None, key=None, foot=True):
    n = len(P) + 1
    if toc:
        TOC.append((toc[0], toc[1], toc[2], n))
    if key:
        NUM[key] = n
    f = f'<div class="pfoot"><span>{TITLE}</span><span>{AI} &nbsp;·&nbsp; <b>{n}</b></span></div>' if foot else ''
    P.append(f'<section class="page {cls}">{body}{f}</section>')


def ref(key):
    return f'{{{{{key}}}}}'   # resolved after all pages exist


def head(kick, chap, title, lead):
    c = f'<div class="chap">{chap}</div>' if chap else ''
    return f'<div class="kick">{kick}</div>{c}<h2>{title}</h2><p class="lead">{lead}</p>'


PART = {1: 'Part 1 · Understanding the season', 2: 'Part 2 · Families, money and boundaries',
        3: 'Part 3 · Protecting the two of you', 4: 'Part 4 · Your two-week plan',
        5: 'Worksheets to print and fill in', 6: 'And finally'}

# ---------------------------------------------------------------- cover
page(f'''<img class="hero" src="cover.jpg" alt=""><div class="topshade"></div><div class="botshade"></div>
  <div class="cv"><div class="kick">Elena Brooks presents</div>
  <h1><span class="pre">A gentle guide to</span>Holiday Stress <em>as a Couple</em></h1>
  <div class="rule"></div>
  <p class="sub">Plans, scripts and small habits to stay on the same team, from the first invitation to the new year</p></div>
  <div class="tag">Same team, every season.</div>
  <div class="aifoot">{AI} Not counseling or professional advice.</div>''',
     cls='cover', foot=False)

# ---------------------------------------------------------------- welcome letter
page(f'''<div class="kick">A letter before we begin</div><h2>Dear you, and dear the two of you,</h2>
  <p>The holidays arrive with a promise: warmth, family, good food, a little rest, a little magic. For many couples they also arrive with a
  calendar that is suddenly too full, a bank account that feels too thin, two families who each hope to come first, and old feelings that
  seem to wait all year for December. It is entirely possible to love each other deeply and still find yourselves bickering in a parked car
  outside a relative’s house.</p>
  <p>If that sounds familiar, nothing is wrong with you. The season puts real pressure on a relationship, and most of it comes from outside
  the two of you: money, travel, expectations, grief, other people’s plans. What this book offers is a way to meet that pressure
  <b>together</b>, so that the stress becomes something you face side by side instead of something that comes between you.</p>
  <p>Whatever you celebrate, Christmas, Hanukkah, Kwanzaa, the New Year, a mix of traditions or simply a few days off work, and whoever you
  are, newly dating or decades married, two families or none, this guide is for you. Use the parts that fit your life and leave the rest.</p>
  <p>This is the first guide in my weekly series, and I chose it on purpose. The weeks ahead are when couples most need a plan, and a plan made
  calmly in advance is worth far more than any apology made in the middle of the chaos.</p>
  <p style="margin:12px 0 0">With warmth,</p><div class="sign">Elena</div>
  <h3>How to use this book</h3>
  <ul class="ticks">
   <li>Read Part 1 together if you can, then dip into whichever chapters fit your season.</li>
   <li>Follow the two-week plan on pages {ref('plan1')}–{ref('plan2')}: about fifteen minutes a day, together.</li>
   <li>Print the worksheets (pages {ref('ws1')}–{ref('ws6')}) and fill them in at a calm moment, not mid-argument.</li>
   <li>Cut out the conversation cards on page {ref('cards')} and keep a few in a pocket or a phone case for long drives and quiet evenings.</li></ul>
  <div class="note"><b>A gentle note.</b> This book offers general education about relationships. It is not counseling, and it cannot replace a
  licensed counselor who knows your situation. Please read the care and safety page ({ref('safety')}) before you begin.</div>''')

# ---------------------------------------------------------------- contents (filled in at the end)
page('{{TOC}}')
TOC_INDEX = len(P) - 1

# ---------------------------------------------------------------- care and safety
page(f'''<div class="kick">Before we begin</div><h2>Care and safety first</h2>
  <p class="lead">Everything in this book assumes two people who feel safe with each other and want to work as a team. If that is not your
  situation, please start here.</p>
  <h3>What this book is, and what it is not</h3>
  <p>This is a practical guide to the ordinary stresses of the holiday season: crowded calendars, money worries, family tension, travel,
  tiredness and grief. It is not counseling, and it is not medical, legal or financial advice. The ideas here are drawn from published research
  and widely used relationship guidance, explained in plain English, but no book can know your relationship the way a licensed counselor can
  after getting to know you both.</p>
  <div class="help"><h4>If there is abuse, fear or control</h4>Ordinary holiday arguments are one thing. Fear is another. If your partner
  hurts you, threatens you, frightens you, controls your money, your phone or whom you see, or if you find yourself changing your behavior to
  avoid their anger, the advice in this book is not the right tool, and couples exercises can even make things less safe. Please reach out to
  the <b>National Domestic Violence Hotline</b>: free, confidential and available 24 hours a day. Call <b>1-800-799-7233</b>, text
  <b>START</b> to <b>88788</b>, or chat at <b>thehotline.org</b>. If someone may be monitoring your phone or computer, use a device they cannot
  access. If you are in immediate danger, <b>call 911</b>.</div>
  <div class="help"><h4>If you or your partner are in crisis</h4>If you are thinking about suicide, feel unable to cope, or are worried about
  someone else, call or text <b>988</b>, or chat at <b>988lifeline.org</b>, to reach the 988 Suicide &amp; Crisis Lifeline, any time of day or
  night. Spanish-language support is available. In an emergency, call 911.</div>
  <h3>When to bring in a licensed counselor</h3>
  <ul class="ticks">
   <li>The same argument keeps returning, unchanged, and leaves you both worn out.</li>
   <li>One of you feels hopeless, numb, or unable to enjoy anything for weeks at a time.</li>
   <li>Grief, drinking, debt or a family conflict is starting to take over your life together.</li>
   <li>You want help and do not know where to begin. That is reason enough.</li></ul>
  <div class="note"><span class="checked">Facts checked December 3, 2026</span><br>Hotline and crisis numbers were checked against the
  services’ own published information on this date. Services can change, so if a number does not connect, search for the service by name.
  Every statistic in this book is listed with its source on page {ref('sources')}.</div>''',
     toc=(0, '✦', 'Care and safety first'), key='safety')

# ---------------------------------------------------------------- PART 1
page(head(PART[1], 'Chapter 1', 'Why the holidays strain couples',
          'The season asks a lot of us all at once: more spending, more people, more travel, more feelings, and less sleep. No wonder love gets tested.') + f'''
  <p>You are not imagining it. Large national surveys find that the holiday season is stressful for most adults, even those who look forward
  to it. A few findings worth knowing:</p>
  <div class="stat">
   <div><b>~9 in 10</b>US adults said concerns such as money, missing loved ones or family conflict caused them holiday stress (APA, 2023).</div>
   <div><b>41%</b>expected more holiday stress in 2025 than the year before, up from 28% in 2024 (American Psychiatric Association, 2025).</div>
   <div><b>48%</b>were worried about missing someone or grief, and 46% about affording or finding gifts (American Psychiatric Association, 2025).</div>
  </div>
  <p>These surveys asked individuals, not couples. But think about what they mean for a relationship: two people, each carrying their own share
  of that stress, often about the very same things, and often without saying so out loud.</p>
  <h3>The five pressure points</h3>
  <ol class="moves">
   <li><b>Expectations.</b> Each of you carries a picture of what the holidays “should” feel like, usually inherited from childhood and rarely
    spoken. When the pictures differ, small things (a tree, a schedule, a meal) can carry surprisingly big feelings.</li>
   <li><b>Family.</b> Two families, sometimes more after divorce or remarriage, each hoping for time, attention and loyalty.</li>
   <li><b>Money.</b> Gifts, travel, hosting and events, all at once, often on top of everyday bills.</li>
   <li><b>Fatigue.</b> Late nights, early flights, rich food, less exercise and broken routines leave everyone with a shorter fuse.</li>
   <li><b>Old feelings.</b> Grief, loneliness, family history and old roles (“the responsible one,” “the baby”) tend to resurface at this time
    of year.</li></ol>
  <h3>The good news</h3>
  <p>Most holiday conflict is not a sign of a weak relationship. It is a sign of two tired people under outside pressure who have not yet made
  a shared plan. Plans can be made. That is what the rest of this book is for.</p>
  <div class="pull">The stress is the problem. Your partner is not the problem. Say it aloud if you need to.</div>''',
     toc=(1, '1', 'Why the holidays strain couples'))

page(head(PART[1], 'Chapter 2', 'The “holiday expectations” talk',
          'Most holiday arguments are really arguments about expectations nobody said out loud. One honest conversation, early, prevents a dozen later.') + f'''
  <p>Ask almost anyone what a “real” holiday looks like and they will describe, without realizing it, the holidays of their childhood, or
  sometimes the holidays they wished they had. One partner grew up with a house full of cousins and noise; the other with a quiet dinner for
  three. One family opens gifts on the eve, another in the morning. One person treasures religious services; the other loves a movie marathon
  in pajamas. Neither picture is wrong. They simply have not met yet.</p>
  <h3>How to have the talk</h3>
  <ol class="moves">
   <li><b>Pick a calm moment,</b> not the night before you leave. Thirty minutes, phones away, something warm to drink.</li>
   <li><b>Each describe your ideal holiday</b> in detail: who is there, what you eat, what you do, how it feels. Listen without correcting.</li>
   <li><b>Name your “must-haves.”</b> Choose two or three things each that would make the season feel like the holidays to you.</li>
   <li><b>Name your “dreads.”</b> What do you each quietly fear about this season? Saying it out loud takes away much of its power.</li>
   <li><b>Agree on a feeling, not just a schedule.</b> “Restful,” “connected,” “simple,” “joyful.” Let that word guide later decisions.</li></ol>
  <p>Ask about the <i>meaning</i> behind each wish. “I want us at my parents’ on Christmas Eve” may really mean “I miss feeling like I belong
  somewhere,” or “My father is getting older.” When you understand the meaning, you can often find more than one way to honor it.</p>
  <div class="example"><h4>An example (illustrative)</h4>Maya and Jordan always argued about New Year’s Eve. Maya wanted a big party; Jordan
  wanted to stay home. In the expectations talk, Maya realized what she wanted was to feel celebrated after a hard year, and Jordan realized
  he dreaded crowds, not celebrations. They planned a dinner with two close friends, and dressed up anyway.</div>
  <div class="try"><h4>Try this</h4>Fill in Worksheet 1 (page {ref('ws1')}) separately, then compare your answers. Circle anything you both
  wrote. That is the heart of your holiday.</div>''',
     toc=(1, '2', 'The “holiday expectations” talk'))

# ---------------------------------------------------------------- PART 2
page(head(PART[2], 'Chapter 3', 'Splitting time between families',
          'There is rarely a perfectly fair split. There can, however, be one you both chose, explained kindly, and are willing to stand behind together.') + f'''
  <p>Deciding where to spend the holidays is one of the most common sources of tension for couples, and it becomes more complex with blended
  families, divorced parents, long distances, children, different faiths, or a family that is hard to be around. The goal is not to make
  everyone happy, which is usually impossible. The goal is a plan the two of you made together.</p>
  <h3>Patterns couples use</h3>
  <div class="peace">
   <div><b>Alternate years</b>One family this year, the other next. Simple and easy to explain; hard if one side feels the gap keenly.</div>
   <div><b>Split the days</b>Eve with one family, the day itself with the other. Works best when families live close by.</div>
   <div><b>A second celebration</b>Celebrate with one family on a different weekend. The date matters less than the welcome.</div>
   <div><b>Host everyone</b>Invite both families to you. Generous, but it puts real work on the hosts (see Chapter 6).</div>
   <div><b>A home-only year</b>Stay home, rest and visit later in the season, or start a tradition of your own.</div>
   <div><b>Mix by holiday</b>One family for one holiday, the other for the next, especially for interfaith families.</div>
  </div>
  <h3>Making it work</h3>
  <ul class="ticks">
   <li><b>Decide together first,</b> then share the plan with family. Avoid agreeing to an invitation before you have talked as a couple.</li>
   <li><b>Each partner tells their own family.</b> It is kinder, it is more likely to be heard, and it keeps your partner from becoming the
    “bad guy.”</li>
   <li><b>Lead with warmth:</b> “We love being with you, and we’ve decided to spend the 24th with you and the 25th at home this year.”</li>
   <li><b>Offer something real</b> to the family who gets less time: a video call on the day, a visit in January, a shared meal.</li>
   <li><b>Write it down.</b> Memories of “whose turn it was” are surprisingly unreliable by next December.</li></ul>
  <p>If one family is genuinely unkind to one of you, fairness of time is not the right measure. Safety and dignity come first, and spending
  less time there, or none, can be a loving choice for your relationship.</p>
  <div class="try"><h4>Try this</h4>Map the whole season on Worksheet 2 (page {ref('ws2')}), including travel days and rest days.</div>''',
     toc=(2, '3', 'Splitting time between families'))

page(head(PART[2], 'Chapter 4', 'Money and gifts as a team',
          'In national surveys, money tops the list of holiday worries. The answer is not to stop giving, but to decide together, in advance, what the season will cost.') + f'''
  <p>In the American Psychological Association’s 2023 holiday survey, money was the most common source of holiday stress, named by 58% of
  adults. Money conversations are rarely only about money. They are about generosity, security, family pride and fear, and the season brings
  all of those to the surface at once. A shared plan turns dozens of small, tense decisions into one calm one.</p>
  <h3>Set your “holiday number” together</h3>
  <ol class="moves">
   <li><b>Start with what you can comfortably afford,</b> not what you spent last year or what others expect. Debt that lasts into spring
    tends to steal more joy than the gifts gave.</li>
   <li><b>List every category:</b> gifts, travel, food and hosting, events, decorations, charitable giving, and a small cushion for surprises.</li>
   <li><b>Divide the number</b> across those categories, then across people.</li>
   <li><b>Agree a check-in rule,</b> for example: “Anything over $50 that isn’t on the list, we talk first.”</li>
   <li><b>Track as you go.</b> A shared note on your phones is enough.</li></ol>
  <h3>Gift ideas that cost less and mean more</h3>
  <div class="two">
   <div class="wcard"><h3>With family</h3><ul class="ticks">
    <li>Suggest a gift exchange (one name each) for adults</li>
    <li>Give experiences or time: a meal you cook, a day out</li>
    <li>Set a family spending cap, and say it early</li>
    <li>Give gifts to children only, by agreement</li></ul></div>
   <div class="wcard iv"><h3>With each other</h3><ul class="ticks">
    <li>Agree a gift budget for each other, so no one feels outdone</li>
    <li>Write a letter instead of, or as well as, a gift</li>
    <li>Plan a shared day in January as your gift</li>
    <li>Ask directly: “What would actually help you this year?”</li></ul></div>
  </div>
  <p style="margin-top:10px">If your incomes differ, talk about what feels fair rather than what is equal, and honor a partner for whom generous
  giving is a deep expression of love.</p>
  <div class="try"><h4>Try this</h4>Worksheet 3 (page {ref('ws3')}) is a simple holiday budget and gift list. This is a conversation guide,
  not financial advice.</div>''',
     toc=(2, '4', 'Money and gifts as a team'))

page(head(PART[2], 'Chapter 5', 'Boundaries with relatives',
          'A boundary is not a wall or a punishment. It is a clear, kind statement of what you will and will not do, so that the relationship can stay warm.') + f'''
  <p>Relatives may ask intrusive questions about children, weight, careers or money, criticize a partner, raise politics at the table, or
  expect you to stay longer than you planned. Boundaries keep those moments from coming between the two of you.</p>
  <h3>Four principles</h3>
  <ol class="moves">
   <li><b>Decide together, then stand together.</b> Disagree in private if you must; present a united front in public.</li>
   <li><b>Each partner handles their own family.</b> Your partner should not have to defend themselves to your relatives alone.</li>
   <li><b>Short and warm beats long and defensive.</b> You do not owe anyone a debate.</li>
   <li><b>Know your exit plan.</b> Agree on a signal and a leaving time before you arrive, and honor it.</li></ol>
  <h3>Kind scripts you can borrow</h3>
  <table class="horse"><tr><th>When…</th><th>You might say…</th><th>Then…</th></tr>
   <tr><td>A personal question</td><td>“We’re not sharing plans about that yet. How’s your new job going?”</td><td>Change the subject warmly.</td></tr>
   <tr><td>Criticism of your partner</td><td>“Please don’t talk about Sam that way. I love them, and I’m on their side.”</td><td>Say it once, calmly. Step away if it continues.</td></tr>
   <tr><td>Politics at the table</td><td>“Let’s keep today about family. I’d love to hear about the kids.”</td><td>Ask a host or ally to help steer.</td></tr>
   <tr><td>Pressure to stay longer</td><td>“We’ve loved this. We’re heading out at eight as planned.”</td><td>Leave close to the time you said.</td></tr>
   <tr><td>A surprise change of plans</td><td>“Let us talk it over and get back to you tonight.”</td><td>Decide as a couple, in private.</td></tr></table>
  <p style="margin-top:10px">A boundary that disappoints someone is not necessarily a wrong boundary. You can be kind about their feelings
  without changing your decision.</p>
  <div class="try"><h4>Try this</h4>Write your likeliest moments on Worksheet 4 (page {ref('ws4')}) and practice the scripts aloud once.</div>''',
     toc=(2, '5', 'Boundaries with relatives'))

page(head(PART[2], 'Chapter 6', 'Hosting and travel without resentment',
          'Resentment grows in the gap between the work one person does and the work the other person sees. Close that gap before the guests arrive.') + f'''
  <h3>When you host</h3>
  <p>Hosting involves visible work (cooking, cleaning, shopping) and invisible work: remembering dietary needs, planning the timing, noticing
  that the guest room needs sheets. When the invisible work falls mostly on one partner, they can feel exhausted and alone even while the
  other is genuinely helping. The fix is to share <i>whole</i> jobs, including the thinking.</p>
  <ul class="ticks">
   <li><b>List every job,</b> then divide them by ownership: “You own the meal from shopping to serving; I own the house and the guests’ arrival.”</li>
   <li><b>Shrink the plan.</b> Ask guests to bring dishes, buy something ready-made, use paper plates. Nobody remembers the napkins.</li>
   <li><b>Plan a host break:</b> twenty minutes in the afternoon when each of you steps away, one at a time.</li>
   <li><b>Set an end time</b> and include it in the invitation.</li></ul>
  <h3>When you travel</h3>
  <ul class="ticks">
   <li><b>Build in buffer days,</b> so you are not flying out the morning after a late party.</li>
   <li><b>Divide the logistics</b> the same way: one books and packs, the other handles gifts and the pets, for example.</li>
   <li><b>Consider staying nearby</b> rather than with family, if you can afford it. A little privacy can protect a lot of peace.</li>
   <li><b>Expect delays</b> and pack for them: snacks, chargers, patience, and a rule that nobody makes big decisions while hungry.</li>
   <li><b>Plan your first evening home</b> as a quiet one, with nothing scheduled.</li></ul>
  <div class="example"><h4>An example (illustrative)</h4>Every year, Priya hosted her family and Alex “helped.” By the end of the day she was
  silent and he was confused. This year they split ownership: Alex owned the meal, start to finish, and Priya owned the house and the guests.
  Priya says the food was simpler and the day was the best they have had.</div>
  <div class="pull">Helping is good. Owning a job, including the thinking behind it, is better.</div>''',
     toc=(2, '6', 'Hosting and travel without resentment'))

# ---------------------------------------------------------------- PART 3
page(head(PART[3], 'Chapter 7', 'Protecting time for the two of you',
          'It is possible to spend every day of the holidays together and still feel far apart. Closeness needs a little time that belongs only to you.') + f'''
  <p>During the holidays, couples are often surrounded by people and busy with tasks, which can leave very little time to actually connect.
  A few protected moments go a long way. They remind you both that you are partners, not just co-organizers of a season.</p>
  <h3>Small rituals that protect closeness</h3>
  <div class="peace">
   <div><b>The daily check-in</b>Ten minutes, phones down: “How are you really doing? What do you need tomorrow?”</div>
   <div><b>A walk after the meal</b>Just the two of you, around the block, even at a relative’s house.</div>
   <div><b>One date, no logistics</b>A meal, a film or a drive with one rule: no planning talk allowed.</div>
   <div><b>Morning coffee together</b>Before the house wakes up, or before the day’s first message.</div>
   <div><b>A secret signal</b>A squeeze of the hand that means “I see you, we’re fine.”</div>
   <div><b>A tradition of your own</b>A favorite film, a meal, a walk to see the lights: something that is only yours.</div>
  </div>
  <h3>Small moments of turning toward</h3>
  <p>Researchers at the Gottman Institute describe the small “bids” partners make for attention all day long: a comment, a sigh, a joke, a
  hand on the arm. Turning toward these bids, even briefly (“Mm, tell me”), builds trust over time; repeatedly missing them wears it down. In a
  busy season, bids are easy to miss. Try noticing a few more of them on purpose.</p>
  <h3>Rest is part of the plan</h3>
  <p>Rest is not something left over after everything else is done. Put it on the calendar: a no-plans afternoon, an early night, a morning
  with no alarm. If you have children, take turns covering for each other so each of you gets real time off. A rested couple has far more
  patience for everything else the season brings.</p>
  <div class="try"><h4>Try this</h4>Before you look at anything else on your calendar, choose and write in one date and two quiet evenings for
  the two of you. Protect them as firmly as you would a family event.</div>''',
     toc=(3, '7', 'Protecting time for the two of you'))

page(head(PART[3], 'Chapter 8', 'Quick repair after an argument',
          'Every couple argues during the holidays. What matters most is not whether you argue, but how quickly and kindly you find your way back.') + f'''
  <p>Gottman Institute research has made two ideas famous. First, most ongoing conflicts between partners (their estimate is 69%) are
  <i>perpetual</i>: rooted in lasting differences of personality or values. They are managed, not solved. Second, what distinguishes stable
  couples is not the absence of conflict, but successful <b>repair</b>: any word or gesture that stops negativity from escalating.</p>
  <h3>Before it escalates</h3>
  <table class="horse"><tr><th>Pattern</th><th>What it sounds like</th><th>Try instead</th></tr>
   <tr><td>Harsh start</td><td>“You always abandon me at your mom’s.”</td><td>A gentle start: “I felt alone tonight. Can we stay closer next time?”</td></tr>
   <tr><td>Defensiveness</td><td>“Well, you were on your phone all day.”</td><td>Own a small part: “You’re right, I disappeared for a while.”</td></tr>
   <tr><td>Contempt</td><td>Eye-rolling, sarcasm, mocking</td><td>Name one thing you appreciate about them, and mean it</td></tr>
   <tr><td>Stonewalling</td><td>Silence, walking out</td><td>“I need a break. I’ll come back in thirty minutes.”</td></tr></table>
  <h3>Take a real break when you are flooded</h3>
  <p>When your heart is pounding and your thoughts narrow, you lose access to your best listening. Gottman guidance is to pause for at least
  twenty minutes (and no more than a day), doing something genuinely calming rather than rehearsing your case, and then come back to finish
  the conversation. Whoever asks for the break is responsible for returning.</p>
  <h3>Repair phrases to keep handy</h3>
  <div class="peace">
   <div><b>“Can we start over?”</b>Simple, and surprisingly powerful.</div>
   <div><b>“I’m on your side.”</b>Especially in front of family.</div>
   <div><b>“I’m sorry I snapped.”</b>Name what you did, without “but.”</div>
   <div><b>“What do you need right now?”</b>Then listen to the answer.</div>
   <div><b>“We’re both exhausted.”</b>Blame the season, not each other.</div>
   <div><b>“Let’s finish this at home.”</b>A promise, not an escape.</div>
  </div>
  <div class="try"><h4>Try this</h4>Agree on your pause word and repair phrases now, on Worksheet 5 (page {ref('ws5')}).</div>''',
     toc=(3, '8', 'Quick repair after an argument'))

page(head(PART[3], 'Chapter 9', 'Grief and loneliness during the season',
          'For many people, the holidays are tender. An empty chair, a strained family or simply distance can make the brightest season feel heavy.') + f'''
  <p>In the American Psychiatric Association’s 2025 poll, missing someone or grieving a loss was the most common holiday worry, named by 48%
  of adults, and 31% were worried about loneliness. Grief does not keep to a calendar. It can belong to a death, but also to a miscarriage,
  an estrangement, an illness, a divorce in the family, a move far from home, or a holiday that simply is not what it used to be.</p>
  <h3>If your partner is grieving</h3>
  <ul class="ticks">
   <li><b>Ask, do not assume.</b> “Would it help to talk about her today, or would you rather keep busy?” The answer may change hour by hour.</li>
   <li><b>Say the name.</b> Many grieving people long to hear their loved one remembered aloud.</li>
   <li><b>Lower the bar.</b> Fewer events, simpler meals, permission to leave early or skip something entirely.</li>
   <li><b>Make room for both feelings.</b> Joy and sadness can sit at the same table. Laughing does not betray the person who is missed.</li>
   <li><b>Protect them from careless comments,</b> and agree on a quiet signal for “I need to step out.”</li></ul>
  <h3>Ways to honor what is missing</h3>
  <p>Some couples light a candle, cook a loved one’s recipe, set out a photo, visit a meaningful place, or give to a cause in someone’s name.
  Others start a brand-new tradition, because the old one hurts too much right now. Any of these can be right.</p>
  <h3>When loneliness lives inside the relationship</h3>
  <p>Sometimes the loneliness is between the two of you: feeling unseen, or left to carry everything. Say it gently and specifically: “I’ve felt
  lonely this week, even with you right there. Could we have an evening just for us?” That is not an accusation. It is an invitation.</p>
  <div class="note"><b>Please take care.</b> Grief that brings thoughts of not wanting to be alive is a reason to reach out right away: call or
  text <b>988</b>, or chat at 988lifeline.org. And if sadness, numbness or hopelessness lasts for weeks, a licensed counselor or your doctor can
  help. Asking is a sign of strength.</div>''',
     toc=(3, '9', 'Grief and loneliness during the season'))

# ---------------------------------------------------------------- PART 4: plan
plan1 = [
 ('Day 1', 'The expectations talk', 'Thirty minutes, phones away. Each describe your ideal holiday, your must-haves and your dreads (Chapter 2, Worksheet 1).'),
 ('Day 2', 'Calendar night', 'Put every invitation, trip, event and work deadline on one shared calendar. Mark rest days first (Worksheet 2).'),
 ('Day 3', 'The money meeting', 'Agree your holiday number, divide it by category and person, and set your check-in rule (Chapter 4, Worksheet 3).'),
 ('Day 4', 'The family plan', 'Decide who you will see and when. Then each of you calls or messages your own family with the plan (Chapter 3).'),
 ('Day 5', 'Boundaries rehearsal', 'Name the two or three moments you most expect, choose your scripts and practice them aloud once (Chapter 5, Worksheet 4).'),
 ('Day 6', 'Divide the work', 'List hosting or travel jobs and give each one a single owner, including the thinking behind it (Chapter 6).'),
 ('Day 7', 'Date night', 'One rule: no holiday logistics. Talk about anything else. Remember you like each other (Chapter 7).'),
]
plan2 = [
 ('Day 8', 'Tender spots', 'Ask each other: “Is anything about this season hard for you this year?” Plan a small way to honor it (Chapter 9).'),
 ('Day 9', 'Calm kit', 'Pack for the hard moments: snacks, chargers, a playlist, your exit signal and a leaving time for each event.'),
 ('Day 10', 'Money check', 'Compare spending with your plan. Adjust without blame: move money between categories or trim a list.'),
 ('Day 11', 'Repair rehearsal', 'Agree your pause word and repair phrases. Decide where each of you will go to calm down (Chapter 8, Worksheet 5).'),
 ('Day 12', 'Say no to one thing', 'Each choose one task or event to drop, shrink or hand off. Use the time to rest.'),
 ('Day 13', 'Big-day huddle', 'Five minutes before a big event: “What do you need from me today?” Five minutes after: “What went well? Anything to repair?”'),
 ('Day 14', 'Look back, look ahead', 'Celebrate what worked, note what to change next year, and plan one thing to look forward to in January (Worksheet 6).'),
]


def plan_rows(rows):
    return ''.join(f'<tr><td class="d">{d}</td><td class="f">{f}</td><td>{t}</td></tr>' for d, f, t in rows)


page(head(PART[4], 'Chapter 10', 'A two-week holiday plan for couples',
          'Fifteen minutes a day, for fourteen days. Start whenever you get this book: the plan works from early December or a week before your first big event.') + f'''
  <p>Each day has one small focus. Some days take five minutes, some take thirty. If you miss a day, simply pick up where you left off; the
  order matters less than doing it together. Tick each day on the tracker on page {ref('ws5')}.</p>
  <h3 style="margin-top:8px">Week one: make the plan</h3>
  <table class="plan"><tr><th>Day</th><th>Focus</th><th>Together, do this</th></tr>{plan_rows(plan1)}</table>
  <div class="try"><h4>A tip for week one</h4>Hold your planning sessions at the same time each day, such as after dinner or with morning
  coffee, so they become a habit instead of another thing to schedule. Keep them short. End each one with something kind.</div>''',
     toc=(4, '10', 'A two-week holiday plan (week one)'), key='plan1')

page(head(PART[4], 'Chapter 10, continued', 'Week two: live the plan',
          'The planning is done. This week is about protecting each other while the season happens around you.') + f'''
  <table class="plan"><tr><th>Day</th><th>Focus</th><th>Together, do this</th></tr>{plan_rows(plan2)}</table>
  <h3>If the plan goes sideways</h3>
  <p>Something will not go as planned: a delayed flight, an illness, a family member who ignores every boundary you set. That is normal.
  When it happens, return to the three questions at the heart of this book:</p>
  <ol class="moves">
   <li><b>What is the feeling we chose for this season?</b> Does this decision move us toward it or away from it?</li>
   <li><b>Are we on the same side right now?</b> If not, take a break and repair before you decide anything else.</li>
   <li><b>What would we be glad we did, looking back in January?</b> Usually it is the kinder, simpler option.</li></ol>''',
     toc=(4, '10', 'Week two: live the plan'), key='plan2')

cards = [
 ('Favorite memory', 'What is your favorite holiday memory from childhood, and why does it stay with you?'),
 ('The feeling', 'If this season could feel one way, what word would you choose?'),
 ('Must-haves', 'What are two things that would make it feel like the holidays to you this year?'),
 ('Quiet dread', 'Is there anything about the coming weeks you are secretly dreading?'),
 ('Family', 'What do you love about my family? What is hard for you there?'),
 ('Support', 'How can I best support you when we are with your family, or with mine?'),
 ('Money', 'What did giving gifts mean in your home growing up?'),
 ('Rest', 'What does real rest look like for you, and how can I protect it?'),
 ('Missing someone', 'Is there someone you are missing this year? How would you like to remember them?'),
 ('Our tradition', 'What is one tradition we could start that belongs only to us?'),
 ('Proud moment', 'What is one thing we handled well together this year?'),
 ('Next year', 'What would you like our holidays to look like a year from now?'),
]
cg = ''.join(f'<div><i>{i + 1}</i><b>{a}</b>{b}</div>' for i, (a, b) in enumerate(cards))
page(head(PART[4], 'Conversation cards', 'Twelve questions for the two of you',
          'For long drives, quiet evenings and the waiting room at the airport. Take turns choosing a card. There are no wrong answers.') + f'''
  <div class="convos">{cg}</div>
  <h3>How to use the cards</h3>
  <ul class="ticks">
   <li><b>Print this page and cut along the edges,</b> or simply read a question aloud from the book.</li>
   <li><b>Listen more than you answer.</b> Ask one follow-up question before you share your own answer.</li>
   <li><b>Skip freely.</b> If a card feels too tender today, pass and choose another. You can come back to it.</li>
   <li><b>Notice the surprises.</b> Even couples who have been together for decades often learn something new.</li></ul>''',
     toc=(4, '✦', 'Conversation cards'), key='cards')

# ---------------------------------------------------------------- WORKSHEETS
must = ''.join(f'<tr><td class="n">{i}</td><td></td><td></td></tr>' for i in range(1, 4))
page(f'''<div class="kick">Worksheet 1 of 6</div><h2>Our holiday expectations</h2>
  <p class="wsintro">Fill in your column on your own first, then compare. Circle anything you both wrote. Talk about the differences with
  curiosity: ask about the meaning behind each wish.</p>
  <h3>Must-haves: what makes it feel like the holidays</h3>
  <table class="ruled"><tr><th></th><th style="width:47%">Me</th><th>My partner</th></tr>{must}</table>
  <h3>Dreads: what we are quietly worried about</h3>
  <table class="ruled"><tr><th></th><th style="width:47%">Me</th><th>My partner</th></tr>{must}</table>
  <h3>Traditions from our families</h3>
  <table class="ruled tight"><tr><th style="width:34%"></th><th style="width:33%">Keep</th><th>Let go, or change</th></tr>
   <tr><td class="lbl">From my family</td><td></td><td></td></tr><tr><td class="lbl">From my partner’s family</td><td></td><td></td></tr>
   <tr><td class="lbl">New, just for us</td><td></td><td></td></tr></table>
  <div class="two" style="margin-top:14px"><div class="fill" style="height:.95in"><b>The feeling we choose for this season</b></div>
   <div class="fill" style="height:.95in"><b>One thing we will say no to this year</b></div></div>''',
     toc=(5, 'W1', 'Our holiday expectations'), key='ws1')

cal = ''.join('<tr><td></td><td></td><td></td><td></td></tr>' for _ in range(10))
page(f'''<div class="kick">Worksheet 2 of 6</div><h2>Our holiday calendar and family plan</h2>
  <p class="wsintro">List every event, visit and trip, then mark your rest days and your time for the two of you. Write who will tell which
  family about the plan.</p>
  <table class="ruled tight"><tr><th style="width:16%">Date</th><th style="width:36%">Event, visit or trip</th><th style="width:20%">Who tells family</th><th>Leaving time / notes</th></tr>{cal}</table>
  <h3>Protected time</h3>
  <table class="ruled tight"><tr><td class="lbl" style="width:40%">Our date (no logistics allowed)</td><td></td></tr>
   <tr><td class="lbl">Our quiet evenings</td><td></td></tr><tr><td class="lbl">Rest days after travel or hosting</td><td></td></tr></table>
  <h3>For the family who sees us less this year</h3>
  <table class="ruled"><tr><td style="height:.7in"></td></tr></table>''',
     toc=(5, 'W2', 'Our holiday calendar and family plan'), key='ws2')

cats = ['Gifts', 'Travel', 'Food and hosting', 'Events and outings', 'Giving to causes', 'Cushion for surprises']
br = ''.join(f'<tr><td class="lbl">{c}</td><td>$</td><td>$</td><td></td></tr>' for c in cats)
gl = ''.join('<tr><td></td><td>$</td><td class="c"><span class="check"></span></td></tr>' for _ in range(8))
page(f'''<div class="kick">Worksheet 3 of 6</div><h2>Our holiday budget and gift list</h2>
  <p class="wsintro">Decide together, at a calm moment. Start with what you can comfortably afford. Estimates are fine. This is a
  conversation guide, not financial advice.</p>
  <table class="ruled tight"><tr><td class="lbl" style="width:45%">Our holiday number (total for the season)</td><td>$</td></tr>
   <tr><td class="lbl">Our check-in rule (“anything over $___ we talk first”)</td><td>$</td></tr></table>
  <h3>By category</h3>
  <table class="ruled tight"><tr><th style="width:34%">Category</th><th style="width:18%">Plan</th><th style="width:18%">Actual</th><th>Notes</th></tr>{br}</table>
  <h3>Gift list</h3>
  <table class="ruled tight"><tr><th style="width:62%">For whom, and idea</th><th style="width:20%">Budget</th><th class="c">Done</th></tr>{gl}</table>''',
     toc=(5, 'W3', 'Our holiday budget and gift list'), key='ws3')

sit = ''.join('<tr><td></td><td></td><td></td></tr>' for _ in range(4))
page(f'''<div class="kick">Worksheet 4 of 6</div><h2>Our boundaries and roles</h2>
  <p class="wsintro">Write the moments you most expect this year, agree what you will say and who will say it, then practice once aloud.
  Then divide hosting or travel jobs so each one has a single owner.</p>
  <h3>Moments we expect, and our scripts</h3>
  <table class="ruled"><tr><th style="width:30%">The moment</th><th style="width:48%">What we will say</th><th>Who says it</th></tr>{sit}</table>
  <table class="ruled tight" style="margin-top:10px"><tr><td class="lbl" style="width:40%">Our exit signal</td><td></td></tr>
   <tr><td class="lbl">Topics we will steer away from</td><td></td></tr></table>
  <h3>Hosting or travel: who owns what</h3>
  <table class="ruled tight"><tr><th style="width:50%">Job (including the thinking behind it)</th><th style="width:25%">Owner</th><th>By when</th></tr>
   {''.join('<tr><td></td><td></td><td></td></tr>' for _ in range(6))}</table>''',
     toc=(5, 'W4', 'Our boundaries and roles'), key='ws4')

g14 = ''.join(f'<div><span>{d}</span></div>' for d in range(1, 15))
page(f'''<div class="kick">Worksheet 5 of 6</div><h2>Our repair plan and 14-day tracker</h2>
  <p class="wsintro">Agree these while you are calm, so they are ready when you are not.</p>
  <table class="ruled tight"><tr><td class="lbl" style="width:42%">Our pause word or signal</td><td></td></tr>
   <tr><td class="lbl">Where I go to calm down</td><td></td></tr><tr><td class="lbl">Where my partner goes to calm down</td><td></td></tr>
   <tr><td class="lbl">We come back to talk after</td><td>at least 20 minutes, and before ____________</td></tr></table>
  <div class="two" style="margin-top:12px"><div class="fill" style="height:1.05in"><b>Repair phrases that work for me</b></div>
   <div class="fill" style="height:1.05in"><b>Repair phrases that work for my partner</b></div></div>
  <h3 style="margin-top:14px">Two-week plan tracker</h3>
  <p class="wsintro" style="margin-bottom:6px">Tick each day of the plan (pages {ref('plan1')}–{ref('plan2')}) and write one word about how it went.</p>
  <div class="grid14">{g14}</div>
  <h3 style="margin-top:14px">One kind thing my partner did this week</h3>
  <div class="fill lines" style="height:1.1in"></div>''',
     toc=(5, 'W5', 'Our repair plan and 14-day tracker'), key='ws5')

page(f'''<div class="kick">Worksheet 6 of 6</div><h2>After the holidays: our look back</h2>
  <p class="wsintro">Sit down together in the first week of January, once you have rested. Keep this page somewhere you will find it next
  autumn. Your future selves will thank you.</p>
  <div class="two"><div class="fill" style="height:1.3in"><b>What went well, that we want to repeat</b></div>
   <div class="fill" style="height:1.3in"><b>What we would change next year</b></div>
   <div class="fill" style="height:1.3in"><b>A moment we felt like a team</b></div>
   <div class="fill" style="height:1.3in"><b>Anything we still need to repair or talk through</b></div></div>
  <h3>Next year, we will…</h3>
  <table class="ruled tight"><tr><td class="lbl" style="width:40%">Spend the holidays with</td><td></td></tr>
   <tr><td class="lbl">Keep our holiday number around</td><td>$</td></tr><tr><td class="lbl">Start planning on</td><td></td></tr>
   <tr><td class="lbl">Keep this new tradition</td><td></td></tr></table>
  <h3>Something to look forward to in January</h3>
  <div class="fill lines" style="height:1.1in"></div>''',
     toc=(5, 'W6', 'After the holidays: our look back'), key='ws6')

# ---------------------------------------------------------------- sources
page(f'''<div class="kick">Sources</div><h2>Where the facts come from</h2>
  <span class="checked">Facts checked December 3, 2026</span>
  <p style="font-size:12px">I have kept statistics to a few well-sourced surveys and research summaries. Survey figures describe US adults in
  general, not couples specifically. The relationship ideas draw on the work of John and Julie Gottman and the Gottman Institute; where a
  figure comes from their books or institute rather than a single peer-reviewed paper, I have said so in the text.</p>
  <ol class="src">
   <li>American Psychological Association. <i>Even a joyous holiday season can cause stress for most Americans</i>. Press release and
    infographic, November 2023 (Harris Poll of 2,061 US adults, November 14–16, 2023). <span>apa.org</span></li>
   <li>American Psychiatric Association. <i>Americans More Anxious About the Holidays</i>. Healthy Minds Poll news release, November 18, 2025
    (Morning Consult poll of 2,203 US adults, November 4–5, 2025). <span>psychiatry.org</span></li>
   <li>John M. Gottman and Nan Silver. <i>The Seven Principles for Making Marriage Work</i>, revised edition (Harmony Books, 2015): perpetual
    problems (the 69% estimate), harsh start-up, repair attempts, and the “Four Horsemen.”</li>
   <li>The Gottman Institute. Articles on repair, managing conflict, flooding and physiological self-soothing (the guidance to pause for at
    least twenty minutes), and turning toward bids for connection. <span>gottman.com</span></li>
   <li>National Domestic Violence Hotline. Contact information: call 1-800-799-7233 (TTY 1-800-787-3224), text START to 88788, or chat
    online; free, confidential, 24/7. <span>thehotline.org</span></li>
   <li>988 Suicide &amp; Crisis Lifeline and the Substance Abuse and Mental Health Services Administration (SAMHSA). Call or text 988, or chat
    online, 24/7; Spanish-language support available. <span>988lifeline.org · samhsa.gov</span></li></ol>
  <div class="note"><b>About the examples.</b> The couples in this book (Maya and Jordan, Priya and Alex) are illustrative and
  fictional. Any resemblance to real people is coincidental. Phone numbers and services can change; if a number does not connect, search
  for the service by name.</div>''',
     toc=(6, '✦', 'Sources and facts checked'), key='sources')

# ---------------------------------------------------------------- closing
page(f'''<div class="kick">Until next week</div><h2>Same team, every season</h2>
  <p class="lead">If you have read this far, you have already done the most important thing: you chose to face this season together.</p>
  <p>Not everything will go to plan. Someone will be late, a dish will burn, a relative will say exactly the wrong thing, and one of you will
  probably snap at the other in a moment of tiredness. That is not failure. It is the holidays. What matters is what happens next: the pause,
  the repair, the hand reaching for the other hand.</p>
  <p>When the decorations come down, sit together with Worksheet 6 and look back at what you learned. Keep the habits that helped. The daily
  check-in, the protected date and the gentle start are worth keeping long after January.</p>
  <p>I will be back next week with another guide in this series. Until then, I hope your season holds some real rest, a few good laughs and
  at least one quiet moment that belongs only to the two of you.</p>
  <h3>Three habits to carry with you</h3>
  <ul class="ticks">
   <li><b>Decide together first,</b> then share the plan with everyone else.</li>
   <li><b>Ten minutes a day, phones down:</b> “How are you really doing? What do you need tomorrow?”</li>
   <li><b>Repair quickly:</b> “I’m sorry. Can we start over? I’m on your side.”</li></ul>
  <div class="ornament">✦ ✦ ✦</div>
  <div class="quote">“The holidays will test your plans. Let them also show you what a good team you are.”<span>Elena Brooks</span></div>
  <div class="legal"><b>Important.</b> This book offers general education about relationships. It is not counseling, and it is not medical,
  legal or financial advice. Every relationship is different; please use your own judgment, and for serious problems seek a licensed
  counselor or another qualified professional. If there is abuse, fear or controlling behavior in your relationship, contact the National
  Domestic Violence Hotline (US, free and confidential, 24/7): call 1-800-799-7233, text START to 88788, or visit thehotline.org. In a
  mental-health crisis, call or text 988. In an emergency, call 911. Facts checked December 3, 2026.<br><br>
  {AI} Her stories and examples are fictional. © 2026 App Planet USA. All rights reserved.
  For personal use only; please do not copy, share or resell this book.</div>''',
     toc=(6, '✦', 'Same team, every season'))

# ---------------------------------------------------------------- contents page
parts = dict(PART)
parts[0] = 'Before we begin'
toc_html, last = '', None
for part, label, title, n in TOC:
    if part != last:
        toc_html += f'<div class="part">{parts[part]}</div>'
        last = part
    toc_html += f'<div class="row"><span class="t"><i>{label}</i>{title}</span><span class="dots"></span><span class="pg">{n}</span></div>'
P[TOC_INDEX] = P[TOC_INDEX].replace('{{TOC}}', f'''<div class="kick">Inside this book</div><h2>Contents</h2>
  <div class="toc"><div class="row"><span class="t"><i>✦</i>A letter before we begin</span><span class="dots"></span><span class="pg">2</span></div>{toc_html}</div>''')

html = ''.join(P)
for k, v in NUM.items():
    html = html.replace('{{' + k + '}}', str(v))
assert not re.search(r'\{\{?[a-z]+[0-9]*\}\}?', html), 'unresolved reference'
assert not re.search(r'therap', html, re.I), 'banned word'
open(os.path.join(D, 'plan.html'), 'w', encoding='utf-8').write(
    f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}{EXTRA}</style></head><body>{html}</body></html>')
print('pages', len(P))
