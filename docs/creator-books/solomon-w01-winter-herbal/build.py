#!/usr/bin/env python3
"""Solomon Reed, Week 1: The Winter Herbal, old-time comfort for the cold season -> plan.html, then render.cjs -> PDF.
One <section class="page"> per US Letter page. cover.jpg (same folder) is embedded full-bleed on the cover
(placeholder photo for now; the cover layout does not depend on what the photo shows).
Facts checked December 3, 2026 against NCCIH, CDC, FDA, EPA and NIDDK pages (listed on the sources page)."""
import base64, os, re
D = os.path.dirname(os.path.abspath(__file__))
photo = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(D, 'cover.jpg'), 'rb').read()).decode()
TITLE = 'The Winter Herbal'
CHECKED = 'December 3, 2026'

P = []      # (class, page html without folio)
TOC = []    # ('part', text) or ('row', number_or_'', label, page_no)
def page(body, cls=''):
    P.append((cls, body)); return len(P)
def toc_part(t): TOC.append(('part', t))
def toc_row(label, n, num=''): TOC.append(('row', num, label, n))

# ================================================================ cover
page(f'''<img src="{photo}" alt=""><div class="cv">
  <div class="kick">Solomon Reed presents</div>
  <div class="orn">&#10086;</div>
  <h1>The Winter Herbal<em>Old-time comfort for the cold season</em></h1>
  <p class="sub">Warm cups, honest soups and the old fireside ways, with the safety notes our grandparents never had</p></div>
  <div class="aifoot">Solomon Reed is an AI-generated digital creator. Not medical advice. Always consult your physician.</div>''', cls='cover')

# ================================================================ welcome
n = page('''<div class="kick">Welcome</div><h2>Come in out of the cold.</h2>
  <p class="lead">My name is Solomon Reed. I live in a small cabin high in the mountains, where winter arrives early, stays late and
  closes the road for weeks at a time. When the snow comes, the woodstove is the center of the house and the kettle on top of it is never
  quite empty.</p>
  <p>I am not a doctor, a nurse, an herbalist or a naturopath. I hold no credentials of any kind. What I have is a lifetime of cold
  seasons and a grandmother who knew how to look after a household through them: a cup of ginger when someone came in chilled, thyme and
  honey for a tickly throat, a pot of soup on the back of the stove and an early night for anyone who looked worn out.</p>
  <p>This little book gathers those winter comforts in one place, written down carefully. It is the first in a weekly series of small
  books from my cabin, each on one corner of the old ways.</p>
  <div class="pull">A cold runs its course. The old ways do not change that. What they do is make the waiting warmer, and remind us to
  rest, drink and look after one another while we wait.</div>
  <h3>How to use this book</h3>
  <ul class="ticks">
   <li><b>Read the two safety pages first.</b> They tell you who should skip a remedy and when the kitchen is not enough.</li>
   <li><b>Use the remedy cards for minor seasonal discomforts only:</b> a scratchy throat, a stuffy head, a chill, a tired body.</li>
   <li><b>Check every card's "Who should avoid it" and "Medicines and cautions"</b> before you begin, and ask your pharmacist if you take any medicine.</li>
   <li><b>Fill in the worksheets</b> while you are well, so your cupboard and your phone numbers are ready before you need them.</li>
  </ul>
  <div class="grid3"><div class="box"><b>15</b><span>winter comforts, each with its own safety notes</span></div>
  <div class="box"><b>6</b><span>simple preparations from the cabin kitchen</span></div>
  <div class="box"><b>4</b><span>worksheets, including a check for your pharmacist</span></div></div>
  <p class="sig">Warm regards from the mountain, Solomon</p>''')
toc_part('Before you begin'); toc_row('Welcome from Solomon', n)

page('__TOC__')

# ================================================================ safety 1
n = page(f'''<div class="kick">Before you begin · Safety first</div><h2>Read this first</h2>
  <p class="lead">Everything in this book is traditional comfort for <b>minor seasonal discomforts</b> in adults. Nothing here cures,
  treats or prevents any illness, and nothing here takes the place of a doctor.</p>
  <div class="warnbox"><h3>Five rules I never bend</h3>
  <ul class="dots">
   <li><b>No honey for babies under 1 year old,</b> in any form: not in tea, syrup, food or on a pacifier. Honey can carry the bacteria
   that cause infant botulism, a rare but serious illness.</li>
   <li><b>Never eat raw or unripe elderberries,</b> or any leaves, stems or bark of the elder. They contain substances that can cause
   nausea, vomiting and severe diarrhea. Only properly cooked berries are used in this book.</li>
   <li><b>No peppermint oil for babies and young children:</b> never on or near their faces, and never inhaled. The menthol can affect
   a small child's breathing.</li>
   <li><b>No bowls of hot water for children's steam.</b> Steam bowls cause serious scald burns in children every winter.</li>
   <li><b>No essential oils by mouth,</b> for anyone.</li>
  </ul></div>
  <div class="two">
   <div class="parch"><h3 style="margin-top:0">Ask your doctor first if you</h3>
    <ul class="dots" style="margin:0"><li>are pregnant, trying to conceive or breastfeeding;</li>
    <li>are choosing comforts for a child (the amounts here are for adults);</li>
    <li>are an older adult, or take several medicines;</li>
    <li>have asthma or lung disease, heart or kidney disease, diabetes, an autoimmune condition or a weakened immune system;</li>
    <li>have surgery or dental work coming up;</li>
    <li>have ever had an allergic reaction to a plant, pollen or food.</li></ul></div>
   <div class="parch"><h3 style="margin-top:0">Herbs and medicines can mix badly</h3>
    <p>Ask your pharmacist before using any herb in more than food amounts if you take:</p>
    <ul class="dots" style="margin:0"><li>blood thinners such as warfarin, or daily aspirin;</li><li>diabetes medicines, including insulin;</li>
    <li>blood-pressure medicines or diuretics ("water pills");</li><li>medicines that suppress the immune system, such as prednisone or transplant medicines;</li>
    <li>sedatives or sleep medicines.</li></ul>
    <p style="margin:5px 0 0">Each card lists the known concerns for that herb.</p></div>
  </div>
  <div class="note"><p><b>Facts checked {CHECKED}</b> against U.S. government health sources (NIH, CDC, FDA). Research changes;
  your own doctor and pharmacist know you, and their advice comes before anything written here.</p></div>''')
toc_row('Read this first: safety', n)

