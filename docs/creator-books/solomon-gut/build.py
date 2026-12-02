#!/usr/bin/env python3
"""Solomon Reed: Root & Gut, The Old Ways to a Happier Gut -> plan.html, then render.cjs -> solomon-root-and-gut.pdf.
One <section class="page"> per US Letter page. cover.jpg (same folder) is embedded full-bleed on the cover.
Cross-references are written as {{p:TOC label}} and resolved to page numbers at the end."""
import base64, os, re
D = os.path.dirname(os.path.abspath(__file__))
photo = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(D, 'cover.jpg'), 'rb').read()).decode()
TITLE = 'Root &amp; Gut'

P = []      # page html (without folio)
TOC = []    # (part, label, page_no)
def page(body, toc=None, part=None, cls=''):
    P.append((cls, body))
    if toc: TOC.append((part, toc, len(P)))

# a small sprig ornament used under a few headings
ORN = '''<svg class="orn" viewBox="0 0 120 18" aria-hidden="true"><path d="M2 9 H118" stroke="#c98a45" stroke-width="1"/>
 <g fill="#2e5a43"><ellipse cx="48" cy="5.5" rx="6" ry="2.6" transform="rotate(-25 48 5.5)"/><ellipse cx="48" cy="12.5" rx="6" ry="2.6" transform="rotate(25 48 12.5)"/>
 <ellipse cx="60" cy="4" rx="6.5" ry="2.8" transform="rotate(-40 60 4)"/><ellipse cx="60" cy="14" rx="6.5" ry="2.8" transform="rotate(40 60 14)"/>
 <ellipse cx="72" cy="5.5" rx="6" ry="2.6" transform="rotate(-25 72 5.5)"/><ellipse cx="72" cy="12.5" rx="6" ry="2.6" transform="rotate(25 72 12.5)"/></g>
 <circle cx="60" cy="9" r="2.6" fill="#c98a45"/></svg>'''

def lines(n):
    return '<div class="lines">' + '<div></div>' * n + '</div>'

# ================================================================ cover
page(f'''<img src="{photo}" alt=""><div class="cv">
  <div class="kick">Solomon Reed presents</div>
  <h1>Root &amp; Gut<br><em>The Old Ways to a Happier Gut</em></h1>
  <p class="sub">Time-tested foods, herbs and habits for everyday digestive comfort</p>
  <div class="rule"></div></div>
  <div class="aifoot">Solomon Reed is an AI-generated digital creator. Not medical advice. Always consult your physician.</div>''', cls='cover')

# ================================================================ welcome
page(f'''<div class="kick">A welcome</div><h2>Pull up a chair.</h2>{ORN}
  <p class="lead">I live in a log cabin high in the mountains, a good way past where the paved road gives out. The water comes from a spring
  above the house, the heat comes from a woodstove, and most of what I eat comes out of the garden, the root cellar or a crock on the kitchen
  shelf. It is a slow life, and I chose it on purpose.</p>
  <p>For most of my years I have been a student of the old ways with plants and food: the teas my grandmother brewed when a stomach was
  unsettled, the cabbage she packed into stoneware every fall, the bitter greens she picked in spring and the walk she took after supper
  no matter the weather. I have spent a lifetime reading, asking questions of older folks and tending my own garden. I want to be plain about
  one thing from the start: <b>I am not a doctor or a licensed practitioner of any kind.</b> I am a man who pays close attention, and I am
  sharing what tradition and common sense have taught me.</p>
  <p>Why the old ways? Because much of what our grandparents did around the table, they did for good reasons, even when they could not
  have named those reasons. They cooked from scratch, ate at regular hours, fermented what they could not eat fresh, wasted nothing and
  rarely hurried a meal. Modern research is still sorting out how the gut works, and it keeps circling back to some of those same habits.
  Tradition is not proof, and I will tell you where the evidence is thin. But it is a fine place to start.</p>
  <div class="pull">A happier gut is rarely about one special food or one special herb. It is about rhythm: what you eat, how you eat it, and how you live in between.</div>
  <h3>How to use this book</h3>
  <ul class="ticks">
   <li><b>Read the safety page first.</b> It tells you which signs need a doctor rather than a cup of tea.</li>
   <li><b>Take Parts 1 and 2 slowly.</b> Understanding how digestion works makes every later choice easier.</li>
   <li><b>Handle the herbs with respect.</b> Read each one's cautions, and check with your doctor and pharmacist before you try any of them.</li>
   <li><b>Cook the recipes, then follow the 21-day plan</b> at your own pace. Use the worksheets to notice what helps you.</li>
  </ul>
  <div class="grid3"><div class="box"><b>Foods</b><span>Fermented crocks, slow broth, bitter greens and the plain whole foods of the old pantry</span></div>
  <div class="box"><b>Herbs</b><span>Ten plants with long kitchen traditions, each with its cautions set out plainly</span></div>
  <div class="box"><b>Habits</b><span>Slow meals, regular hours, an after-supper walk and a 21-day plan to tie it together</span></div></div>
  <p class="sig">Your friend up the mountain, Solomon</p>''')

page('__TOC__')  # placeholder, filled at the end

# ================================================================ safety
page('''<div class="kick">Before anything else</div><h2>Read this first</h2>
  <p class="lead">This book shares traditional food and plant practices for everyday digestive comfort. It is <b>not medical advice</b>, and it
  cannot tell you what is causing your symptoms. Ongoing or severe digestive trouble deserves a proper medical check, not guesswork.</p>
  <div class="warnbox"><h3>See a doctor promptly if you notice any of these</h3>
  <div class="two" style="gap:0 22px"><ul class="dots" style="margin:0">
   <li>Blood in your stool, or black, tarry stools</li>
   <li>Weight loss you cannot explain</li>
   <li>Severe pain, or belly pain that keeps coming back</li>
   <li>Trouble swallowing, or food that feels stuck</li>
   <li>Vomiting that will not stop, or vomiting blood</li></ul>
   <ul class="dots" style="margin:0">
   <li>Fever together with belly pain</li>
   <li>Symptoms that wake you up at night</li>
   <li>Any change in your bowel habits or digestion that lasts more than a few weeks, especially if you are over 45</li>
   <li>Ongoing tiredness or paleness, which can be a sign of low iron</li></ul></div>
  <p style="font-size:12px;margin:8px 0 0"><b>Sudden, severe belly pain, vomiting blood, or chest pain is an emergency.</b> Call your local emergency number.</p></div>
  <div class="two stretch">
   <div class="parch"><h3>Herbs are not harmless just because they are natural</h3>
    <p>Plants used as remedies contain active substances. Some can interact with medicines, including <b>blood thinners</b>,
    <b>diabetes medicines</b> and <b>blood-pressure medicines</b>, and some can change how other pills are absorbed.</p>
    <p style="margin:0">Before you try any herb in this book, tell your doctor and your pharmacist everything you take, including vitamins,
    supplements and teas. The worksheet on page {{p:Herb safety check}} helps you keep track.</p></div>
   <div class="parch"><h3>Not for everyone</h3>
    <p>Do not use the herbal suggestions in this book without your doctor's approval if you:</p>
    <ul class="dots" style="margin:0"><li>are pregnant, trying to conceive or breastfeeding</li>
    <li>are caring for a child (children need a pediatrician's guidance)</li>
    <li>have kidney or liver disease, gallbladder trouble, or a heart condition</li>
    <li>take prescription medicines or are scheduled for surgery</li>
    <li>have food allergies, or allergies to plants such as ragweed</li></ul></div>
  </div>
  <div class="note"><p><b>A plain promise:</b> nothing in this book is meant to diagnose, treat or replace care for any disease. If something
  here makes you feel worse, stop, and talk to your doctor. Your doctor's advice comes before anything written on these pages.</p></div>''',
  toc='Read this first: safety', part='Getting started')