# ================================================================ safety 2
n = page('''<div class="kick">Before you begin · Safety first</div><h2>When the kitchen is not enough</h2>
  <p class="lead">Most winter colds ease within a week or two. Some illnesses need a doctor, and a few need one right away. Learn these
  signs now, while all is well.</p>
  <div class="warnbox"><h3>Get emergency care right away (call 911) for:</h3>
  <div class="two" style="gap:4px 18px"><ul class="dots" style="margin:0">
   <li>trouble breathing, fast breathing or shortness of breath;</li>
   <li>chest or belly pain or pressure that does not go away;</li>
   <li>bluish lips or face, or ribs pulling in with each breath (children);</li>
   <li>confusion, ongoing dizziness, or a person who is hard to wake;</li></ul>
   <ul class="dots" style="margin:0">
   <li>a seizure;</li><li>not passing urine, or other signs of serious dehydration;</li>
   <li>severe weakness, unsteadiness or muscle pain;</li>
   <li>in a child, a fever above 104°F (40°C) that medicine does not bring down.</li></ul></div></div>
  <div class="two stretch">
   <div class="parch"><h3 style="margin-top:0">See a doctor if:</h3>
    <ul class="dots" style="margin:0">
     <li><b>a baby under 3 months has a temperature of 100.4°F (38°C) or higher.</b> Call right away;</li>
     <li>a fever lasts longer than 4 days;</li>
     <li>symptoms last more than 10 days without getting better;</li>
     <li>you start to feel better, then get worse again;</li>
     <li>a sore throat makes it hard to swallow or breathe, or you see blood in your saliva or phlegm;</li>
     <li>a long-term condition, such as asthma, diabetes or heart disease, is getting worse.</li>
    </ul></div>
   <div class="green"><h3>If you are at higher risk from flu</h3>
    <p>Adults 65 and older, pregnant women, young children, and people with asthma, diabetes, heart disease or other long-term
    conditions are more likely to have serious flu complications.</p>
    <p style="margin:0">If you are in one of these groups and feel flu-like (fever, aches, chills, sudden tiredness), <b>call your doctor
    early</b>. Prescription flu medicines work best when started within 2 days of falling ill.</p></div>
  </div>
  <div class="two" style="margin-top:14px">
   <div class="parch"><h3 style="margin-top:0">Poison Help: 1-800-222-1222</h3>
    <p style="margin:0">If someone swallows an herb, an essential oil or a medicine they should not have, call Poison Help: free,
    confidential and open 24 hours. For someone who is not breathing or will not wake, call 911 first.</p></div>
   <div class="parch"><h3 style="margin-top:0">Children and cold medicines</h3>
    <p style="margin:0">The CDC advises no over-the-counter cough and cold medicines for children under 6, and no lozenges or cough drops
    for children under 4. Ask your pediatrician what is right for your child.</p></div>
  </div>
  <div class="pull" style="margin-top:14px">Out here, help can be an hour away when the road is clear. I have learned to make the call early,
  not late. No one has ever been sorry they asked.</div>''')
toc_row('When the kitchen is not enough', n)

# ================================================================ Part 1: the winter way
def prep(name, sub, body, used):
    return f'<div class="prep"><b>{name}</b><i>{sub}</i><p>{body}</p><p class="small" style="margin:0"><b style="display:inline;font:700 10.8px Inter;color:var(--amber)">Used in:</b> {used}</p></div>'

n = page('''<div class="kick">Part 1 · The winter way</div><h2>How the old folks met a winter cold</h2>
  <p class="lead">My grandmother had no medicine cabinet to speak of, but she had a plan for the cold months, and most of it was common
  sense: keep warm, keep drinking, keep resting, and keep an eye out.</p>
  <div class="two">
   <div><h3 style="margin-top:4px">What a cold usually looks like</h3>
    <p>A common cold tends to build for two or three days, then slowly ease. A runny nose and a cough can hang on for up to 10 to 14 days.
    Colds are caused by viruses, so antibiotics do not help them. The body does its own work, and our job is to give it what it needs.</p>
    <h3>What it needs, the old way</h3>
    <ul class="ticks">
     <li><b>Rest.</b> Sleep, an early night, and a day off when you can manage it.</li>
     <li><b>Fluids.</b> Water, warm cups, broth and soup, a little at a time, all day.</li>
     <li><b>Warmth.</b> Warm socks, a blanket, a warm room, a warm cup.</li>
     <li><b>Moist air.</b> Dry winter air from a stove or furnace is hard on a sore nose and throat.</li>
     <li><b>Watching.</b> Knowing the signs that it is turning into something more.</li>
    </ul></div>
   <div><h3 style="margin-top:4px">What comfort can and cannot do</h3>
    <p>Everything in this book belongs to the first four on that list. A warm cup or a bowl of soup will not shorten a cold or fight a
    virus. It can make you more comfortable, keep you drinking, and give you a reason to sit still.</p>
    <div class="warnbox" style="margin:8px 0"><h3>Cold, flu, or something more?</h3>
     <p style="margin:0">Flu tends to come on suddenly, with fever, chills, body aches and deep tiredness. It is more than a bad cold.
     If you are at higher risk (see the safety page), call your doctor early.</p></div>
    <h3>Keep it from spreading</h3>
    <ul class="ticks" style="margin:0">
     <li>Wash your hands often with soap and water for 20 seconds.</li>
     <li>Cough or sneeze into a tissue or your elbow.</li>
     <li>Stay home while you are sick, and keep cups and towels to yourself.</li>
     <li>Ask your doctor about the seasonal flu shot.</li>
    </ul></div>
  </div>
  <div class="quote" style="margin-top:20px">"Winter is not a problem to be solved.<br>It is a season to be lived through, warmly."<span>Solomon</span></div>''')
toc_part('Part 1 · The winter way'); toc_row('How the old folks met a winter cold', n)

n = page('''<div class="kick">Part 1 · The winter way</div><h2>Six simple preparations</h2>
  <p class="lead">Every comfort in this book is built on one of six old kitchen methods. Learn them once and the cards will make sense.</p>
  <div class="preps">''' +
  prep('1. Infusion (tea)', 'For leaves and flowers',
       'Pour just-boiled water over the herb, cover the cup with a saucer, and steep 5 to 10 minutes before straining. Covering keeps the '
       'fragrant part of the herb in your cup. A usual measure is 1 to 2 teaspoons dried herb per cup.',
       'thyme, peppermint, chamomile') +
  prep('2. Decoction', 'For roots, berries and bark',
       'Tough plant parts are simmered, not steeped. Start them in cold water, bring to a gentle simmer, cover and keep it there for 10 to '
       '20 minutes, then strain. Elderberries simmer longer, 30 to 45 minutes, and are always cooked.',
       'ginger, elderberry, broth') +
  prep('3. Honey syrup', 'A spoonful that keeps a little while',
       'A strong decoction, cooled to lukewarm and stirred together with honey. Homemade syrup is not shelf-stable: label it, refrigerate '
       'it and use it within two weeks. <b style="display:inline;font:inherit;font-weight:700;color:var(--warn)">Never for babies under 1.</b>',
       'elderberry syrup') +
  prep('4. Gargle', 'Swish, then spit',
       'Warm salt water gargled at the back of the throat for 15 to 30 seconds, then spat out. A gargle is not meant to be swallowed, so it '
       'is not for young children who cannot yet do this reliably.',
       'saltwater gargle') +
  prep('5. Steam and moist air', 'For a dry, stuffy head',
       'A warm shower, a clean humidifier, or, for adults only, a bowl of hot water and a towel. Children get the shower or a cool-mist '
       'humidifier, never the bowl.',
       'steam, humid air, saline rinse') +
  prep('6. Warm soak', 'For cold feet and a chilled body',
       'Comfortably warm water in a basin, tested with your elbow or a thermometer first, for 10 to 15 minutes. Then dry well and put on '
       'warm, dry socks.',
       'warming foot soak') +
  '''</div>
  <div class="parch" style="margin-top:14px"><h3 style="margin-top:0">Kitchen rules for every preparation</h3>
   <div class="two" style="gap:6px 22px"><ul class="ticks" style="margin:0">
    <li><b>Clean hands, clean tools,</b> washed in hot, soapy water.</li>
    <li><b>One new herb at a time,</b> so you know what agrees with you.</li></ul>
   <ul class="ticks" style="margin:0">
    <li><b>Let it cool</b> before sipping; scalds are the most common kitchen injury.</li>
    <li><b>Stronger is not better.</b> Follow the amounts on each card.</li></ul></div></div>''')