# ================================================================ part 1
P1 = 'Part 1 · Understanding your gut'
page(f'''<div class="kick">{P1}</div><h2>How digestion works, step by step</h2>
  <p class="lead">Digestion is the long, patient work of turning a meal into something your body can use. It begins before the first bite and
  ends many hours later. Here is the journey in plain language.</p>
  <ul class="journey">
   <li><i>1</i><b>The senses and the mouth</b><span>The sight and smell of food prompt the mouth to water and the stomach to prepare. Chewing
   breaks food into small pieces, and saliva begins to break down starches. The better you chew, the less work is left for everything downstream.</span></li>
   <li><i>2</i><b>The esophagus</b><span>Swallowing sends food down a muscular tube to the stomach. Waves of muscle movement carry it along,
   and a ring of muscle at the bottom closes to keep stomach contents from rising back up. When that ring relaxes at the wrong time, we feel heartburn.</span></li>
   <li><i>3</i><b>The stomach</b><span>The stomach churns food with acid and enzymes that begin to break down protein, and it releases
   the mixture slowly, a little at a time. A large or very rich meal simply takes longer to move on.</span></li>
   <li><i>4</i><b>The small intestine</b><span>This is where most nourishment is absorbed. Bile from the liver and gallbladder helps handle fats,
   and juices from the pancreas break down proteins, fats and starches. Its lining is folded into countless tiny finger-like projections
   that give it an enormous surface for absorbing what you eat.</span></li>
   <li><i>5</i><b>The large intestine</b><span>What remains, much of it fiber, moves into the colon. Here water is drawn back into the body,
   and the gut's resident microbes ferment fiber that we cannot digest on our own. The leftovers become stool.</span></li>
   <li><i>6</i><b>Out the other end</b><span>How long the whole trip takes varies a great deal from person to person, and even from week to week.
   What matters most is what is normal for you, and noticing when that changes.</span></li>
  </ul>
  <div class="two stretch" style="margin-top:4px">
   <div class="card"><h3>What is "normal"?</h3><p style="margin:0">Less uniform than most people think. Doctors commonly describe anything from
   about three bowel movements a day to three a week as within the usual range, as long as it is comfortable and fairly steady for you. Some gas
   every day is a normal part of digestion, especially after beans, onions and other fiber-rich foods.</p></div>
   <div class="card"><h3>When to pay attention</h3><p style="margin:0">A <b>change</b> is more telling than any single number: new constipation or
   looseness that lasts, new pain, or any of the warning signs on page {{p:Read this first: safety}}. Those deserve a doctor's visit,
   not a home remedy. Your food and symptom journal can help you describe what has changed.</p></div>
  </div>
  <div class="note"><p><b>Worth remembering:</b> every step depends on the one before it. Calm eating and good chewing make the stomach's job
  easier; enough fiber and water keep the last stretch moving comfortably.</p></div>''',
  toc='How digestion works, step by step', part=P1)

page(f'''<div class="kick">{P1}</div><h2>The garden within: microbes and fiber</h2>
  <p class="lead">Your large intestine is home to a vast community of bacteria and other microbes, often called the <b>gut microbiome</b>.
  I think of it as a garden: what you plant, and how you tend it, shapes what grows.</p>
  <p>These microbes are not invaders. Most live with us peaceably, and many do useful work. When they ferment fiber, they produce compounds
  called short-chain fatty acids, which help nourish the cells lining the colon. Researchers are also studying how the microbiome may relate
  to immunity, mood and metabolism.</p>
  <div class="parch" style="margin:4px 0 12px"><p style="margin:0"><b>An honest word about the science.</b> Research on the microbiome is young and still evolving.
  Scientists have learned a great deal, but they cannot yet say exactly what a "healthy" microbiome looks like for any one person, and many
  bold claims you will see online run well ahead of the evidence. What does seem consistent is this: a varied diet with plenty of plant
  foods tends to support a more varied community of microbes.</p></div>
  <h3>Fiber: the food your microbes eat</h3>
  <p>Fiber is the part of plant foods we cannot fully digest. It comes in two broad kinds, and most plants contain some of each.</p>
  <div class="two stretch">
   <div class="card"><h3>Soluble fiber</h3><p>Dissolves in water to form a soft gel. It helps make stool softer and is readily fermented by gut microbes.</p>
    <p style="margin:0"><b>Found in:</b> oats, barley, beans, lentils, apples, pears, citrus, carrots, flaxseed.</p></div>
   <div class="card"><h3>Insoluble fiber</h3><p>Does not dissolve. It adds bulk and helps move things along, a little like a broom.</p>
    <p style="margin:0"><b>Found in:</b> whole-wheat bread, brown rice, nuts, seeds, the skins of fruits and vegetables, leafy greens.</p></div>
  </div>
  <h3>Going slow with fiber</h3>
  <ul class="ticks">
   <li><b>Add it gradually,</b> over a few weeks. A sudden jump often brings gas and bloating while your gut adjusts.</li>
   <li><b>Drink water alongside it.</b> Fiber works best with enough fluid; without it, it can make constipation worse.</li>
   <li><b>Aim for variety</b> rather than one "super" fiber food. Different fibers feed different microbes.</li>
  </ul>
  <div class="pull">Feed the garden you want to grow. Variety on the plate tends to mean variety in the gut.</div>
  <p class="small">General guidelines suggest that most adults need roughly 25 to 38 grams of fiber a day, depending on age and sex, and many
  people eat far less. If you have a bowel condition, ask your doctor or a registered dietitian how much fiber is right for you.</p>''',
  toc='Microbes and fiber', part=P1)

page(f'''<div class="kick">{P1}</div><h2>Water, nerves, sleep and stress</h2>
  <p class="lead">The gut does not work alone. It answers to how much you drink, how well you sleep and how settled your mind is. The old
  folks knew this without the vocabulary: "Don't eat when you're upset," my grandmother used to say.</p>
  <h3>Water</h3>
  <p>Your gut uses a great deal of fluid to do its work, and the colon draws water back from what passes through it. When you are short on
  fluids, stool tends to become hard and slow. There is no single number that suits everyone; drink to thirst, drink more in heat or when
  you are active, and take pale-yellow urine as a reasonable everyday sign. Soups, fruit and vegetables count too. If your doctor has asked
  you to limit fluids, follow that advice.</p>
  <h3>The gut–brain connection</h3>
  <p>The digestive tract has its own large network of nerves, sometimes called the "second brain," and it is in constant conversation with
  the brain in your head, partly through a long nerve called the vagus nerve. Messages travel both ways. That is why nerves can bring
  "butterflies," why worry can send some people running to the bathroom and others into a stubborn stillness, and why an unsettled gut
  can sour your mood. Researchers are also exploring how gut microbes might take part in this conversation; that work is promising but early.</p>
  <h3>Rest and digest</h3>
  <p>Your body has two broad gears. Under stress, it prepares for action, and digestion is pushed to the back of the line. When you are calm,
  the "rest and digest" side takes over, and the gut gets its share of attention. A rushed meal eaten standing up, with a worried mind,
  asks your stomach to work in the wrong gear.</p>
  <div class="two stretch">
   <div class="card"><h3>Sleep</h3><p style="margin:0">The gut keeps time with the rest of the body. Short or irregular sleep often goes hand in
   hand with cravings, irregular meals and a touchier stomach. Steady bed and wake times help, and so does finishing your last meal two to three
   hours before you lie down, which many people with heartburn find helpful.</p></div>
   <div class="card"><h3>Stress</h3><p style="margin:0">You cannot remove every worry, but you can give your gut quieter moments: a few slow breaths
   before eating, a walk outdoors, time with people you love, work done with your hands. If stress, low mood or anxiety are weighing on you,
   say so to your doctor; that is part of your health, too.</p></div>
  </div>
  <div class="pull">My grandmother's rule for the table: sit down, slow down, and never eat in a temper.</div>''',
  toc='Water, nerves, sleep and stress', part=P1)