toc_row('Six simple preparations', n)

# ================================================================ Part 2: the comforts
GQ = {'Warm cups': 'A warm cup is an excuse to sit still. Take it.',
      'Spoon, salt and steam': 'Salt, steam and a spoonful of honey: humble things, kept for good reason.',
      'Soup pot and fireside': 'The soup pot and the woodstove have kept more households going than any shelf of jars.'}
GROUPS = [
 ('Warm cups', 'From the kettle on the woodstove',
  '''Five cups I come back to every winter: ginger when I come in chilled, thyme for a tickly throat, peppermint after a heavy supper,
  chamomile at bedtime, and hot honey and lemon when the voice wears thin.''',
  '''None of them shortens a cold. Their gift is warmth, fluid and a reason to slow down. Read each card's cautions, because even a
  gentle cup can quarrel with a medicine, and stop any herb that disagrees with you.'''),
 ('Spoon, salt and steam', 'For the throat, the cough and the nose',
  '''The old household answers for the three places a winter cold settles: a spoonful of honey for a night cough, cooked elderberry syrup,
  a saltwater gargle, steam, and a carefully made saline rinse for a stuffy nose.''',
  '''These are the cards with the most safety notes, and for good reason: honey is never for babies, elderberries must always be cooked,
  steam bowls burn children, and a nose rinse needs safe water. Read slowly and follow each step.'''),
 ('Soup pot and fireside', 'Food, warmth and rest',
  '''The oldest comforts of all are not herbs: a pot of soup, a cup of broth, warm feet, moist air and a good long sleep. They are what my
  grandmother leaned on most.''',
  '''They are also where good sense matters: safe handling of chicken and leftovers, water that is warm but never hot, a humidifier kept
  clean, and the plain truth that rest and fluids are what the body asks for when it is unwell.'''),
]

R = []
def rx(g, title, for_, tag, use, need, how, note, avoid, caution, doctor):
    R.append((g, dict(title=title, for_=for_, tag=tag, use=use, need=need, how=how, note=note, avoid=avoid, caution=caution, doctor=doctor)))

DOC_COLD = 'symptoms last more than 10 days without improving, or get better and then worse; a fever lasts more than 4 days; or you have trouble breathing, chest pain or signs of dehydration. Call 911 for severe trouble breathing.'

# ---- Warm cups
rx(0, 'Fresh Ginger Tea', 'For coming in chilled', 'Decoction',
   'Ginger root has been simmered into a warming drink across Asia, the Caribbean and the American South for generations. In the cold months it is the cup for someone who comes in from the snow with cold hands and a queasy, unsettled feeling.',
   ['A 1-inch piece of fresh ginger, thinly sliced (no need to peel)', '2 cups water', 'Honey or a squeeze of lemon (optional)'],
   ['Put the ginger in a small pot with the water. Cover and simmer gently for 10 to 15 minutes.', 'Strain and let it cool to a comfortable warmth.', 'Sip slowly. 1 to 3 cups a day.'],
   'Ginger is a root, and roots are stubborn. That is why we simmer it instead of steeping it. Ten minutes on the stove does what an hour in a teacup cannot.',
   'If pregnant, ask your doctor or midwife first: the evidence on ginger in pregnancy is not conclusive. People with gallstones, or anyone ginger gives heartburn. Babies under 1 if you add honey.',
   'Ginger can cause heartburn, stomach discomfort or diarrhea. In larger amounts it may add to the effect of blood thinners such as warfarin, diabetes medicines and blood-pressure medicines (including nifedipine). Ask your pharmacist.',
   DOC_COLD)

rx(0, 'Thyme Tea', 'For a tickly throat and chest', 'Infusion',
   'Garden thyme has a long European tradition as a warming tea when a cold settles in the chest, usually sweetened with honey. Thyme preparations are still traditionally used in Europe for the cough that comes with a cold.',
   ['1 to 2 teaspoons dried thyme, or 3 to 4 fresh sprigs', '1 cup boiling water', 'A saucer to cover the cup', '1 teaspoon honey (optional, adults)'],
   ['Pour the boiling water over the thyme.', 'Cover with the saucer and steep for 10 minutes. Strain.', 'Cool to sipping warmth, then stir in the honey. Up to 3 cups a day.'],
   'I grow thyme in a pot by the cabin door, where the snow melts first. A few sprigs cut in December still smell of summer.',
   'Anyone allergic to thyme or other mint-family plants, such as oregano, lavender or sage. If pregnant or breastfeeding, keep to cooking amounts. Children: ask a pediatrician. Never take thyme oil by mouth.',
   'In large amounts thyme might slow blood clotting; ask your pharmacist if you take blood thinners, and stop 2 weeks before planned surgery. Ask first if you have a hormone-sensitive condition.',
   'a cough lasts more than 3 weeks, brings up blood, or comes with a fever of 104°F (40°C) or higher, a fever lasting over 5 days, chest pain, wheezing or shortness of breath.')

rx(0, 'Peppermint Tea', 'For a heavy, stuffy evening', 'Infusion',
   'A cup of peppermint after supper is a habit that crosses many kitchens and centuries. Its cool, fresh taste and fragrant steam have long been enjoyed on a winter evening when the head feels stuffy and the stomach heavy.',
   ['1 teaspoon dried peppermint, a handful of fresh leaves, or 1 tea bag', '1 cup boiling water', 'A saucer to cover the cup'],
   ['Pour the boiling water over the leaves.', 'Cover and steep for 5 to 10 minutes, then strain.', 'Breathe in the steam as it cools, then sip. Up to 3 cups a day.'],
   'Peppermint tea made from the leaves is a gentle thing. Peppermint oil is not: it is strong, and it is never for the little ones. Keep the bottle well out of reach.',
   'People with heartburn, acid reflux (GERD) or a hiatal hernia, as peppermint can make it worse. Ask a pediatrician before giving it to children. Never use peppermint oil on or near a baby\'s or young child\'s face.',
   'The tea appears safe for most adults; the safety of large amounts over a long time is not known. Peppermint may change blood levels of cyclosporine (a transplant medicine); ask your pharmacist. Never swallow peppermint oil.',
   DOC_COLD)

rx(0, 'Chamomile Tea', 'For a restless night with a cold', 'Infusion',
   'Chamomile is one of the most loved herbal teas in the world. Its small, apple-scented flowers have long been steeped as the last cup of the evening, when a cold makes it hard to settle.',
   ['1 tablespoon dried chamomile flowers, or 1 tea bag', '1 cup boiling water', 'A saucer to cover the cup'],
   ['Pour the boiling water over the flowers, cover and steep for 5 to 10 minutes.', 'Strain and sip slowly, 30 to 60 minutes before bed.', 'Dim the lights and set the phone aside while you drink it.'],
   'The tea is only part of it. Sitting down, holding something warm and letting the day end: that ritual is as old as the remedy.',
   'Anyone allergic to ragweed, chrysanthemums, marigolds or daisies, which are related plants. Allergic reactions, though rare, can be serious. If pregnant or breastfeeding, ask your doctor first.',
   'Interactions with warfarin and with cyclosporine have been reported; ask your pharmacist. It may add to drowsiness from sedatives, sleep medicines and alcohol.',
   'you cannot sleep because of coughing or trouble breathing, or poor sleep lasts for weeks. Seek care for any of the cold warning signs on the safety page.')