# ================================================================ part 2
P2 = 'Part 2 · The old-fashioned pantry'
page(f'''<div class="kick">{P2}</div><h2>Crocks and jars: traditional fermented foods</h2>
  <p class="lead">Long before refrigerators, people kept food by fermenting it. Friendly bacteria and yeasts turned cabbage sour, milk tangy and
  flour into bread that rose. Nearly every culture on earth has its own versions.</p>
  <p>Many fermented foods carry living microbes when you eat them. One small study published in 2021 found that adults who ate several
  servings of fermented foods a day for ten weeks ended up with a more varied mix of gut microbes. That is an encouraging early finding, not
  a final word, and fermented foods are best thought of as good, traditional food rather than medicine.</p>
  <table class="tbl"><tr><th style="width:17%">Food</th><th style="width:38%">What it is</th><th>What to look for</th></tr>
   <tr><td><b>Sauerkraut</b></td><td>Shredded cabbage and salt, left to ferment in its own brine. A staple of Central and Eastern Europe.</td>
    <td>Refrigerated and labeled "raw" or "unpasteurized." Shelf-stable jars and cans have been heated, so their cultures are no longer alive.</td></tr>
   <tr><td><b>Kefir</b></td><td>A tangy, drinkable fermented milk from the Caucasus Mountains, made with a culture of bacteria and yeasts.</td>
    <td>Plain, unsweetened kefir. Many people who find milk hard to digest tolerate kefir better, but not everyone does.</td></tr>
   <tr><td><b>Yogurt</b></td><td>Milk fermented with bacteria until it thickens. Eaten in many forms around the world for thousands of years.</td>
    <td>Plain yogurt with "live and active cultures" on the label. Add your own fruit; flavored kinds often carry a lot of added sugar.</td></tr>
   <tr><td><b>Kimchi</b></td><td>Korea's fermented vegetables, usually napa cabbage and radish, seasoned with garlic, ginger and chili.</td>
    <td>Refrigerated kimchi. It can be spicy and salty, so start with a spoonful alongside a meal.</td></tr>
   <tr><td><b>Sourdough</b></td><td>Bread leavened by a wild "starter" of yeasts and bacteria rather than commercial yeast.</td>
    <td>A true sourdough with a slow rise. Baking ends the living cultures, but the long fermentation changes the dough, and some people find it
    sits more easily. It still contains gluten and is <b>not safe for people with celiac disease</b>.</td></tr>
  </table>
  <h3>A few cautions</h3>
  <ul class="ticks">
   <li><b>Start small.</b> A forkful or a few spoonfuls a day is plenty at first. Too much too soon can bring gas and bloating.</li>
   <li><b>Mind the salt.</b> Sauerkraut and kimchi can be high in sodium, which matters if you are watching your blood pressure.</li>
   <li><b>Ask first</b> if your immune system is weakened by illness or medicines, or if you have been told to avoid foods high in histamine.</li>
  </ul>''',
  toc='Traditional fermented foods', part=P2)

page(f'''<div class="kick">{P2}</div><h2>Broth, bitter greens and how our grandparents ate</h2>
  <div class="two stretch" style="margin-top:2px">
   <div class="card"><h3>Bone broth</h3><p>Every frugal kitchen once kept a pot simmering with bones and vegetable ends. Broth is warm, easy to sip
   and gently filling, and it offers fluid, a little protein and a lot of comfort when your appetite is low.</p>
   <p style="margin:0">You will read big promises about what broth can do for the gut lining. The research does not support those claims.
   Enjoy it for what it is: good, nourishing, old-fashioned food. Store-bought broth can be very salty, so read the label.</p></div>
   <div class="card"><h3>Bitter greens</h3><p>Dandelion, mustard and turnip greens, chicory, endive, radicchio and arugula have long been eaten in
   spring and before meals. Many traditions hold that a bitter taste "wakes up" the appetite and digestion. Whatever the reason, these greens
   bring fiber, folate and other nutrients to the table.</p>
   <p style="margin:0"><b>Note:</b> leafy greens are rich in vitamin K. If you take warfarin, keep your intake steady from week to week and talk
   to your doctor before changing it.</p></div>
  </div>
  <h3>Fiber-rich whole foods</h3>
  <p>The old pantry was built on foods that came in their own wrappers: dried beans and peas, oats and cornmeal, barley, potatoes and sweet
  potatoes with the skins on, onions and garlic, cabbages, carrots and other roots, apples and pears from the cellar, nuts gathered in the fall.
  These are the foods that feed the garden within.</p>
  <h3>How grandparents ate</h3>
  <table class="tbl"><tr><th style="width:30%">The old habit</th><th>Why it still makes sense</th></tr>
   <tr><td><b>Meals at set times</b></td><td>The gut thrives on routine. Regular meals help appetite and bowel habits settle into a rhythm.</td></tr>
   <tr><td><b>Cooking from scratch</b></td><td>You know what went into the pot, with less added sugar, salt and highly processed ingredients.</td></tr>
   <tr><td><b>Sitting down together</b></td><td>Company slows us down, and slower eating means better chewing and a calmer stomach.</td></tr>
   <tr><td><b>Eating with the seasons</b></td><td>Fresh greens in spring, vegetables in summer, roots and preserves in winter: natural variety all year.</td></tr>
   <tr><td><b>Nothing wasted</b></td><td>Peels for broth, extra cabbage for kraut, stale bread for soup. Thrift and good digestion often walked together.</td></tr>
   <tr><td><b>Sweets for special days</b></td><td>Dessert was for Sunday, not every evening. Most meals were plain, filling and modest in sugar.</td></tr>
  </table>
  <p class="small" style="margin-top:8px">Old ways were not perfect. Many were heavy on salt and lard, and food was often scarce. Keep what served
  people well and leave the rest.</p>''',
  toc='Broth, bitter greens and whole foods', part=P2)

# ================================================================ part 3: herbs
P3 = 'Part 3 · Herbs with long traditions'
page(f'''<div class="kick">{P3}</div><h2>Using herbs wisely</h2>
  <p class="lead">I grow a few of these plants beside my cabin and buy the rest from people I trust. I have great respect for them, and
  respect means knowing their limits as well as their gifts.</p>
  <p>The herbs on the following pages have long histories of use for everyday digestive comfort in kitchens around the world. For a few,
  some small studies suggest a possible benefit; for most, the support comes from tradition rather than strong modern research. None of them
  can fix a medical problem, and none is a substitute for seeing a doctor about symptoms that persist.</p>
  <h3>Ten old rules for using herbs</h3>
  <ol class="dots" style="padding-left:20px">
   <li><b>Check with your doctor and pharmacist first,</b> especially if you take any medicine. Use the worksheet on page {{p:Herb safety check}}.</li>
   <li><b>Start with food amounts.</b> A cup of tea or a spice in your cooking is very different from a concentrated capsule or extract.</li>
   <li><b>Try one herb at a time,</b> for a short while, so you can tell what agrees with you and what does not.</li>
   <li><b>Read every caution</b> under "Who should avoid it" and "Possible interactions" before you begin.</li>
   <li><b>Buy from reputable sources.</b> For supplements, look for a third-party testing seal (such as USP or NSF) on the label.</li>
   <li><b>Stop if something feels wrong:</b> a rash, swelling, itching, worse stomach upset or anything unusual. Get help for any trouble breathing.</li>
   <li><b>Do not forage unless you are certain.</b> Some poisonous plants look like harmless ones. Never pick near roads or sprayed lawns.</li>
   <li><b>Keep remedies away from children,</b> and do not give herbs to a child without a pediatrician's advice.</li>
   <li><b>Never take essential oils by mouth</b> unless they are in a product made for that purpose and your doctor agrees.</li>
   <li><b>Tell every doctor you see</b> what herbs and supplements you use, including before any surgery.</li>
  </ol>
  <div class="warnbox" style="margin-top:12px"><h3>Plants to leave on the shelf</h3>
  <p style="font-size:12.2px;margin:0">Some plants with old reputations are simply not safe to swallow. <b>Comfrey</b>, <b>coltsfoot</b> and
  <b>borage</b> contain substances that can damage the liver. <b>Pennyroyal</b> is poisonous. Strong herbal laxatives such as <b>senna</b>
  and <b>cascara</b>, sometimes blended into teas that make grand promises, are not meant for regular use. Old does not always mean safe.</p></div>''',
  toc='Using herbs wisely', part=P3)