rx(0, 'Hot Honey & Lemon', 'For a raw throat and a tired voice', 'Warm drink',
   'One of the oldest kitchen comforts there is. A warm cup of honey and lemon has been sipped for generations when the throat feels raw and the voice wears thin. The honey coats, the warmth soothes, and the lemon adds brightness.',
   ['1 cup hot (not boiling) water', '1 to 2 teaspoons honey', 'Juice of ¼ to ½ lemon', 'A slice of fresh ginger, if you like'],
   ['Heat the water, then let it cool for a minute or two.', 'Stir in the lemon juice and honey until dissolved.', 'Sip slowly while warm. Up to 3 or 4 cups a day.'],
   'My grandmother called this "the first cup." Before anyone reached for anything else, they got honey and lemon and a quiet chair.',
   'Babies under 1 year old: never give honey in any form. If you manage diabetes, count the honey as sugar. Skip the lemon if it stings mouth sores or worsens heartburn.',
   'No known medicine interactions in food amounts, but honey raises blood sugar; adjust with your diabetes plan. Lemon is acidic: rinse with plain water afterward to protect your teeth.',
   'a sore throat makes it hard to swallow or breathe, you see blood in your saliva or phlegm, or it does not improve within a few days or gets worse.')

# ---- Spoon, salt and steam
rx(1, 'A Spoonful of Honey', 'For an adult\'s night-time cough', 'Spoonful',
   'A spoonful of honey at bedtime is one of the most familiar cold-weather habits in the world, and the CDC lists honey for cough in anyone over 1 year old, and a small amount of research suggests it may ease night-time coughing.',
   ['1 to 2 teaspoons honey (pasteurized is the safest choice)', 'A clean spoon', 'A glass of water by the bed'],
   ['Take the honey straight from the spoon, or stirred into a little warm water or tea.', 'Take it at bedtime, or when a cough wakes you.', 'Rinse your mouth or brush your teeth afterward. Up to 2 or 3 times a day.'],
   'There is something about being handed a spoonful of honey in the dark that settles a person. I still keep a jar on the shelf by my bed all winter.',
   'Babies under 1 year old: never, in any form, because of the risk of infant botulism. For a child over 1, ask your pediatrician about the amount. People with diabetes: count it as sugar.',
   'No known medicine interactions, but honey is sugar, so plan for it if you take insulin or other diabetes medicines. Use a separate jar and spoon when you are sick so others do not share them.',
   'a cough lasts more than 3 weeks, brings up blood, wakes you nightly for weeks, or comes with high fever, chest pain, wheezing or shortness of breath.')

rx(1, 'Elderberry Syrup', 'For a run-down, sniffly season', 'Syrup · cooked',
   'Black elder (<i>Sambucus nigra</i>) has grown at farm edges for centuries. Its dark berries, always cooked, were simmered into syrups and taken by the spoonful in the cold months.',
   ['½ cup dried black elderberries from a reputable supplier', '2 cups water', '½ cup honey; a saucepan, strainer and clean jar'],
   ['Simmer the berries in the water, uncovered, 30 to 45 minutes, until reduced by half.', 'Mash gently, strain well, and cool to lukewarm. Stir in the honey.', 'Bottle, label and refrigerate; use within 2 weeks. Adults: 1 tablespoon once or twice a day, for a few days.'],
   'Never eat elderberries raw. Raw or unripe berries, leaves, stems and bark can make you very sick; cooking is not a step you skip. I buy dried berries, and throw out any syrup that smells off or molds.',
   'Babies under 1 (honey); children only with a pediatrician\'s approval. Anyone pregnant or breastfeeding: little is known about safety. People with an autoimmune condition, an organ transplant, or who take immune-suppressing medicines.',
   'May work against immune-suppressing medicines such as prednisone, lower blood sugar (diabetes medicines), and add to diuretics and laxatives. Ask your pharmacist.',
   'you have a high fever, trouble breathing or chest pain, symptoms last more than 10 days or worsen, or you are older, pregnant or living with a long-term condition and feel flu-like.')

rx(1, 'Saltwater Gargle', 'For a sore, scratchy throat', 'Gargle',
   'A plain saltwater gargle is about as old and humble as remedies come, and the CDC still lists it among home comforts for a sore throat. Gargling with warm salt water can bring brief relief and help loosen mucus.',
   ['1 cup (8 oz) warm water', '½ teaspoon table salt', 'A clean glass'],
   ['Stir the salt into the warm water until it dissolves completely.', 'Take a mouthful, tip your head back and gargle for 15 to 30 seconds.', 'Spit it out; do not swallow. Repeat until the cup is used, a few times a day.'],
   'Salt was one of the few things every household had, rich or poor. That is why so many old ways begin with it. A comfort does not have to cost much to be worth keeping.',
   'Young children who cannot yet gargle without swallowing. If you follow a low-salt diet for blood pressure, heart or kidney disease, take care not to swallow any.',
   'No known medicine interactions when spat out. Use warm, not hot, water. More salt is not better: a strong mix can sting and dry the throat. Make a fresh cup each time.',
   'a sore throat makes it hard to swallow or breathe, you see blood in saliva or phlegm, it does not improve within a few days or gets worse, or a baby under 3 months has a fever of 100.4°F or higher.')

rx(1, 'Steam', 'For a stuffy, closed-in head', 'Steam · adults',
   'Breathing warm, moist air is a long-standing way to ease a stuffy nose. Studies have not shown that steam changes the course of a cold, but many people find it comforting.',
   ['A warm, steamy shower; or, for adults only:', 'A heat-safe bowl of hot (not boiling) water', 'A large towel, a sturdy table and a chair'],
   ['Easiest: run a warm shower, close the door and breathe slowly for 5 to 10 minutes.', 'Adults: set the bowl on a steady table, sit, close your eyes and lean over it, about 12 inches away, towel over your head.', 'Breathe slowly 5 to 10 minutes; pull back if it feels too hot.'],
   'In winter the kettle is always on in the cabin. On a stuffy morning I simply sit near it with my coffee. Plain steam is enough; it needs nothing added.',
   'Children: never use a bowl of hot water. Steam bowls cause serious scald burns in children; use a warm shower or a cool-mist humidifier. Anyone unsteady, or who could not pull away quickly. Some people with asthma find steam tightens the chest.',
   'No medicine interactions. Never use boiling water or hold the bowl on your lap. Keep children and pets away. Leave out essential oils; they can irritate eyes and airways.',
   'symptoms last more than 10 days or worsen after improving, or you have facial pain and fever for more than 3 to 4 days, a severe headache, wheezing or shortness of breath.')

rx(1, 'Saline Nose Rinse', 'For a dry, blocked nose', 'Rinse · safe water only',
   'Rinsing the nose with salt water is an old practice in many traditions; today\'s squeeze bottles and neti pots sit on every pharmacy shelf. A gentle rinse may help clear thick mucus.',
   ['A rinse bottle or neti pot, with its pre-measured salt packets', 'Distilled or sterile water, or tap water boiled and cooled', 'A sink and a towel'],
   ['Mix one packet with the safe water as the package directs, at lukewarm temperature.', 'Lean over the sink, head tilted, and rinse one side at a time, breathing through your mouth.', 'Blow gently. Wash the device, rinse with safe water and let it air-dry.'],
   'Never use water straight from the tap or the spring. Up here I boil it 3 minutes, because we are above 6,500 feet, and keep it in a clean, closed jar for no more than a day.',
   'Children: ask a pediatrician. People with a weakened immune system should ask their doctor before using any nose rinse. Anyone with a recent nose or ear problem or surgery should ask first.',
   'Tap water can carry germs that are harmless to swallow but can cause rare, serious infections through the nose. Boil it 1 minute (3 above 6,500 feet) and cool, or use distilled or sterile water.',
   'you have a fever, nosebleeds, ear pain, a severe headache, or a stuffy nose that lasts more than 10 days or comes back worse. Stop if rinsing is painful.')