def herb(name, latin, use, prep, avoid, inter):
    return f'''<div class="herb"><div class="hd"><b>{name}</b><span>{latin}</span></div><div class="bd">
     <div><u>Traditional use</u>{use}</div><div><u>How it's usually prepared</u>{prep}</div>
     <div class="care"><u>Who should avoid it</u>{avoid}</div><div class="care"><u>Possible interactions</u>{inter}</div></div></div>'''

page(f'''<div class="kick">{P3}</div><h2>Ginger, peppermint and chamomile</h2>
  {herb('Ginger', 'Zingiber officinale · the root (rhizome)',
   'One of the oldest kitchen remedies in Asia and beyond, traditionally used to settle queasiness and to warm the stomach. Small studies suggest ginger may ease some kinds of nausea.',
   'A few thin slices of fresh root simmered in water for 10 minutes; grated into stir-fries, soups and stews.',
   'Ask your doctor first if you are pregnant, have gallstones, or are scheduled for surgery. Large amounts can cause heartburn.',
   'May add to the effect of <b>blood thinners</b> and of <b>diabetes medicines</b> in larger amounts. Food amounts are generally considered low-risk.')}
  {herb('Peppermint', 'Mentha × piperita · the leaf',
   'Traditionally used to relieve gas and that over-full, bloated feeling after meals. Small clinical studies suggest coated peppermint-oil capsules may ease some bowel discomfort.',
   'A tea of 1 to 2 teaspoons dried leaf (or a handful of fresh) steeped in just-boiled water for 5 to 10 minutes.',
   '<b>Not for people with heartburn or reflux</b> (GERD) or a hiatal hernia: it relaxes the valve at the top of the stomach and can make burning worse. Keep peppermint oil away from the faces of babies and young children.',
   'Acid-reducing medicines can make coated peppermint-oil capsules dissolve too early. Peppermint oil may affect how some prescription medicines are processed; ask your pharmacist.')}
  {herb('Chamomile', 'Matricaria chamomilla · the flowers',
   'A gentle evening tea used for generations to soothe an unsettled stomach and help the body wind down before sleep.',
   'A tea of 1 to 2 teaspoons dried flowers, covered and steeped for 5 to 10 minutes. Covering the cup keeps the aroma in.',
   '<b>Anyone allergic to ragweed</b>, daisies, marigolds or chrysanthemums, which belong to the same plant family. Ask first if pregnant or breastfeeding.',
   'May add to drowsiness from <b>sedatives</b> and sleep aids, and may interact with <b>blood thinners</b> such as warfarin.')}''',
  toc='Ginger, peppermint and chamomile', part=P3, cls='roomy')

page(f'''<div class="kick">{P3}</div><h2>Fennel, licorice and slippery elm</h2>
  {herb('Fennel', 'Foeniculum vulgare · the seeds',
   'Seeds chewed after meals in India and the Mediterranean, and brewed as a tea, traditionally to ease gas and freshen the breath.',
   'Half a teaspoon of seeds chewed after a meal, or 1 teaspoon lightly crushed and steeped in hot water for 10 minutes.',
   'Anyone allergic to celery, carrots or mugwort. Fennel contains plant compounds that act a little like estrogen, so avoid concentrated amounts if pregnant or if you have a hormone-sensitive condition. Ask a pediatrician before giving it to a baby.',
   'May interact with <b>estrogen-containing medicines</b>, including some birth control pills, and with certain antibiotics. Use food amounts, not fennel oil.')}
  {herb('Licorice root, as DGL', 'Glycyrrhiza glabra · the root',
   'Used for centuries in Europe and Asia as a soothing, coating herb for the stomach. Today most people use <b>DGL</b> (deglycyrrhizinated licorice), which has most of the glycyrrhizin removed.',
   'DGL usually comes as chewable tablets taken before meals, following the label. Whole licorice root tea is a different thing; see the cautions.',
   '<b>Whole licorice can raise blood pressure</b> and lower potassium, sometimes dangerously, especially with regular use. Avoid it if you have high blood pressure, heart or kidney disease, or low potassium, and avoid all licorice during pregnancy.',
   'Whole licorice can interact with <b>blood-pressure medicines</b>, water pills (diuretics), digoxin, steroid medicines and blood thinners. Ask your doctor even about DGL.')}
  {herb('Slippery elm', 'Ulmus rubra · the inner bark',
   'A North American folk remedy. The powdered inner bark becomes a smooth, slippery gel in water, traditionally used to coat and soothe the throat and stomach.',
   'One teaspoon of powder stirred into warm water or oatmeal to make a thin gruel. Slippery elm trees are under pressure in the wild, so buy from responsible sources.',
   'Avoid during pregnancy and breastfeeding, since safety has not been established. Ask first if you have a bowel condition or trouble swallowing.',
   'Its coating may slow how your body absorbs <b>medicines</b>. Take it at least two hours apart from any medicine or supplement.')}''',
  toc='Fennel, licorice and slippery elm', part=P3, cls='roomy')

page(f'''<div class="kick">{P3}</div><h2>Soothing roots and warming spices</h2>
  {herb('Marshmallow root', 'Althaea officinalis · the root',
   'A cousin of the hollyhock, not the campfire sweet. Like slippery elm, its root makes a soothing gel and has traditionally been used for an irritated throat and stomach.',
   'A cold infusion: 1 to 2 teaspoons of dried root soaked in cool water for a few hours or overnight, then strained.',
   'Ask first if pregnant, breastfeeding or scheduled for surgery.',
   'Take it at least two hours apart from <b>medicines</b>, which it may slow. It may lower blood sugar, so ask first if you take <b>diabetes medicines</b>.')}
  {herb('Dandelion', 'Taraxacum officinale · leaf and root',
   'A bitter spring tonic in many folk traditions, eaten to "wake up" the appetite and digestion. The roasted root has long been brewed as a coffee-like drink.',
   'Young leaves eaten as greens; dried root simmered for 10 minutes as a tea. Pick only from unsprayed ground, far from roads.',
   'People allergic to ragweed or daisies, and anyone with <b>gallbladder trouble or gallstones</b>, a blocked bile duct, or kidney problems.',
   'May interact with <b>water pills</b> (diuretics), lithium, some antibiotics and <b>diabetes medicines</b>. The leaves are rich in potassium and vitamin K.')}
  {herb('Cinnamon', 'Cinnamomum species · the bark',
   'A warming spice long used in cooking to comfort the stomach and ease gas after heavy meals.',
   'A pinch in oatmeal, baking or stews, or a stick simmered in tea. Ceylon ("true") cinnamon contains far less coumarin than common cassia.',
   'People with <b>liver disease</b> should avoid large amounts of cassia cinnamon, which contains coumarin. Keep to food amounts.',
   'In supplement amounts it may lower blood sugar along with <b>diabetes medicines</b>. Avoid concentrated cinnamon products unless your doctor agrees.')}
  {herb('Turmeric', 'Curcuma longa · the root (rhizome)',
   'A golden root at the heart of South Asian cooking, used for centuries in traditional systems for digestive comfort.',
   'In curries, soups and rice, often with black pepper and a little fat. Food amounts are a world apart from high-dose capsules.',
   'People with <b>gallbladder disease or gallstones</b>, or with iron deficiency. Avoid supplements if pregnant. Rare liver problems have been reported with concentrated supplements.',
   'Supplements may add to the effect of <b>blood thinners</b> and <b>diabetes medicines</b>, and may interfere with some other drugs. Stop before surgery.')}''',
  toc='Marshmallow, dandelion, cinnamon and turmeric', part=P3)

# ================================================================ part 4: recipes
P4 = 'Part 4 · From my kitchen'
page(f'''<div class="kick">{P4}</div><h2>A simple crock of sauerkraut</h2>
  <p class="lead">Every fall my grandmother filled a stoneware crock with cabbage and salt, and we ate from it all winter. You need nothing fancy:
  a cabbage, salt, a clean jar and a little patience.</p>
  <div class="meta"><span>Makes about 1 quart</span><span>Hands-on: 30 minutes</span><span>Ferments: 1 to 4 weeks</span></div>
  <div class="recipe">
   <div class="ing"><h3>You will need</h3><ul>
    <li>1 medium head green cabbage, about 2 lb (900 g)</li>
    <li>4 teaspoons (about 20 g) non-iodized salt, such as pickling, canning or sea salt</li>
    <li>Optional: 1 teaspoon caraway seeds, or a grated carrot</li>
    <li>A clean 1-quart wide-mouth glass jar</li>
    <li>A weight: a small clean jar or a zip-top bag of salt water that fits inside the mouth</li></ul></div>
   <div><ol class="steps">
    <li><b>Prepare.</b> Wash your hands, jar and tools well. Peel off two outer cabbage leaves and set them aside. Quarter the cabbage, cut out the core and slice it thinly.</li>
    <li><b>Salt and squeeze.</b> In a large bowl, sprinkle the salt over the cabbage. Massage and squeeze it with clean hands for 5 to 10 minutes, until it softens and a pool of liquid forms. Stir in the caraway if using.</li>
    <li><b>Pack.</b> Press the cabbage into the jar a handful at a time, tamping it down firmly. Pour in all the liquid from the bowl. Fold a reserved leaf on top and set your weight on it.</li>
    <li><b>Keep it under.</b> The cabbage must stay below the brine. If there is not enough liquid after a day, top it up with brine made from 1 teaspoon salt dissolved in 1 cup water.</li>
    <li><b>Wait.</b> Cover loosely, or use a fermentation lid, so gas can escape. Set the jar on a plate, out of direct sun, at cool room temperature (about 60 to 72°F). Press it down once a day.</li>
    <li><b>Taste.</b> Start tasting after about a week with a clean fork. When it is as sour as you like, usually 1 to 4 weeks, put on a lid and refrigerate. It keeps for months in the cold.</li></ol></div>
  </div>
  <div class="two stretch" style="margin-top:10px">
   <div class="parch"><h3>Normal and fine</h3><p style="margin:0">Bubbles, cloudy brine and a sour, pickle-like smell are signs fermentation is working.
   A thin, flat white film on the surface is usually a harmless yeast: skim it off and make sure the cabbage is still under the brine.</p></div>
   <div class="warnbox" style="margin:0"><h3>Throw it out if…</h3><p style="font-size:12px;margin:0">you see fuzzy mold, or pink, black or
   blue spots, or the kraut turns slimy or smells rotten rather than sour. <b>When in doubt, throw it out.</b> Begin by eating a forkful a day.</p></div>
  </div>
  <h3>Notes from the root cellar</h3>
  <ul class="ticks">
   <li><b>Weigh your salt if you can.</b> Salts differ in grain size, so a spoonful of one is not a spoonful of another. Aim for about 2 percent of the cabbage's weight: 20 g of salt for 1 kg of cabbage.</li>
   <li><b>Choose a firm, fresh cabbage.</b> Fresh heads give up their juice more easily and make a crisper kraut.</li>
   <li><b>Cooler is slower.</b> In a cool room, kraut ferments slowly and stays crunchy; in a warm one it sours fast and can turn soft.</li>
   <li><b>Watch the salt in your diet.</b> If you are limiting sodium, think of kraut as a condiment, and ask your doctor how much is sensible.</li>
  </ul>''',
  toc='A simple crock of sauerkraut', part=P4)

page(f'''<div class="kick">{P4}</div><h2>A warm cup and a cool bowl</h2>
  <div class="rtitle">Ginger-fennel tea</div>
  <div class="meta"><span>Makes 2 cups</span><span>15 minutes</span><span>Check the herb cautions first</span></div>
  <div class="recipe">
   <div class="ing"><h3>You will need</h3><ul>
    <li>A 1-inch piece of fresh ginger, thinly sliced (no need to peel)</li>
    <li>1 teaspoon fennel seeds, lightly crushed</li>
    <li>2½ cups water</li>
    <li>Optional: a squeeze of lemon, a little honey</li></ul></div>
   <div><ol class="steps">
    <li>Put the ginger and water in a small pot, cover and bring to a gentle simmer. Simmer for 10 minutes.</li>
    <li>Turn off the heat, add the crushed fennel seeds, cover again and steep for 5 to 10 minutes.</li>
    <li>Strain into cups. Add lemon or honey if you like. Sip slowly, after a meal or whenever you want something warm.</li></ol>
    <p class="small" style="margin-top:6px">Crushing fennel seeds under the flat of a knife releases their sweet, anise-like flavor. Never give honey to a baby under one year old.
    If ginger or fennel is not suitable for you (see pages {{p:Ginger, peppermint and chamomile}} and {{p:Fennel, licorice and slippery elm}}),
    a cup of plain warm water with lemon is a fine ritual on its own.</p></div>
  </div>
  <div class="divider"></div>
  <div class="rtitle">Overnight oats with kefir</div>
  <div class="meta"><span>Serves 1</span><span>5 minutes, then overnight</span></div>
  <div class="recipe">
   <div class="ing"><h3>You will need</h3><ul>
    <li>½ cup old-fashioned rolled oats</li>
    <li>½ cup plain unsweetened kefir</li>
    <li>¼ cup milk or water</li>
    <li>1 tablespoon ground flaxseed or chia seeds</li>
    <li>A pinch of cinnamon</li>
    <li>To top: berries or a grated apple or pear, and a few chopped walnuts</li></ul></div>
   <div><ol class="steps">
    <li>In a jar or bowl, stir together the oats, kefir, milk or water, flaxseed or chia, and cinnamon.</li>
    <li>Cover and refrigerate overnight, or for at least 6 hours. The oats soften and the mixture thickens.</li>
    <li>In the morning, stir, loosen with a splash of milk if needed, and add your fruit and nuts.</li></ol>
    <p class="small" style="margin-top:6px">This bowl brings together soluble fiber from the oats and seeds, a fermented food in the kefir, and fruit with its skin on.
    If you are new to fiber, start with half the flaxseed and drink a glass of water with breakfast. Plain yogurt works in place of kefir.</p>
    <p class="small" style="margin:0">Use certified gluten-free oats if you need to avoid gluten.</p></div>
  </div>
  <div class="two stretch" style="margin-top:14px">
   <div class="parch"><h3>Other warm cups</h3><p style="margin:0"><b>Evening:</b> chamomile alone, steeped covered, if you have no ragweed allergy.
   <b>After a heavy meal:</b> peppermint, but not if you have heartburn. <b>Simplest of all:</b> a mug of warm broth or hot water with a slice of lemon.</p></div>
   <div class="parch"><h3>Bowl variations</h3><p style="margin:0"><b>Winter:</b> warm the soaked oats gently on the stove; do not boil the kefir.
   <b>Autumn:</b> grated apple, a pinch more cinnamon and toasted pumpkin seeds. <b>Summer:</b> whatever berries are ripe, with a spoon of plain yogurt on top.</p></div>
  </div>''',
  toc='Ginger-fennel tea and overnight oats', part=P4)