# ---- Soup pot and fireside
rx(2, 'Old-Fashioned Chicken Soup', 'For a cold, tired body', 'Soup pot',
   'Chicken soup on the back of the stove is the winter comfort nearly every culture shares. Warm and easy to eat when nothing else appeals, it keeps a sick person eating and drinking.',
   ['1 to 2 lb bone-in chicken pieces', '1 onion, 2 carrots, 2 celery stalks, chopped', '8 cups water, salt, pepper, a bay leaf, a few thyme sprigs', 'A handful of noodles or rice (optional)'],
   ['Cover the chicken with water, add vegetables and herbs, and simmer gently, covered, about 1 hour.', 'Lift out the chicken; when cool, shred the meat and return it. Cook noodles in the broth if you like.', 'Make sure the chicken has reached 165°F (74°C). Season and serve warm.'],
   'My grandmother never measured. I write the amounts down so you can make it the first time; after that, make it your own way.',
   'Anyone allergic to celery or other ingredients. People on a low-salt diet: go easy on salt and on store-bought broth. Anyone who is vomiting: try clear broth in small sips first.',
   'No medicine interactions in food amounts. Follow any salt or fluid limits your doctor has set. Refrigerate leftovers within 2 hours in shallow containers; eat within 3 to 4 days.',
   'you cannot keep fluids down, notice signs of dehydration (little urine, dizziness, great thirst), or have any warning sign on the safety page.')

rx(2, 'Vegetable-Ginger Broth', 'For sipping when appetite is low', 'Broth',
   'Vegetable broths with a knob of ginger turn up in many winter kitchens. When appetite is gone, a warm cup of clear broth keeps fluids and a little salt going down.',
   ['1 onion, 2 carrots, 2 celery stalks, roughly chopped', 'A 1-inch piece of fresh ginger, sliced', '6 cups water, salt to taste', 'A handful of parsley (optional)'],
   ['Put everything in a pot, bring to a simmer, cover and cook gently for 45 minutes.', 'Strain, season lightly with salt, and let it cool to a comfortable warmth.', 'Sip a cup at a time. Refrigerate the rest; use within 3 to 4 days.'],
   'I keep the peelings and ends from the week\'s cooking in a jar in the cold room. On a grey Sunday they go into the pot. Nothing is wasted in a cabin kitchen.',
   'People allergic to celery or other ingredients. People on a low-salt diet: salt lightly. Ginger caution if you have gallstones or ginger gives you heartburn.',
   'A slice of ginger is a food amount; larger amounts may add to blood thinners, diabetes and blood-pressure medicines. Follow any fluid limits.',
   'you cannot keep fluids down for a day, see signs of dehydration, or a poor appetite lasts more than a few days or comes with weight loss.')

rx(2, 'Warming Foot Soak', 'For cold feet and a chill you cannot shake', 'Soak',
   'Before central heating, a basin of warm water by the fire was how a household warmed someone chilled through. A foot soak before bed is still one of the simplest winter comforts.',
   ['A basin large enough for both feet', 'Comfortably warm water, about 90 to 95°F (32 to 35°C)', 'A thermometer, or your elbow to test it', 'A towel and warm, dry socks'],
   ['Test the water with a thermometer or your elbow, never your feet: warm, never hot.', 'Sit comfortably and soak your feet for 10 to 15 minutes, adding warm water if it cools.', 'Dry well, especially between the toes, and put on warm, dry socks.'],
   'After a day of shoveling snow and splitting wood, my feet have earned this. Whether it is the warmth or simply sitting still, I have never regretted one.',
   'People with diabetes, nerve damage (neuropathy) or poor circulation: do not soak your feet; wash them briefly instead and ask your doctor. Anyone with open cuts, sores or frostbite.',
   'No medicine interactions. Water that feels only warm can still scald skin that has lost feeling. Stand up slowly in case you feel light-headed, and keep a mat down for wet floors.',
   'you notice numbness, color changes, blisters or sores on your feet, especially with diabetes; or feet that stay white, grey or numb after cold exposure (possible frostbite).')

rx(2, 'Moist Winter Air', 'For a dry nose and throat by the stove', 'Humid air',
   'Woodstove households have always kept a kettle of water on the stove in winter, to put moisture back into dry air. A clean cool-mist humidifier does the same; the CDC lists one among comforts for a cold.',
   ['A cool-mist humidifier (best around children), or a kettle on the woodstove', 'Distilled water, and a hygrometer (humidity gauge) if you have one'],
   ['Fill the humidifier with distilled water and set it a few feet from the bed.', 'Keep indoor humidity at 30 to 50 percent, never above 50.', 'Empty and refill it daily; clean it every third day as the maker directs.'],
   'A kettle on the woodstove is my humidifier. I keep it filled, keep it well back from the edge, and keep the little ones I know well away from it.',
   'Some people with asthma or allergies find damp air or mold makes things worse; keep humidity in range. Keep hot-water vaporizers and stove kettles away from children, who can be scalded.',
   'No medicine interactions. A dirty humidifier can spread mold and bacteria, and tap water can spread mineral dust. Wet windows mean the air is too damp.',
   'a stuffy nose lasts more than 10 days, breathing is fast or difficult, or a cough comes with wheezing, chest pain or fever.')

rx(2, 'Rest, Fluids and an Early Night', 'For a body that is asking to stop', 'The oldest comfort',
   'Every grandmother\'s first answer: bed, a blanket and something to drink. The CDC still puts rest and plenty of fluids at the top of its list for a cold. It needs nothing from the store.',
   ['A warm, quiet room and extra blankets', 'A large glass or bottle of water by the bed', 'Warm drinks and broth', 'A thermometer'],
   ['Sleep as much as your body asks; take a day off and stay home if you can.', 'Sip something every hour you are awake. Pale yellow urine is a good sign.', 'Take and write down your temperature morning and evening.'],
   'The hardest remedy for a working man to take is a day in bed. I have learned that one lost day of rest beats a week of dragging myself around.',
   'Nobody needs to avoid rest. If your doctor limits your fluids (for heart failure or kidney disease), follow those limits instead of "plenty of fluids".',
   'Read every label: many cold products share an ingredient, such as acetaminophen, and taking two at once can mean too much. Avoid alcohol, which dries you out. Ask your pharmacist which products suit your medicines.',
   'you are not passing urine, are dizzy or confused, or have any warning sign on the safety page. A fever over 4 days, or symptoms past 10 days, also need a doctor.')

def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def ol(items): return '<ol>' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'
def card(num, r):
    return f'''<div class="rx"><div class="in">
  <div class="rxt"><div class="badge"><small>NO.</small>{num}</div><div><h4>{r["title"]}</h4><div class="for">{r["for_"]}</div></div><span class="tag">{r["tag"]}</span></div>
  <div class="rxb"><div>
    <h5>Traditional use</h5><p>{r["use"]}</p>
    <h5>What you need</h5>{ul(r["need"])}
    <h5>How to make it</h5>{ol(r["how"])}
    <div class="mc"><h5>Medicines &amp; cautions</h5><p>{r["caution"]}</p></div>
  </div><div>
    <div class="sn"><h5>Solomon's note</h5><p>{r["note"]}</p></div>
    <div class="av"><h5>Who should avoid it</h5><p>{r["avoid"]}</p></div>
    <div class="dr"><h5>See a doctor if…</h5><p>{r["doctor"]}</p></div>
  </div></div></div></div>'''