page(f'''<div class="kick">{P4}</div><h2>A pot of broth and a bowl of greens</h2>
  <div class="rtitle">Simple bone broth</div>
  <div class="meta"><span>Makes about 2 quarts</span><span>Simmers: 4 to 12 hours</span><span>Freezes well</span></div>
  <div class="recipe">
   <div class="ing"><h3>You will need</h3><ul>
    <li>2 to 3 lb bones: a roast-chicken carcass, chicken backs and wings, or beef soup bones</li>
    <li>1 onion, 2 carrots and 2 celery stalks, roughly chopped (or saved vegetable trimmings)</li>
    <li>2 bay leaves and a few peppercorns</li>
    <li>1 tablespoon apple cider vinegar</li>
    <li>About 3 to 4 quarts cold water</li></ul></div>
   <div><ol class="steps">
    <li>For deeper flavor, roast raw bones on a tray at 400°F for 30 to 40 minutes, until browned.</li>
    <li>Put everything in a large pot and cover with cold water. Many traditional cooks add the splash of vinegar.</li>
    <li>Bring slowly to a bare simmer, skim off any foam, and keep it barely bubbling, partly covered: about 4 to 6 hours for chicken, up to 12 for beef. Top up with water if needed.</li>
    <li>Strain, then <b>cool quickly</b>: divide into shallow containers and refrigerate within two hours. Lift off the fat once chilled.</li>
    <li>Keep in the refrigerator up to 4 days, or freeze for a few months. Bring to a boil before using. Salt it in the bowl, to taste.</li></ol></div>
  </div>
  <div class="divider"></div>
  <div class="rtitle">Bitter-greens salad with apple and walnuts</div>
  <div class="meta"><span>Serves 2</span><span>15 minutes</span></div>
  <div class="recipe">
   <div class="ing"><h3>You will need</h3><ul>
    <li>4 cups mixed bitter greens: dandelion greens, arugula, radicchio, endive or frisée</li>
    <li>1 crisp apple or pear, thinly sliced</li>
    <li>2 tablespoons toasted walnuts or pumpkin seeds</li>
    <li><b>Dressing:</b> 3 tablespoons olive oil, 1 tablespoon apple cider vinegar, 1 teaspoon Dijon mustard, 1 teaspoon honey, salt and pepper</li></ul></div>
   <div><ol class="steps">
    <li>Wash and dry the greens well. Tear large leaves into bite-size pieces; slice radicchio or endive thinly.</li>
    <li>Shake the dressing ingredients together in a small jar until creamy.</li>
    <li>Toss the greens with just enough dressing to coat. Top with the fruit and nuts and serve right away.</li></ol>
    <p class="small" style="margin-top:6px">The sweet fruit and rich dressing soften the bitterness. If bitter greens are new to you, mix them half and half
    with milder lettuce. If you take warfarin, read the note about vitamin K on page {{p:Broth, bitter greens and whole foods}} first.</p></div>
  </div>''',
  toc='Bone broth and bitter-greens salad', part=P4)

# ================================================================ part 5: habits
P5 = 'Part 5 · Old-school habits'
page(f'''<div class="kick">{P5}</div><h2>The habits that cost nothing</h2>
  <p class="lead">If you take only one part of this book to heart, let it be this one. These habits need no special foods and no money, and they
  are how most people ate for most of history.</p>
  <div class="two stretch">
   <div class="card"><h3>1 · Eat slowly</h3><p style="margin:0">The signals that tell you that you have had enough take a little while to reach
   the brain. When you eat fast, you can be past full before you know it. Put your fork down between bites and let a meal take twenty minutes or more.</p></div>
   <div class="card"><h3>2 · Chew well</h3><p style="margin:0">Your teeth are the only part of digestion you control directly. Chewing until food is soft
   gives your stomach less to do and lets you taste what you are eating. Count your chews for one meal; most of us are surprised.</p></div>
   <div class="card"><h3>3 · Keep regular mealtimes</h3><p style="margin:0">The gut likes a schedule. Eating at roughly the same times each day,
   without constant grazing in between, helps appetite and bowel habits settle into a steady rhythm.</p></div>
   <div class="card"><h3>4 · Walk after meals</h3><p style="margin:0">My grandmother's after-supper walk was not for exercise; it was simply what one did.
   Small studies suggest a short, easy walk after eating may help steady blood sugar, and many people find it eases that heavy, full feeling.</p></div>
   <div class="card"><h3>5 · Start with morning water</h3><p style="margin:0">You wake after many hours without a drink. A glass of water, cool or warm,
   before coffee is an easy way to begin the day's fluids. Some people find it helps their morning bowel habit get going.</p></div>
   <div class="card"><h3>6 · Cook at home</h3><p style="margin:0">Home cooking puts you in charge of salt, sugar and fat, and it naturally brings more whole
   foods to the table. It needn't be fancy: a pot of beans, a pan of vegetables, a bowl of soup.</p></div>
  </div>
  <h3>A few more from the old days</h3>
  <ul class="ticks">
   <li><b>Sit down to eat,</b> at a table, without a screen. Notice the food in front of you.</li>
   <li><b>Close the kitchen early.</b> Finishing supper two to three hours before bed gives your stomach time to settle before you lie down.</li>
   <li><b>Get outdoors.</b> Daylight in the morning and evening helps keep your body clock, and your gut's, on time.</li>
   <li><b>Answer nature's call.</b> When your body tells you it is time, do not put it off. Holding it in often leads to constipation.</li>
  </ul>
  <div class="pull">None of these will make the news. That is rather the point: the oldest habits are the quiet ones, kept every day.</div>''',
  toc='The habits that cost nothing', part=P5)

# ================================================================ part 6: plan
P6 = 'Part 6 · The 21-day gentle reset'
page(f'''<div class="kick">{P6}</div><h2>Three weeks, one small step a day</h2>
  <p class="lead">This plan is not a fast or a diet, and nothing in it is meant to flush or purge the body. You eat every day, as much as
  you need. Each day adds one small, old-fashioned step, so that by the end you have a rhythm worth keeping.</p>
  <div class="wk">
   <div><b>Week 1</b><i>Rhythm</i><span>Water, mealtimes, sitting down, chewing well and an after-meal walk: the foundation.</span></div>
   <div><b>Week 2</b><i>Feed the garden</i><span>More vegetables, whole grains, beans and fruit, added slowly, and a first fermented food.</span></div>
   <div><b>Week 3</b><i>Rest and table</i><span>Bitter greens, warm cups, home cooking, an early kitchen, wind-down evenings and shared meals.</span></div>
  </div>
  <h3>Before you start</h3>
  <ul class="ticks">
   <li><b>Read the safety page</b> (page {{p:Read this first: safety}}) and talk to your doctor first if you have a health condition, take medicines, or notice any warning sign.</li>
   <li><b>Spend a day or two keeping the food and symptom journal</b> (page {{p:Food and symptom journal}}) before Day 1, so you have something to compare against.</li>
  </ul>
  <h3>How it works</h3>
  <ul class="ticks">
   <li><b>Keep each step.</b> Once you add a habit, carry it forward. By Day 21 you are doing a little of everything, without strain.</li>
   <li><b>Go at your own pace.</b> If a step does not suit you, skip it or repeat the day before. If your week is hard, slow down. Nothing resets.</li>
   <li><b>Herbs are optional.</b> Days that mention a tea assume your herb safety check (page {{p:Herb safety check}}) is complete. Plain warm water works just as well as a ritual.</li>
   <li><b>Tick the box and fill in the tracker</b> (page {{p:21-day tracker}}) each evening. Shopping list: page {{p:Shopping list}}.</li>
  </ul>
  <div class="parch" style="margin-top:4px"><h3>What a day might look like by Day 21</h3>
   <table class="tbl tight" style="margin:0"><tr><td style="width:22%"><b>On waking</b></td><td>A glass of water and a few minutes of daylight.</td></tr>
   <tr><td><b>Breakfast</b></td><td>Overnight oats with kefir and fruit, eaten sitting down.</td></tr>
   <tr><td><b>Midday</b></td><td>Vegetables with beans or whole grains, then a short walk.</td></tr>
   <tr><td><b>Supper</b></td><td>A home-cooked meal with greens and a forkful of kraut; then the kitchen closes.</td></tr>
   <tr><td style="border:none"><b>Evening</b></td><td style="border:none">A warm cup, no screens for the last quarter hour, and the journal filled in.</td></tr></table></div>
  <div class="note"><p><b>About gas and bloating:</b> more fiber and fermented food can bring a little extra gas at first while your gut
  adjusts. If it is uncomfortable, ease back. Pain, any warning sign on the safety page, or symptoms that keep getting worse mean it is time to see your doctor.</p></div>''',
  toc='How the 21-day reset works', part=P6)

DAYS = [
 ('Week 1 · Rhythm', None),
 (1, 'Just notice', 'Eat as you normally do and keep the food and symptom journal. No changes yet; you are learning your starting point.'),
 (2, 'Morning water', 'Drink a glass of water when you get up, before coffee. Keep a jug or bottle where you can see it all day.'),
 (3, 'Set your mealtimes', 'Choose rough times for your meals and keep to them today. Try not to graze in between.'),
 (4, 'Sit down to eat', 'Eat every meal sitting at a table, with no screen. Set your fork down between bites.'),
 (5, 'Chew well', 'Chew each mouthful until it is soft before you swallow. Notice how much longer the meal takes.'),
 (6, 'Walk after a meal', 'Take an easy 10-minute walk after your largest meal. Indoors or out, at a talking pace.'),
 (7, 'Look back and rest', 'Read through your journal. What did you notice? Write down one habit that already feels natural.'),
 ('Week 2 · Feed the garden', None),
 (8, 'One more vegetable', 'Add one extra serving of vegetables to lunch or supper. Cooked vegetables are often gentler at first.'),
 (9, 'Whole grains', 'Swap one refined grain for a whole one: oats, barley, brown rice or whole-grain bread.'),
 (10, 'A forkful of ferment', 'Try a small serving of a fermented food: a forkful of sauerkraut or a few spoonfuls of plain kefir or live-culture yogurt.'),
 (11, 'Beans, slowly', 'Add a few spoonfuls of well-cooked beans or lentils to a meal. Rinse canned beans. Drink water alongside.'),
 (12, 'Start a crock', 'Make the sauerkraut on page {{p:A simple crock of sauerkraut}}, or buy a refrigerated, unpasteurized one. Make the overnight oats for tomorrow.'),
 (13, 'Fruit with its skin', 'Have an apple, a pear or a handful of berries in place of a sweet snack.'),
 (14, 'Look back and adjust', 'Review your journal. If gas or bloating increased, hold your fiber steady for a few days before adding more.'),
 ('Week 3 · Rest and table', None),
 (15, 'Bitter greens', 'Add bitter greens to one meal: the salad on page {{p:Bone broth and bitter-greens salad}}, or greens wilted into soup.'),
 (16, 'A warm cup', 'Make the ginger-fennel tea if your herb safety check says it suits you, or sip warm broth or plain warm water after a meal.'),
 (17, 'Cook from scratch', 'Cook one simple meal at home from whole ingredients. Start a pot of broth if you have bones to use.'),
 (18, 'Close the kitchen early', 'Finish your last meal two to three hours before bed. Make the evening a quiet one.'),
 (19, 'Wind down', 'Spend 15 minutes before bed without screens. Take a few slow breaths, read, or sit on the porch.'),
 (20, 'Share a meal', 'Eat with someone you enjoy, at an unhurried pace. Conversation is the oldest way to slow a meal down.'),
 (21, 'Look back and choose', 'Compare your journal from Week 1 with this week. Choose three habits to keep for good.'),
]
def plan_rows(rows):
    out = ''
    for r in rows:
        if r[1] is None: out += f'<tr class="wkrow"><td colspan="4">{r[0]}</td></tr>'
        else: out += f'<tr><td class="d">{r[0]}</td><td class="t">{r[1]}</td><td>{r[2]}</td><td class="ok"></td></tr>'
    return out
HEAD = '<tr><th>Day</th><th>Focus</th><th>Today\'s small step (keep the earlier ones going too)</th><th>Done</th></tr>'
page(f'''<div class="kick">{P6}</div><h2>The daily plan: Days 1 to 11</h2>
  <table class="plan">{HEAD}{plan_rows(DAYS[:13])}</table>
  <p class="small" style="margin-top:10px">Mealtimes, walks and portions are yours to set. If a step clashes with advice from your doctor, follow your doctor.</p>
  <div class="pull" style="margin-top:18px">An old farmer once told me the garden does not care how hard you work on Saturday. It cares whether you showed up every day.</div>''',
  toc='Daily plan: Days 1 to 11', part=P6)
page(f'''<div class="kick">{P6}</div><h2>The daily plan: Days 12 to 21</h2>
  <table class="plan">{HEAD}{plan_rows(DAYS[13:])}</table>
  <div class="two stretch" style="margin-top:14px">
   <div class="parch"><h3>Ease back if…</h3><p style="margin:0">gas or bloating is uncomfortable, a new food does not agree with you, or the plan
   starts to feel like a chore. Repeat an easier day, hold steady for a while, or drop a step altogether.</p></div>
   <div class="warnbox" style="margin:0"><h3>See your doctor if…</h3><p style="font-size:12px;margin:0">you notice any warning sign from page {{p:Read this first: safety}},
   your symptoms keep getting worse, or they have not improved after a few weeks of steady habits.</p></div>
  </div>
  <div class="note" style="margin-top:14px"><p><b>After Day 21:</b> keep the habits that served you and let go of the ones that did not. There is
  no finish line. If you would like to keep going, repeat the plan at your own pace, perhaps trying a new fermented food or a different green
  each week.</p></div>''',
  toc='Daily plan: Days 12 to 21', part=P6)

# ================================================================ worksheets
P7 = 'Worksheets'
jrows = ''.join('<tr>' + '<td></td>' * 6 + '</tr>' for _ in range(17))
page(f'''<div class="kick">{P7}</div><h2>Food and symptom journal</h2>
  <p style="font-size:12.4px">Write down what you eat and drink and how your belly feels afterward. After a week or two, patterns often appear.
  Comfort: 1 is very uncomfortable, 5 is completely comfortable. Copy this page as often as you need, and bring it to your doctor.</p>
  <table class="log" style="table-layout:fixed"><tr><th style="width:12%">Date &amp; time</th><th style="width:27%">What I ate or drank</th>
   <th style="width:10%">How much</th><th style="width:25%">How my belly felt, and when</th><th style="width:9%">Comfort 1–5</th><th>Sleep, stress, notes</th></tr>
   {jrows.replace('<td></td>', '<td style="height:.385in"></td>')}</table>''',
  toc='Food and symptom journal', part=P7)

hrows = ''.join('<tr>' + '<td style="height:.84in"></td>' * 3 + '<td style="height:.84in;font-weight:400;color:var(--muted);font-size:9.5px;line-height:1.9">☐ Yes &nbsp; Date: ______<br>☐ Doctor &nbsp; ☐ Pharmacist</td>' + '<td style="height:.84in"></td>' + '</tr>' for _ in range(6))
page(f'''<div class="kick">{P7}</div><h2>Herb safety check</h2>
  <p style="font-size:12.4px">Fill in one row for each herb, tea or supplement you are thinking of trying, before you try it.
  Bring this page to your doctor and pharmacist.</p>
  <h3 style="margin-top:6px">Before any herb, I have…</h3>
  <ul class="chk">
   <li>made a full list of my medicines, vitamins, supplements and teas, and shown it to my doctor or pharmacist</li>
   <li>read the "Who should avoid it" and "Possible interactions" notes for this herb in this book</li>
   <li>checked whether I am pregnant, trying to conceive or breastfeeding, or have kidney, liver, gallbladder or heart trouble</li>
   <li>checked for allergies, including to ragweed, daisies, celery or carrots</li>
   <li>planned to try only one herb at a time, in food or tea amounts, and to stop if anything feels wrong</li>
  </ul>
  <table class="log" style="margin-top:12px;table-layout:fixed"><tr><th style="width:17%">Herb and form<br>(tea, food, capsule)</th><th style="width:21%">Why I am considering it</th>
   <th style="width:21%">My medicines and conditions to check</th><th style="width:20%">Asked my doctor / pharmacist?</th><th>What they said</th></tr>{hrows}</table>''',
  toc='Herb safety check', part=P7)

HAB = ['Morning water', 'Regular mealtimes', 'Ate sitting down, slowly', 'Vegetables (servings)', 'Whole grains, beans or fruit',
       'Fermented food', 'Walk after a meal', 'Kitchen closed early', 'Wind-down before bed', 'Belly comfort (1–5)', 'Energy (1–5)', 'Sleep (hours)']