PART2 = 'Part 2 · Fifteen winter comforts'
toc_part(PART2)
num = 0
for gi, (gname, gsub, glead, gbody) in enumerate(GROUPS):
    items = [r for g, r in R if g == gi]
    nums = list(range(num + 1, num + 1 + len(items)))
    chips = ''.join(f'<span><b>{k}</b>{r["title"]}</span>' for k, r in zip(nums, items))
    rng = f'Comforts {nums[0]}–{nums[-1]}'
    head = f'<div class="rxhead"><span>{PART2}</span><span>{gname}</span></div>'
    intro = f'''<div class="gi"><div class="kick">{rng}</div><h2>{gname}</h2>
      <p class="pull" style="margin:0 0 10px">{gsub}</p><p class="lead">{glead}</p><p>{gbody}</p><div class="glist">{chips}</div>
      <div class="gq"><div class="rule"></div><p>"{GQ[gname]}"</p><span>Solomon</span></div></div>'''
    queue = list(zip(nums, items))
    k, r = queue.pop(0)
    pg = page(f'{head}<div class="cards">{intro}{card(k, r)}</div>', cls='rxpage')
    toc_row(gname, pg, rng.replace('Comforts ', ''))
    while queue:
        pair, queue = queue[:2], queue[2:]
        page(f'{head}<div class="cards">' + ''.join(card(k, r) for k, r in pair) + '</div>', cls='rxpage')
    num += len(items)

# ================================================================ Part 3: the winter cupboard
def chk(items): return '<ul class="chk" style="columns:1">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
n = page('''<div class="kick">Part 3 · Ready for the season</div><h2>Keeping a winter cupboard</h2>
  <p class="lead">When the road closes, the store is a long way off. Every fall I stock one shelf for the cold months, so nobody has to go
  out in a storm for a jar of honey.</p>
  <div class="two">
   <div><h3 style="margin-top:4px">The pantry shelf</h3>''' + chk(['Honey (pasteurized), labeled "not for babies under 1"', 'Lemons, or bottled lemon juice', 'Fresh ginger (keeps weeks in the fridge; freezes well)', 'Dried thyme, peppermint, chamomile, in airtight jars', 'Dried black elderberries, from a reputable supplier', 'Table salt', 'Broth, soup makings, rice or noodles', 'Plenty of tea, and water']) + '''</div>
   <div><h3 style="margin-top:4px">The sick-day kit</h3>''' + chk(['A working thermometer', 'Tissues and a lined wastebasket', 'Soap and hand towels for each person', 'A cool-mist humidifier and distilled water', 'A nose-rinse bottle, salt packets and distilled water', 'Any cold medicines your doctor or pharmacist has okayed', 'An up-to-date list of your medicines', 'Phone numbers (worksheet at the back)']) + '''</div>
  </div>
  <h3>How long things keep</h3>
  <div class="two" style="gap:6px 22px"><ul class="ticks" style="margin:0">
   <li><b>Dried herbs:</b> airtight glass, cool and dark, away from the stove. Use within about a year, sooner if color and scent fade.</li>
   <li><b>Honey:</b> keeps a very long time, sealed. If it crystallizes, warm the jar gently in warm water.</li></ul>
   <ul class="ticks" style="margin:0">
   <li><b>Homemade syrup:</b> refrigerated, within 2 weeks. Soup and broth: 3 to 4 days in the fridge, or freeze.</li>
   <li><b>Anything that looks, smells or tastes off</b> goes in the compost, not in you.</li></ul></div>
  <h3>Label every jar</h3>
  <div class="label"><div><b>Dried Thyme</b><span><i style="font-style:italic">Thymus vulgaris</i>, leaf · bought 10/14/2026</span>
   <span>Use by 10/2027</span><span style="color:var(--warn);font-weight:700">Not if allergic to mint-family plants</span></div></div>
  <div class="parch" style="margin-top:14px"><p style="margin:0"><b>Keep it safe:</b> store the shelf out of reach of children and pets,
  apart from cleaning supplies, and never in old food or drink containers someone could mistake for something else.</p></div>''')
toc_part('Part 3 · Ready for the season'); toc_row('Keeping a winter cupboard', n)

n = page('''<div class="kick">Part 3 · Ready for the season</div><h2>Caring for someone at home</h2>
  <p class="lead">Most winters, somebody in the house gets sick. Looking after them well is the oldest comfort of all, and it means watching
  as well as fussing.</p>
  <div class="two">
   <div><h3 style="margin-top:4px">Looking after them</h3>
    <ul class="ticks">
     <li><b>Keep them resting</b> in a warm, quiet room, with water within reach.</li>
     <li><b>Offer fluids often:</b> water, warm cups, broth, a little at a time.</li>
     <li><b>Keep notes:</b> temperature, what they drank, how they seem. The sick-day log at the back is made for this.</li>
     <li><b>Know their medicines</b> before you offer any herb, and check with their pharmacist.</li>
     <li><b>Children:</b> no honey under 1, no steam bowls, no peppermint oil, and ask the pediatrician before any herb or cold medicine.</li>
    </ul></div>
   <div><h3 style="margin-top:4px">Looking after the rest of you</h3>
    <ul class="ticks">
     <li>Wash your hands with soap and water after caring for them.</li>
     <li>Give them their own cup, towel and honey spoon.</li>
     <li>Open a window for a few minutes a day when the weather allows.</li>
     <li>Clean door handles, taps and phones they touch.</li>
     <li>If you are at higher risk from flu yourself, ask your doctor what to do if someone in the house has it.</li>
    </ul></div>
  </div>
  <div class="warnbox"><h3>Watch for these, and act on them</h3>
   <div class="two" style="gap:4px 18px"><ul class="dots" style="margin:0">
    <li>Fast or difficult breathing, or bluish lips or face</li><li>Chest pain or pressure</li>
    <li>Confusion, or hard to wake</li><li>No urine, or no tears when crying (children)</li></ul>
   <ul class="dots" style="margin:0"><li>A seizure</li><li>Fever or cough that improves, then returns or worsens</li>
    <li>A long-term condition getting worse</li><li>Any baby under 3 months with a temperature of 100.4°F or higher</li></ul></div>
   <p style="margin:6px 0 0">For the most serious signs, call 911. For the rest, call the doctor today.</p></div>
  <div class="quote" style="margin-top:18px">"The best nurse in any house is the one who notices."<span>Solomon</span></div>''')
toc_row('Caring for someone at home', n)