thead = '<tr><th style="width:1.55in">Habit</th>' + ''.join(f'<th style="text-align:center;padding:5px 0">{d}</th>' for d in range(1, 22)) + '</tr>'
trows = ''.join(f'<tr><td style="color:var(--ink);font-weight:600;font-size:10.4px;height:.44in">{h}</td>' + '<td></td>' * 21 + '</tr>' for h in HAB)
page(f'''<div class="kick">{P7}</div><h2>21-day tracker</h2>
  <p style="font-size:12.4px">Each evening, tick the habits you kept, or write a number where asked. Gaps are fine; this is a record, not a report card.</p>
  <table class="log" style="table-layout:fixed">{thead}{trows}</table>
  <h3>What I noticed</h3>{lines(5)}''',
  toc='21-day tracker', part=P7)

def shop(title, items, blanks=2):
    return f'<div class="shop"><h3>{title}</h3><ul>' + ''.join(f'<li>{i}</li>' for i in items) + '<li class="bl"></li>' * blanks + '</ul></div>'
page(f'''<div class="kick">{P7}</div><h2>Shopping list</h2>
  <p style="font-size:12.4px">Everything for the recipes and the 21-day plan. You do not need it all at once; buy a little each week, and choose
  what suits your budget and your table.</p>
  <div class="box3">
   {shop('Fermented foods', ['Plain kefir', 'Plain yogurt, live cultures', 'Refrigerated sauerkraut', 'Kimchi', 'Sourdough bread'])}
   {shop('For the crock', ['Green cabbage', 'Non-iodized salt', 'Caraway seeds', 'Quart glass jar'])}
   {shop('Greens', ['Dandelion greens', 'Arugula', 'Radicchio or endive', 'Collard or mustard greens', 'Mild lettuce'])}
   {shop('Vegetables', ['Onions and garlic', 'Carrots', 'Celery', 'Sweet potatoes', 'Seasonal vegetables'])}
   {shop('Fruit', ['Apples', 'Pears', 'Berries (fresh or frozen)', 'Lemons'])}
   {shop('Grains and beans', ['Old-fashioned rolled oats', 'Barley or brown rice', 'Lentils', 'Dried or canned beans'])}
   {shop('Nuts and seeds', ['Ground flaxseed', 'Chia seeds', 'Walnuts', 'Pumpkin seeds'])}
   {shop('Herbs and spices', ['Fresh ginger root', 'Fennel seeds', 'Ceylon cinnamon', 'Turmeric and black pepper', 'Chamomile tea'])}
   {shop('For broth and dressing', ['Bones for broth', 'Bay leaves, peppercorns', 'Apple cider vinegar', 'Olive oil, Dijon mustard', 'Honey'])}
  </div>
  <h3>Also on my list</h3>
  <div class="two">{lines(4)}{lines(4)}</div>''',
  toc='Shopping list', part=P7)

page(f'''<div class="kick">{P7}</div><h2>Questions for your doctor</h2>
  <p class="lead">Bring this page, your food and symptom journal, and a list of everything you take to your next appointment. Write the answers
  down while you are there.</p>
  <ol class="dots" style="padding-left:20px">
   <li>My digestive symptoms are: ______________________________. Could anything more serious be going on? Do I need any tests?</li>
   <li>Are any of my symptoms among the warning signs that need prompt attention?</li>
   <li>Is it safe for me to add more fiber and fermented foods? How quickly, and how much?</li>
   <li>Do any of my medicines affect my digestion, or need to be taken with or without food?</li>
   <li>Are any of the herbs I am considering unsafe with my medicines or my health conditions?</li>
   <li>Should I see a registered dietitian or a digestive specialist?</li>
   <li>Which changes in my symptoms should make me call you right away?</li>
  </ol>
  <h3>Everything I take (medicines, vitamins, supplements, teas)</h3>
  <table class="log" style="table-layout:fixed"><tr><th style="width:34%">Name</th><th style="width:22%">Amount</th><th style="width:22%">How often</th><th>What it is for</th></tr>
   {''.join('<tr>' + '<td style="height:.32in"></td>' * 4 + '</tr>' for _ in range(6))}</table>
  <h3>Notes from my appointment</h3>
  <p class="small" style="margin:-2px 0 2px">Date: ______________ &nbsp;&nbsp; Doctor or clinic: ___________________________</p>
  {lines(8)}''',
  toc='Questions for your doctor', part=P7)

# ================================================================ closing
page(f'''<div class="kick">A closing note</div><h2>Slow and steady, like the seasons</h2>{ORN}
  <p class="lead">Up here, nothing in the garden hurries. Cabbage takes its summer, the kraut takes its weeks in the crock, and the
  roots wait in the cellar until they are needed. I have come to believe our bodies are much the same.</p>
  <p>If you have followed along this far, you have done something quietly important: you have paid attention. You have noticed how you eat,
  how you feel afterward and what your body asks of you. That attention is worth more than any single food or herb in these pages.</p>
  <p>Keep the habits that served you. Sit down to eat. Chew well. Walk after supper. Keep a jar of something fermented in the refrigerator and
  a few greens on the plate. And when something does not feel right, do the oldest wise thing there is: ask for help. A good doctor is part
  of the old ways too.</p>
  <div class="grid3" style="margin-top:16px"><div class="box"><b>Go slowly</b><span>Add one change at a time and give your body weeks, not days, to settle in.</span></div>
  <div class="box"><b>Ask first</b><span>Your doctor and pharmacist belong at your table whenever herbs or symptoms are involved.</span></div>
  <div class="box"><b>Keep it simple</b><span>Plain food, regular hours, good rest and good company carry most of the load.</span></div></div>
  <div class="quote" style="margin-top:54px">"Good digestion starts long before the plate:<br>in the garden, at the stove, and at a table where nobody hurries."<span>SOLOMON REED</span></div>
  <div class="legal"><b>Important information.</b> This book offers general education about traditional food, plant and lifestyle practices only.
  It is not medical advice, diagnosis or treatment, and it is not a substitute for care from a qualified healthcare professional. No particular
  results are promised or implied. Herbs and dietary supplements are not approved by the U.S. Food and Drug Administration (FDA) to treat,
  cure or prevent any disease, and statements about them in this book have not been evaluated by the FDA. Consult your physician before using
  any remedy, herb or supplement, or making changes to your diet, especially if you are pregnant or nursing, taking medicines, or managing a
  health condition. Seek prompt medical care for any of the warning signs described on the safety page.<br><br>
  Solomon Reed is an AI-generated digital creator; he and his story are fictional. © 2026 App Planet USA. All rights reserved. For personal
  use only; please do not copy, share or resell.</div>''')

# ================================================================ toc
parts, rows = None, ''
for part, label, n in TOC:
    if part != parts:
        rows += f'<tr class="part"><td colspan="2">{part}</td></tr>'; parts = part
    rows += f'<tr><td>{label}</td><td class="n">{n}</td></tr>'
toc_html = f'''<div class="kick">Inside this book</div><h2>Contents</h2><table class="toc">
  <tr><td>A welcome from Solomon</td><td class="n">2</td></tr>{rows}
  <tr class="part"><td colspan="2">Closing</td></tr><tr><td>Slow and steady, like the seasons</td><td class="n">{len(P)}</td></tr></table>'''
P = [(c, toc_html if b == '__TOC__' else b) for c, b in P]

# resolve {{p:label}} cross-references
pages_by_label = {l: n for _, l, n in TOC}
def xref(m):
    return str(pages_by_label[m.group(1)])
P = [(c, re.sub(r'\{p:([^}]+)\}', xref, b.replace('{{', '{').replace('}}', '}'))) for c, b in P]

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
    folio = '' if cls == 'cover' else f'<div class="folio"><span>{TITLE} · Solomon Reed</span><span>{i}</span></div>'
    out.append(f'<section class="page {cls}">{body}{folio}</section>')
css = open(os.path.join(D, 'style.css')).read()
open(os.path.join(D, 'plan.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>Root &amp; Gut</title><style>{css}</style></head><body>{"".join(out)}</body></html>')
print('pages', len(P))