# ================================================================ Part 4: an honest word
n = page('''<div class="kick">Part 4 · An honest word</div><h2>What the research says, in general</h2>
  <p class="lead">People ask me, "Does it work?" The honest answer is that it depends on the comfort, and on what you mean by "work."
  None of these shortens a cold or prevents one. Here is the general picture, as plainly as I can give it.</p>
  <div class="rs">
   <div><h3>Some supporting research</h3><p>Recommended by health agencies for comfort, or studied with some encouraging results.</p>
    <ul><li>Rest and plenty of fluids (CDC)</li><li>Honey for cough in anyone over 1 year old (CDC; small studies on night-time cough)</li>
    <li>Saltwater gargles for a sore throat (CDC)</li><li>A clean cool-mist humidifier (CDC)</li>
    <li>Saline nose rinses, when made with safe water (FDA)</li></ul></div>
   <div><h3>Mixed or limited</h3><p>Studied, but the results are preliminary, disagree, or are too few to say much.</p>
    <ul><li>Elderberry for cold and flu symptoms (preliminary)</li><li>Ginger (studied mostly for nausea, not colds)</li>
    <li>Peppermint (most studies use oil capsules, not tea)</li><li>Chamomile for sleep</li>
    <li>Steam (no consistent benefit for colds in reviews, and a real burn risk)</li></ul></div>
   <div><h3>Mainly tradition</h3><p>Used for generations, with little good research in people.</p>
    <ul><li>Thyme tea (traditional use in Europe for cough with colds)</li><li>Chicken soup and broth</li>
    <li>Warm foot soaks</li><li>Hot honey and lemon</li></ul></div>
  </div>
  <h3>How I think about it</h3>
  <ul class="ticks">
   <li><b>Tradition is not proof.</b> A comfort used for a thousand years may simply be pleasant and harmless, or it may carry a risk nobody
   connected to it.</li>
   <li><b>"Natural" does not mean safe.</b> Raw elderberries and peppermint oil are both "natural." The amount, the preparation and the person
   all matter.</li>
   <li><b>Herbs and supplements are not FDA-approved to treat any disease</b>, and store-bought products vary in strength and purity.</li>
   <li><b>Some things have real help to offer.</b> For people at higher risk from flu, prescription flu medicines from a doctor work best when
   started early. Do not let a cup of tea delay that call.</li>
   <li><b>Comfort is still worth something.</b> Warmth, rest and a full cup make an ordinary bad week easier.</li>
  </ul>''')
toc_part('Part 4 · An honest word'); toc_row('What the research says, in general', n)

# ================================================================ Part 5: worksheets
inv = ''.join('<tr>' + '<td></td>' * 5 + '</tr>' for _ in range(19))
n = page(f'''<div class="kick">Part 5 · Worksheets</div><h2>My winter cupboard inventory</h2>
  <p style="font-size:12px">List every herb, tea, honey and supply on your winter shelf. Check the dates each fall, and clear out anything old.</p>
  <table class="log"><tr><th style="width:28%">Item (and Latin name)</th><th style="width:16%">Where I got it</th>
   <th style="width:14%">Date bought / made</th><th style="width:12%">Use by</th><th>Who should not use it</th></tr>{inv}</table>
  <p class="small" style="margin-top:8px">Copy this page when it fills up. Remember: honey is never for babies under 1.</p>''')
toc_part('Part 5 · Worksheets'); toc_row('My winter cupboard inventory', n)

lg = ''.join('<tr>' + '<td></td>' * 6 + '</tr>' for _ in range(18))
n = page(f'''<div class="kick">Part 5 · Worksheets</div><h2>Sick-day log</h2>
  <p style="font-size:12px">One line every morning and evening. If you call the doctor, this page tells them what they need to know.</p>
  <table class="log"><tr><th style="width:12%">Date &amp; time</th><th style="width:10%">Temp.</th><th style="width:24%">Symptoms</th>
   <th style="width:16%">Fluids today</th><th style="width:20%">Comforts &amp; medicines taken</th><th>Better / same / worse</th></tr>{lg}</table>
  <p class="small" style="margin-top:8px"><b>Call the doctor</b> for a fever over 4 days, symptoms past 10 days, or feeling better and then worse.
  <b>Call 911</b> for trouble breathing, chest pain, confusion or a seizure.</p>''')
toc_row('Sick-day log', n)

med = ''.join('<tr>' + '<td></td>' * 4 + '</tr>' for _ in range(5))
herb = ''.join('<tr>' + '<td></td>' * 4 + '</tr>' for _ in range(4))
n = page(f'''<div class="kick">Part 5 · Worksheets</div><h2 style="margin-bottom:8px">Herb-and-medicine check</h2>
  <p style="font-size:12px;margin-bottom:8px">Fill this in and take it, with this book, to your doctor or pharmacist before cold season starts.
  Include over-the-counter cold medicines, vitamins and supplements.</p>
  <table class="log"><tr><th style="width:30%">My medicines</th><th style="width:16%">Dose</th><th style="width:18%">How often</th><th>What it is for</th></tr>{med}</table>
  <table class="log" style="margin-top:10px"><tr><th style="width:30%">Herbs, teas &amp; syrups I want to use</th><th style="width:16%">How much</th><th style="width:18%">How often</th><th>Why</th></tr>{herb}</table>
  <h3 style="margin-top:12px">Please check any that apply to me</h3>
  <ul class="chk"><li>Pregnant, trying to conceive, or breastfeeding</li><li>Diabetes or blood-sugar medicines</li><li>High blood pressure or a heart condition</li>
   <li>Blood thinner, daily aspirin, or a bleeding disorder</li><li>Kidney or liver condition, or a fluid or salt limit</li><li>Asthma or lung disease</li>
   <li>Autoimmune condition, transplant, or immune-suppressing medicine</li><li>Acid reflux (GERD) or gallstones</li><li>Diuretics ("water pills") or laxatives</li>
   <li>Surgery or dental work coming up</li><li>Allergies (ragweed, daisies, mint family): __________</li><li>65 or older</li></ul>
  <h3 style="margin-top:10px">Questions to ask</h3>
  <ol class="dots" style="margin-bottom:4px"><li>Which of these herbs are safe with my medicines and health conditions?</li><li>Which over-the-counter cold medicines are right for me?</li>
   <li>Am I at higher risk from flu, and what should I do if I get it?</li><li>What signs should make me call you?</li></ol>
  <p style="font-size:11.5px;margin:6px 0 0"><b>Answers and advice</b> &nbsp;<span class="small">Date: __________ &nbsp; Spoke with: ______________________</span></p>
  <div class="lines"><div></div><div></div></div>''')
toc_row('Herb-and-medicine check', n)

def fill(rows): return '<div class="fill">' + ''.join(f'<span>{r}</span><i></i>' for r in rows) + '</div>'
n = page('''<div class="kick">Part 5 · Worksheets</div><h2>Emergency numbers</h2>
  <p style="font-size:12px">Fill this in today, while all is well. Post a copy by the phone; winter storms are no time to go looking.</p>
  <div class="two stretch" style="grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:12px">
   <div class="warnbox" style="margin:0;text-align:center"><h3 style="font:800 30px 'Playfair Display',serif;margin:0">911</h3><p style="margin:2px 0 0;font-size:11px">Emergencies: breathing trouble, chest pain, confusion, seizure</p></div>
   <div class="green" style="text-align:center"><h3 style="font:800 18px 'Playfair Display',serif;margin:6px 0 4px">1-800-222-1222</h3><p style="margin:0;font-size:11px">Poison Help, 24 hours, free and confidential</p></div>
   <div class="parch" style="text-align:center"><h3 style="font:800 30px 'Playfair Display',serif;margin:0">988</h3><p style="margin:2px 0 0;font-size:11px">Suicide &amp; Crisis Lifeline: call or text, any hour</p></div>
  </div>''' +
  fill(['My doctor', 'Pediatrician', 'Pharmacy', 'Nearest urgent care', 'Nearest emergency room', 'Emergency contact', 'A nearby neighbor', 'Road / snow-plow info']) +
  '''<h3>Directions to my home</h3>
  <p class="small" style="margin:-3px 0 2px">Written for someone who has never been there, in winter: road names, landmarks, the turn that is easy to miss under snow.</p>
  <div class="lines"><div></div><div></div><div></div></div>
  <h3>Health notes for an emergency</h3>''' +
  fill(['My allergies', 'Medicine list kept at', 'Health conditions']))
toc_row('Emergency numbers', n)

# ================================================================ sources
def src(org, items): return f'<div class="srcg"><h3>{org}</h3><ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul></div>'
n = page(f'''<div class="kick">Sources</div><h2>Where these facts come from</h2>
  <p class="lead" style="font-size:13px">I am not a medical professional, so I checked the safety facts in this book against U.S. government
  health agencies. <b>Facts checked {CHECKED}.</b> Web pages change; look up the current versions, and ask your own doctor or pharmacist.</p>
  <div class="srcs">''' +
  src('National Center for Complementary and Integrative Health (NCCIH, NIH)', [
    'Elderberry (European elder) fact sheet · nccih.nih.gov/health/elderberry',
    'Ginger fact sheet · nccih.nih.gov/health/ginger',
    'Peppermint Oil fact sheet · nccih.nih.gov/health/peppermint-oil',
    'Chamomile fact sheet · nccih.nih.gov/health/chamomile',
    'Flu and Colds: what the science says · nccih.nih.gov/health/flu',
    'Herb-Drug Interactions · nccih.nih.gov/health/providers/digest/herb-drug-interactions-science']) +
  src('Centers for Disease Control and Prevention (CDC)', [
    'Manage Common Cold · cdc.gov/common-cold/treatment',
    'Sore Throat Basics · cdc.gov/sore-throat/about',
    'Chest Cold (Acute Bronchitis) Basics · cdc.gov/acute-bronchitis/about',
    'Signs and Symptoms of Flu (emergency warning signs) · cdc.gov/flu/signs-symptoms',
    'People at Increased Risk for Flu Complications · cdc.gov/flu/highrisk',
    'Treating Flu with Antiviral Drugs · cdc.gov/flu/treatment/antiviral-drugs.html',
    'Botulism Prevention; Foods and Drinks to Avoid or Limit (infants) · cdc.gov/botulism/prevention',
    'How to Safely Rinse Sinuses · cdc.gov/naegleria/prevention/sinus-rinsing.html']) +
  src('Other U.S. government sources', [
    'FDA: Is Rinsing Your Sinuses With Neti Pots Safe? · fda.gov/consumers/consumer-updates',
    'EPA: Use and Care of Home Humidifiers · epa.gov/indoor-air-quality-iaq',
    'NIDDK (NIH): Diabetes &amp; Foot Problems · niddk.nih.gov',
    'USDA FSIS: leftovers and safe minimum cooking temperatures · fsis.usda.gov']) +
  src('Medical references consulted for herb cautions', [
    'European Medicines Agency: Thyme (Thymi herba) herbal summary · ema.europa.eu',
    'Memorial Sloan Kettering, About Herbs: elderberry, peppermint, chamomile · mskcc.org',
    'Mount Sinai Health Library: elderberry, peppermint · mountsinai.org',
    'Published burns-unit reports on steam-inhalation scalds in children, and a Cochrane review of steam for the common cold']) +
  '''</div>
  <div class="note"><p><b>A note on honesty:</b> where sources disagreed or evidence was thin, I chose the more cautious advice. If you find
  something here that has changed, trust the current guidance from your doctor and these agencies over this book.</p></div>''')
toc_part('Sources and closing'); toc_row('Where these facts come from', n)

# ================================================================ closing
page(f'''<div class="kick">A closing note</div><h2>Until the thaw</h2>
  <p class="lead">Winter on the mountain is long, and some years it is hard. But I have come to love the way it slows everything down: the
  kettle on the stove, the soup on the back burner, the early dark that sends everyone to bed in good time.</p>
  <p>The comforts in this book are small ones. A cup of ginger will not change the course of a cold, and I would never tell you it could.
  What these old ways offer is care: something warm in your hands, someone looking in on you, and the good sense to rest when your body
  asks. And I have tried to add what my grandmother would have wanted to know: which herbs quarrel with which medicines, who should step
  back, and when the kindest thing to do is pick up the phone.</p>
  <p>Stock your cupboard this week. Fill in the numbers at the back. Pick one cup to learn well. Next week there will be another small book
  from the cabin, and the kettle will be on.</p>
  <div class="quote" style="margin-top:28px">"Keep warm, keep resting, keep watch,<br>and never be too proud to call the doctor."<span>Solomon Reed</span></div>
  <div class="legal"><b>Important information.</b> This book offers general education about traditional comfort practices only. It is not
  medical advice, and it is not a substitute for diagnosis, treatment or advice from a physician or other qualified healthcare professional.
  Always consult your physician before using any remedy in this book, and follow their guidance over anything written here, especially if you
  are pregnant or breastfeeding, caring for a child, are older, have a health condition or take any medicine. No results are promised or
  implied; individual responses vary, and any plant can cause side effects or allergic reactions. Herbs and supplements are not approved by
  the U.S. Food and Drug Administration (FDA) to treat, cure or prevent any disease. In an emergency, call 911. Facts checked {CHECKED}.<br><br>
  Solomon Reed is an AI-generated digital creator; he and his story are fictional. © 2026 App Planet USA. All rights reserved. For personal
  use only; please do not copy, share or resell.</div>''')

# ================================================================ toc
rows = ''
for t in TOC:
    if t[0] == 'part': rows += f'<tr class="part"><td colspan="3">{t[1]}</td></tr>'
    else:
        _, k, label, pn = t
        rows += f'<tr><td class="k">{k}</td><td>{label}</td><td class="n">{pn}</td></tr>'
toc_html = f'''<div class="kick">Inside this book</div><h2>Contents</h2><table class="toc">{rows}
  <tr><td class="k"></td><td>Until the thaw: a closing note</td><td class="n">{len(P)}</td></tr></table>'''
idx = []
for i, (cls, body) in enumerate(P, 1):
    for m in re.finditer(r'<small>NO\.</small>(\d+)</div><div><h4>([^<]+)</h4>', body):
        idx.append((int(m.group(1)), m.group(2), i))
idx_html = '<div class="kick" style="margin-top:16px">The 15 winter comforts at a glance</div><div class="ridx" style="grid-template-rows:repeat(5,auto)">' + ''.join(
    f'<div><b>{k}</b><span>{t}</span><i>{p}</i></div>' for k, t, p in sorted(idx)) + '</div>'
P = [(c, toc_html + idx_html if b == '__TOC__' else b) for c, b in P]

def smart(html):  # curly quotes in text nodes only (tags, attributes, CSS and the data URI are left alone)
    parts = re.split(r'(<[^>]+>)', html)
    for k, t in enumerate(parts):
        if t.startswith('<') or ('"' not in t and "'" not in t): continue
        t = re.sub(r'(^|[\s(\[])"', '\\1\u201c', t)
        parts[k] = t.replace('"', '\u201d').replace("'", '\u2019')
    return ''.join(parts)
P = [(c, smart(b)) for c, b in P]
FOOT = 'Solomon Reed is an AI-generated digital creator. Not medical advice.'
out = []
for i, (cls, body) in enumerate(P, 1):
    folio = '' if cls == 'cover' else f'<div class="folio"><span><b>{TITLE}</b> · {FOOT}</span><span>{i}</span></div>'
    out.append(f'<section class="page {cls}">{body}{folio}</section>')
css = open(os.path.join(D, 'style.css')).read()
open(os.path.join(D, 'plan.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>{"".join(out)}</body></html>')
print('pages', len(P))
