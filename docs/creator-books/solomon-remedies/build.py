#!/usr/bin/env python3
"""Solomon Reed: 25 Old-Time Remedies, Plant Wisdom for Everyday Comfort -> plan.html, then render.cjs -> PDF.
One <section class="page"> per US Letter page. cover.jpg (same folder) is embedded full-bleed on the cover."""
import base64, os, re
D = os.path.dirname(os.path.abspath(__file__))
photo = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(D, 'cover.jpg'), 'rb').read()).decode()
TITLE = '25 Old-Time Remedies'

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
  <h1><span class="n">25</span> Old-Time Remedies<em>Plant Wisdom for Everyday Comfort</em></h1>
  <p class="sub">Long-forgotten kitchen and garden remedies, with the safety notes our grandparents didn't have</p></div>
  <div class="aifoot">Solomon Reed is an AI-generated digital creator. Not medical advice. Always consult your physician.</div>''', cls='cover')

# ================================================================ welcome
n = page('''<div class="kick">Welcome</div><h2>Come in and sit a while.</h2>
  <p class="lead">My name is Solomon Reed. I live in a small cabin high in the mountains, at the end of a long dirt road, with a woodstove,
  a rain barrel, a kitchen garden and more quiet than most people know what to do with.</p>
  <p>I am not a doctor, a nurse or an herbalist with letters after my name. I am a man who has spent a lifetime paying attention to plants
  and to the people who knew them. My grandmother kept a shelf of jars and tins in her kitchen, each with a handwritten label, and she knew
  what every one was for: a cup for a scratchy throat, a soak for tired feet, a leaf for a bee sting. She learned it from her mother, who
  learned it from hers. Very little of it was ever written down.</p>
  <p>This book is my attempt to write some of it down, carefully. These are the old ways: honey and lemon, salt water, ginger and chamomile,
  warm cloths and cool ones. They are the small comforts families leaned on long before there was a pharmacy in every town. Many have
  been nearly forgotten. Some still deserve a place in a modern home.</p>
  <div class="pull">Our grandparents had wisdom. What they did not always have was what we know now about allergies, medicines, and when a
  small problem is really a big one. This book tries to give you both.</div>
  <h3>How to use this book</h3>
  <ul class="ticks">
   <li><b>Read the two safety pages first.</b> They are the most important pages in this book.</li>
   <li><b>Learn the eight basic preparations</b> in Part 2. Nearly every remedy is built on one of them.</li>
   <li><b>Use the remedy cards for minor, everyday complaints only.</b> Every card tells you who should avoid it and when to see a doctor.</li>
   <li><b>Take the herb-and-medicine check to your doctor or pharmacist</b> before you begin, especially if you take any medicine.</li>
   <li><b>Start small.</b> Try one remedy at a time, keep notes in the remedy log, and pay attention to how you feel.</li>
  </ul>
  <p style="margin-top:10px">Above all, use your common sense. These remedies are meant to make an ordinary bad day a little easier. They are
  not meant to keep you from the care you need.</p>
  <div class="grid3"><div class="box"><b>25</b><span>remedy cards, each with its own safety notes</span></div>
  <div class="box"><b>8</b><span>simple preparations from the old apothecary</span></div>
  <div class="box"><b>4</b><span>worksheets, including a check to take to your pharmacist</span></div></div>
  <p class="sig">With warmth from the mountain, Solomon</p>''')
toc_part('Before you begin'); toc_row('Welcome from Solomon', n)

# ================================================================ safety 1
n = page('''<div class="kick">Before you begin</div><h2>Read this first</h2>
  <p class="lead">The remedies in this book are traditional comfort practices for <b>minor, everyday complaints</b>: a scratchy throat, a queasy
  stomach, tired muscles, a bug bite. They are not a treatment for any illness, and they are never a replacement for medical care.</p>
  <div class="warnbox"><h3>Talk to your doctor before using any remedy if you:</h3>
  <ul class="dots">
   <li>are pregnant, trying to become pregnant, or breastfeeding;</li>
   <li>are caring for a child (ask a pediatrician first; the amounts in this book are for adults);</li>
   <li>are an older adult, especially if you take several medicines;</li>
   <li>have a long-term condition, such as heart, kidney or liver disease, diabetes, high blood pressure, asthma, an autoimmune
   condition, a bleeding disorder or a seizure disorder;</li>
   <li>take any prescription medicine, or have surgery or dental work coming up;</li>
   <li>have ever reacted badly to a plant, a food or a pollen.</li>
  </ul></div>
  <div class="two">
   <div class="parch"><h3 style="margin-top:0">Herbs can interact with medicines</h3>
    <p>Plants contain active substances. Some can strengthen, weaken or change the way a medicine works. Ask your pharmacist before
    using any herb if you take:</p>
    <ul class="dots" style="margin:0"><li>blood thinners (such as warfarin), or daily aspirin</li><li>diabetes medicines, including insulin</li>
    <li>blood-pressure or heart medicines, including diuretics and digoxin</li><li>antidepressants, sedatives or sleep medicines</li>
    <li>birth control or other hormone medicines</li><li>thyroid medicines</li><li>medicines that suppress the immune system</li><li>seizure medicines</li></ul></div>
   <div class="parch"><h3 style="margin-top:0">Allergies, sources and identification</h3>
    <ul class="dots" style="margin:0">
     <li><b>Herbs can cause allergies</b>, from a mild rash to a severe reaction. Try one new remedy at a time, in a small amount.</li>
     <li><b>Buy from reputable suppliers</b> that list each plant's Latin name. Choose food-grade herbs from sellers who test for purity.</li>
     <li><b>Never forage a plant you cannot identify with complete certainty.</b> Some poisonous plants closely resemble harmless ones.
     If in doubt, leave it out.</li>
     <li><b>Never give honey to a baby under 1 year old</b>, in any form.</li>
     <li><b>Stop any remedy</b> that makes you feel worse.</li>
    </ul></div>
  </div>
  <div class="note"><p><b>A simple rule of thumb:</b> if a complaint is serious, lasts longer than a few days, keeps getting worse, or simply
  worries you, see a doctor. When you do, tell them about every herb, tea and supplement you use.</p></div>''')
toc_row('Read this first: safety', n)

# ================================================================ safety 2
n = page('''<div class="kick">Before you begin</div><h2>Knowing when to call for help</h2>
  <p class="lead">The most important piece of old-time wisdom is knowing when the kitchen is not enough. Learn these signs before you need them.</p>
  <div class="warnbox"><h3>Call 911 right away for:</h3>
  <ul class="dots">
   <li>trouble breathing, or swelling of the face, lips, tongue or throat;</li>
   <li>chest pain, pressure or tightness, or pain spreading to the arm, jaw or back;</li>
   <li>signs of a stroke: a drooping face, weakness in an arm, slurred or strange speech, sudden confusion, a sudden severe headache or
   loss of balance;</li>
   <li>fainting, unresponsiveness or a seizure;</li>
   <li>bleeding that will not stop with firm pressure;</li>
   <li>a serious burn or injury, especially to the head;</li>
   <li>a high fever with a stiff neck, a severe headache, or a rash that does not fade when pressed.</li>
  </ul>
  <p style="margin:4px 0 0">For thoughts of harming yourself, call or text <b>988</b> (Suicide &amp; Crisis Lifeline) at any hour; if someone is in immediate danger, call 911.</p></div>
  <div class="two stretch">
   <div class="green"><h3>Poison Help: 1-800-222-1222</h3>
    <p>If someone swallows an herb, an essential oil, a medicine, or anything else they should not, call Poison Help. It is free,
    confidential and open 24 hours a day across the United States.</p>
    <p style="margin:0">If the person is not breathing, will not wake up, or is having a seizure, call 911 first.</p></div>
   <div class="parch"><h3 style="margin-top:0">See a doctor soon if:</h3>
    <ul class="dots" style="margin:0">
     <li>a complaint lasts longer than the time given on its card, or about a week;</li>
     <li>it gets worse instead of better;</li>
     <li>an adult has a fever of 103°F (39.4°C) or higher, or any baby under 3 months has a temperature of 100.4°F (38°C) or higher;</li>
     <li>you cannot keep fluids down, or notice signs of dehydration;</li>
     <li>you have pain that wakes you at night, or a new symptom you do not understand.</li>
    </ul></div>
  </div>
  <div class="pull" style="margin-top:18px">Living far from town has taught me this above all: plan for help before you need it. Keep your
  emergency numbers by the phone, know the way to your nearest emergency room, and write down directions to your home for someone who has
  never been there. There is a page for all of that at the back of this book.</div>''')
toc_row('Knowing when to call for help', n)

page('__TOC__')

# ================================================================ Part 2: apothecary
def prep(name, sub, body, used):
    return f'<div class="prep"><b>{name}</b><i>{sub}</i><p>{body}</p><p class="small" style="margin:0"><b style="display:inline;font:700 10.8px Inter;color:var(--amber)">Used in:</b> {used}</p></div>'

n = page('''<div class="kick">Part 2 · The old-time apothecary</div><h2>Eight simple preparations</h2>
  <p class="lead">Nearly every remedy in this book is built on one of eight old methods. Learn them once and you will be able to read an old
  family recipe with understanding, and with care.</p>
  <div class="preps">''' +
  prep('1. Infusion (tea)', 'For leaves and flowers',
       'Pour just-boiled water over the herb, cover the cup, and steep for 5 to 15 minutes before straining. Covering matters: the fragrant '
       'part of an herb rises with the steam. A usual measure is 1 to 2 teaspoons of dried herb, or about three times as much fresh, per cup '
       'of water. A few plants, such as marshmallow root, are steeped in cool water for several hours instead; this is called a <b style="display:inline;font:inherit;font-weight:700;color:inherit">cold infusion</b>.',
       'chamomile, peppermint, lemon balm, thyme, fennel, marshmallow') +
  prep('2. Decoction', 'For roots, bark, seeds and berries',
       'Tough plant parts give up their flavor slowly, so they are simmered rather than steeped. Put the herb in cold water, bring it to a '
       'gentle simmer, cover, and keep it there for 10 to 20 minutes, then strain. Keep the heat low: a hard boil drives off the aroma and '
       'can turn the drink bitter.',
       'ginger, cinnamon-ginger, elderberry (simmered longer)') +
  prep('3. Honey syrup', 'For a spoonful that keeps',
       'A strong decoction, cooled to lukewarm and stirred together with honey. The honey makes it pleasant to take, but a homemade syrup '
       'is not shelf-stable: keep it in the refrigerator, label it, and use it within about two weeks. <b style="display:inline;font:inherit;font-weight:700;color:var(--warn)">Never give honey to a baby under 1 year old.</b>',
       'elderberry syrup; honey also sweetens several teas') +
  prep('4. Steam', 'Warm, moist air',
       'A bowl of hot (never boiling) water on a steady table, a towel draped over the head, eyes closed, 5 to 10 minutes of slow breathing. '
       'A warm, steamy shower gives much the same comfort with less risk, and it is the only steam method to use for children: '
       'bowls of hot water cause serious scald burns every year.',
       'steam inhalation for a stuffy head') +
  '''</div>
  <div class="parch" style="margin-top:16px"><h3 style="margin-top:0">Kitchen rules for every preparation</h3>
   <div class="two" style="gap:6px 22px"><ul class="ticks" style="margin:0">
    <li><b>Clean hands, clean tools.</b> Wash everything in hot, soapy water first.</li>
    <li><b>Make small batches.</b> Fresh is safer, and you waste less.</li>
    <li><b>One new remedy at a time</b>, so you know what agrees with you.</li></ul>
   <ul class="ticks" style="margin:0">
    <li><b>Mind the heat.</b> Let drinks cool before sipping; test compresses on your wrist.</li>
    <li><b>Label and date</b> anything you do not use the same day.</li>
    <li><b>Follow the card.</b> Amounts and times are given for a reason.</li></ul></div></div>
  <div class="quote" style="margin-top:26px">"The old cooks measured with their hands.<br>We can honor them and still use a spoon."<span>Solomon</span></div>''')
toc_part('Part 2 · The old-time apothecary'); toc_row('Eight simple preparations', n)

n = page('''<div class="kick">Part 2 · The old-time apothecary</div><h2>Eight simple preparations, continued</h2>
  <div class="preps">''' +
  prep('5. Compress', 'Warmth or cool, on a cloth',
       'A clean cloth soaked in warm or cool water, wrung out and laid on the skin. Warm compresses are the old comfort for tired, stiff '
       'muscles; cool ones for minor bumps, bites and swelling. Use them for 10 to 20 minutes at a time, and check the skin as you go.',
       'cool compress, warm compress') +
  prep('6. Poultice', 'A mash laid on the skin',
       'Fresh or moistened plant material, crushed into a soft mash, laid directly on the skin and covered with a clean cloth. Old poultices '
       'used leaves, oats, bread or clay. Use clean material, only on minor complaints of unbroken or barely broken skin, and only with a '
       'plant you can identify with certainty.',
       'plantain leaf for a minor bite or sting') +
  prep('7. Gargle', 'Swish, then spit',
       'A cooled tea or a little salt dissolved in warm water, gargled at the back of the throat for 15 to 30 seconds and then spat out. '
       'A gargle is not meant to be swallowed, which is why gargles are not suitable for young children who cannot yet do this reliably.',
       'saltwater gargle, sage gargle') +
  prep('8. Salve', 'Oil, herb and beeswax',
       'An herb steeped in gently warmed oil, strained, then thickened with melted beeswax so it stays where you put it. A good starting ratio '
       'is about 1 ounce of beeswax to 1 cup of infused oil; more wax gives a firmer salve. Keep water out of the jar, and use salves on '
       'clean skin only, never on deep or infected wounds.',
       'calendula salve') +
  '''</div>
  <div class="two" style="margin-top:16px">
   <div class="parch"><h3 style="margin-top:0">A word about measuring</h3>
    <p>Old recipes say "a pinch" and "a handful." In this book a <b>teaspoon</b> is a level 5 mL measuring spoon, a <b>tablespoon</b> is
    15 mL, and a <b>cup</b> is 8 fluid ounces (about 240 mL).</p>
    <p style="margin:0">Stronger is not better. More herb, or a longer steep, can mean more side effects rather than more comfort. Follow the
    amounts on each card.</p></div>
   <div class="warnbox" style="margin:0"><h3>What this book leaves out, and why</h3>
    <p style="margin-bottom:5px">Some old practices have no place in a modern home. You will not find:</p>
    <ul class="dots" style="margin:0"><li>essential oils taken by mouth</li><li>comfrey taken by mouth, or pennyroyal in any form</li>
    <li>colloidal silver</li><li>undiluted vinegar, or raw elderberries</li><li>honey for babies</li></ul></div>
  </div>
  <div class="quote" style="margin-top:26px">"Tradition is worth honoring.<br>It is not worth a trip to the emergency room."<span>Solomon</span></div>''')
toc_row('Eight simple preparations, continued', n)

n = page('''<div class="kick">Part 2 · The old-time apothecary</div><h2>Tools, storage and labels</h2>
  <p class="lead">My grandmother's shelf was not fancy, but it was clean, dry and clearly labeled. That is still the whole secret.</p>
  <div class="two">
   <div><h3 style="margin-top:4px">Simple tools</h3>
    <ul class="ticks">
     <li>A kettle and a small stainless-steel or enamel saucepan</li>
     <li>A fine-mesh strainer and a few squares of cheesecloth</li>
     <li>Measuring spoons and a measuring cup</li>
     <li>Glass jars with tight lids, washed in hot soapy water and dried completely</li>
     <li>A mortar and pestle, for crushing seeds</li>
     <li>A double boiler, or a heat-safe bowl set over a pot of simmering water</li>
     <li>Clean cotton cloths, washcloths and towels</li>
     <li>Labels and a permanent marker</li>
    </ul></div>
   <div><h3 style="margin-top:4px">How long things keep</h3>
    <ul class="ticks">
     <li><b>Dried herbs:</b> airtight glass, in a cool, dark place away from the stove. Use within about a year, sooner if color and scent fade.
     Whole seeds and roots keep longer than leaves and powders.</li>
     <li><b>Teas and decoctions:</b> best made fresh. Refrigerate leftovers and use within 24 hours.</li>
     <li><b>Honey syrups:</b> refrigerated, within about two weeks.</li>
     <li><b>Salves:</b> cool and dark, about a year, as long as no water gets in.</li>
     <li><b>Anything that looks, smells or tastes off</b> goes in the compost, not in you.</li>
    </ul></div>
  </div>
  <h3>Label every jar</h3>
  <p>Write down what it is (with the plant's Latin name), what is in it, the date you made or bought it, a use-by date, and anyone who should
  not use it. An unlabeled jar is a guess, and guessing has no place on a remedy shelf.</p>
  <div class="label"><div><b>Elderberry Syrup</b><span><i style="font-style:italic">Sambucus nigra</i>, dried berries, water, honey</span>
   <span>Made 11/02/2026 · Use by 11/16/2026</span><span style="color:var(--warn);font-weight:700">Keep refrigerated · Not for babies under 1</span></div></div>
  <div class="two" style="margin-top:18px">
   <div class="warnbox" style="margin:0"><h3>No honey before the first birthday</h3>
    <p style="margin:0">Honey can carry spores that cause infant botulism, a rare but serious illness. Never give honey to a baby under
    1 year old, in any form, including in syrups and teas.</p></div>
   <div class="parch"><h3 style="margin-top:0">Keep it safe</h3>
    <p style="margin:0">Store your remedy shelf out of reach of children and pets, apart from your cleaning supplies, and never in old
    food or drink containers that someone could mistake for something else.</p></div>
  </div>''')
toc_row('Tools, storage and labels', n)

# ================================================================ Part 3: remedies
GQ = {'Colds & throat': 'A cold runs its course. Our part is to make the road a little softer.', 'Tummy': 'Eat slowly, sip slowly, and let your stomach catch up with you.', 'Rest & calm': 'Rest is not something you earn. It is something you keep.', 'Skin & minor scrapes': 'Clean first, then comfort. My grandmother never once skipped the soap.', 'Aches & everyday comfort': 'Warmth for the tired, cool for the swollen, and a doctor for anything more.'}
GROUPS = [
 ('Colds & throat', 'Warm cups, salt and steam',
  '''When the weather turns, the first complaints in any household are a scratchy throat, a stuffy head and a cough that will not settle at
  night. These seven remedies are the gentle, old-fashioned ones: warm cups, salt and steam, and a few garden herbs.''',
  '''None of them shortens a cold or fights an infection. Their work is smaller and kinder: to soothe, to warm, and to keep you resting and
  drinking fluids while your body does its own work. If a cold turns into something more, such as a high fever, trouble breathing, chest
  pain or symptoms that keep getting worse, set the kettle aside and call your doctor.'''),
 ('Tummy', 'The after-supper cupboard',
  '''Every old kitchen had a corner for the stomach: a knob of ginger, a jar of dried mint, a tin of seeds. These five remedies are for small,
  everyday upsets: a queasy morning, a meal that sat heavy, a bout of gas or bloating.''',
  '''Sip slowly, eat lightly and give your stomach time, and keep up your fluids if you have been sick. Belly pain that is severe, sudden or
  keeps coming back needs a doctor, as do vomiting that will not stop, blood in vomit or stool, and any sign of dehydration.'''),
 ('Rest & calm', 'For the end of the day',
  '''In a cabin with no streetlights, night arrives on its own time. These three remedies belong to the evening: a cup, a second cup, and a
  scent on the pillow.''',
  '''None of them is a sleeping pill, and none should be combined with one without asking your doctor or pharmacist. Their gift is the
  routine: the same cup at the same hour, the lights low, the screens put away. Trouble sleeping that lasts for weeks, worry that will not
  lift, or low mood lasting more than two weeks deserves a real conversation with your doctor. If you ever have thoughts of harming
  yourself, call or text 988 at any hour.'''),
 ('Skin & minor scrapes', 'From the garden, for the outside only',
  '''Skin takes the brunt of an outdoor life: sun, scratches, bites and wind. These five remedies come from the garden and the pantry, and
  every one of them is for the outside of the body only.''',
  '''Clean any scrape with soap and water first, and test a new remedy on a small patch of skin before using more. Know the signs that a
  minor problem has become something more: spreading redness, warmth, pus, red streaks or fever. Swelling of the face or trouble breathing
  after a bite or sting calls for 911.'''),
 ('Aches & everyday comfort', 'Warmth, cool and good sense',
  '''Warm cloths, a long soak and a heat pack for the small aches of a working life, plus two remedies that are really about knowing your
  limits: clove for a sore tooth on the way to the dentist, and cranberry, a fine drink that is never a substitute for a doctor.''',
  '''These are comforts for ordinary tiredness and stiffness, not for injuries. If you have just hurt yourself, or pain is severe, follows a
  fall, or comes with numbness, weakness, swelling or fever, see a doctor. And chest pain is never an everyday ache: call 911.'''),
]

R = []  # remedies: (group_index, dict)
def rx(g, title, for_, tag, use, need, how, note, avoid, caution, doctor):
    R.append((g, dict(title=title, for_=for_, tag=tag, use=use, need=need, how=how, note=note, avoid=avoid, caution=caution, doctor=doctor)))

# ---- Colds & throat
rx(0, 'Honey & Lemon', 'For a scratchy throat', 'Warm drink',
   'One of the oldest kitchen comforts there is. A warm cup of honey and lemon has been sipped for generations when the throat feels raw and the voice wears thin. The honey coats, the warmth soothes, and the lemon adds brightness.',
   ['1 cup hot (not boiling) water', '1 to 2 teaspoons honey', 'Juice of ¼ to ½ lemon', 'A slice of fresh ginger, if you like'],
   ['Heat the water, then let it cool for a minute or two.', 'Stir in the lemon juice and honey until dissolved.', 'Sip slowly while warm. Up to 3 or 4 cups a day.'],
   'My grandmother called this "the first cup." Before anyone reached for anything else, they got honey and lemon and a quiet chair. Half the comfort, she said, was in being looked after.',
   'Babies under 1 year old: never give honey in any form. If you manage your blood sugar, count the honey as sugar.',
   'Lemon is acidic: rinse with plain water afterward to protect your teeth, and skip it if it stings mouth sores or worsens heartburn. Let the cup cool enough to sip comfortably.',
   'the sore throat is severe or lasts more than a week, or comes with a high fever, a rash, swollen glands, drooling, or trouble swallowing or breathing. Call 911 for trouble breathing.')

rx(0, 'Saltwater Gargle', 'For a sore, tender throat', 'Gargle',
   'A plain saltwater gargle is about as old and humble as remedies come, and it is still commonly suggested today. Gargling with warm salt water may help loosen mucus and bring brief relief to a sore throat.',
   ['1 cup (8 oz) warm water', '¼ to ½ teaspoon table salt', 'A clean glass'],
   ['Stir the salt into the warm water until it dissolves completely.', 'Take a mouthful, tip your head back and gargle for 15 to 30 seconds.', 'Spit it out; do not swallow. Repeat until the cup is used, up to several times a day.'],
   'Salt was one of the few things every household had, rich or poor. That is why so many of the old ways begin with it. A remedy does not have to cost much to be worth keeping.',
   'Young children who cannot yet gargle without swallowing. If you follow a low-salt diet, take extra care not to swallow the water.',
   'Use warm, not hot, water. More salt is not better: a stronger mix can sting and dry the throat. Make a fresh cup each time.',
   'throat pain is severe or on one side only, lasts more than a week, or comes with a high fever, white patches, swollen glands, a rash, or difficulty swallowing, breathing or opening your mouth.')

rx(0, 'Steam Inhalation', 'For a stuffy head and nose', 'Steam',
   'Breathing warm, moist air is a long-standing way to ease the closed-in feeling of a stuffy nose. The warmth and moisture may loosen thick mucus for a while. A hot shower offers much the same comfort with less risk.',
   ['A heat-safe bowl', 'Hot, steaming water (not boiling)', 'A large towel', 'A sturdy table and chair'],
   ['Pour the water into the bowl and set it on a stable table, away from the edge.', 'Sit down, close your eyes and lean over the bowl, about 12 inches away. Drape the towel over your head.', 'Breathe slowly through your nose for 5 to 10 minutes. Pull back if it feels too hot.'],
   'In winter the kettle is always on in the cabin. On a stuffy morning I simply sit near it with my coffee. Plain steam is enough; it does not need anything added to it.',
   'Children: bowls of hot water cause serious scald burns, so use a warm shower or a cool-mist humidifier instead. Anyone who could not move away quickly. Some people with asthma find steam tightens the chest.',
   'Never use boiling water and never hold the bowl on your lap. Keep pets and little ones away. Plain water is best: essential oils can irritate the eyes and airways.',
   'symptoms last more than 10 days or get worse after starting to improve, or you have a high fever, facial pain or swelling, a severe headache, wheezing or shortness of breath.')

rx(0, 'Thyme & Honey Tea', 'For a tickly, nagging cough', 'Infusion',
   'Garden thyme has a long history in European folk tradition as a warming tea for a tickly chest, usually sweetened with honey. It is still found in traditional herbal cough preparations sold in parts of Europe.',
   ['1 to 2 teaspoons dried thyme, or 3 to 4 fresh sprigs', '1 cup boiling water', '1 teaspoon honey', 'A saucer to cover the cup'],
   ['Put the thyme in a cup and pour the boiling water over it.', 'Cover with the saucer and steep for 10 minutes. Strain.', 'Let it cool to sipping warmth, then stir in the honey. Up to 3 cups a day.'],
   'Covering the cup is the old trick most people skip. The fragrant part of an herb rises with the steam, and a saucer keeps it in your cup instead of in the air of your kitchen.',
   'Babies under 1 (honey). Anyone allergic to thyme, oregano or other mint-family herbs. If pregnant or breastfeeding, ask your doctor before using more than cooking amounts.',
   'In larger amounts thyme may slow blood clotting and act a little like estrogen. Ask your pharmacist first if you take blood thinners or have a hormone-sensitive condition.',
   'a cough lasts more than three weeks, brings up blood, or comes with a high fever, chest pain, wheezing or shortness of breath. Call 911 for severe trouble breathing.')

rx(0, 'Sage Gargle', 'For a raw, rough throat', 'Gargle',
   'Garden sage has grown in kitchen gardens for centuries. A cooled sage tea, used as a gargle rather than a drink, is a long-standing European tradition for a raw throat and a tired mouth.',
   ['1 to 2 teaspoons dried sage, or 4 to 5 fresh leaves', '1 cup boiling water', 'A pinch of salt (optional)'],
   ['Pour the boiling water over the sage, cover and steep for 10 minutes.', 'Strain and let it cool until lukewarm.', 'Gargle a mouthful for 15 to 30 seconds, then spit it out. Up to 3 times a day; make it fresh daily.'],
   'This one is for gargling, not for drinking down. Sage is a strong plant. The old herbals respected it, and so do I: a little goes a long way.',
   'Anyone pregnant or breastfeeding (sage is traditionally said to reduce milk supply). People with a seizure disorder. Children who cannot gargle without swallowing.',
   'Sage contains thujone, which can be harmful in large amounts, so spit it out and do not use it for weeks on end. Ask your pharmacist if you take diabetes, seizure or sedative medicines.',
   'throat pain is severe or one-sided, lasts more than a week, or comes with a high fever, white patches, or difficulty swallowing or breathing.')

rx(0, 'Marshmallow Root Tea', 'For a dry, tickly throat', 'Cold infusion',
   'Long before it was a campfire sweet, marshmallow was a plant: <i>Althaea officinalis</i>, a tall marsh herb with a thick root. Soaked in cool water, the root releases a soft, slippery gel that has traditionally been sipped to coat a dry throat.',
   ['1 to 2 teaspoons dried, cut marshmallow root (<i>Althaea officinalis</i>)', '1 cup cool water', 'A jar with a lid, and a fine strainer'],
   ['Put the root in the jar and pour in the water. Cover.', 'Refrigerate for at least 4 hours, or overnight.', 'Strain; it will be slightly thick. Warm it gently if you like, without boiling. Up to 3 cups a day.'],
   'Cool water is the secret: hot water pulls out more starch and less of the slippery part. My grandmother set a jar in the springhouse at night and strained it in the morning.',
   'Anyone pregnant or breastfeeding: not enough is known. People with diabetes, as it may lower blood sugar. Stop at least 2 weeks before planned surgery.',
   'The gel can slow how your body absorbs medicines: take it at least 1 hour apart from any medicine. Buy dried root from a reputable herb supplier, labeled with its Latin name.',
   'a dry cough lasts more than three weeks, or comes with fever, chest pain, wheezing, shortness of breath or coughing up blood.')

rx(0, 'Elderberry Syrup', 'For a run-down, sniffly season', 'Syrup · cooked',
   'Black elder (<i>Sambucus nigra</i>) has grown at the edges of farms for centuries. Its dark berries, always cooked, were simmered into syrups and jellies and taken by the spoonful in the cold months, when everyone felt a little run-down.',
   ['½ cup dried black elderberries from a reputable supplier', '2 cups water', '½ cup honey', 'A saucepan, a strainer and a clean glass jar'],
   ['Simmer the berries in the water, uncovered, for 30 to 45 minutes, until reduced by about half.', 'Mash gently, strain, and cool to lukewarm. Stir in the honey.', 'Bottle, label and refrigerate; use within 2 weeks. Adults: 1 tablespoon once or twice a day, for a few days.'],
   'Never eat elderberries raw. Raw or unripe berries, and the stems, leaves and seeds, can make you quite sick, so cooking is not a step you skip. That is why I buy dried berries instead of picking from a bush I am not sure of.',
   'Babies under 1 (honey); children only with a pediatrician\'s approval. Anyone pregnant or breastfeeding. People with an autoimmune condition or who take immune-suppressing medicines, such as after a transplant.',
   'Elderberry may interact with immune-suppressing and diabetes medicines; ask your pharmacist. Count the honey as sugar. Discard the syrup if it smells off or shows any mold.',
   'you have a high fever, trouble breathing or chest pain, symptoms last more than 10 days or worsen, or you are older, pregnant or living with a chronic condition and feel flu-like.')

# ---- Tummy
rx(1, 'Ginger Tea', 'For a queasy stomach', 'Decoction',
   'Ginger root has been a kitchen comfort for an unsettled stomach in many traditions, from Asia to the Caribbean to the American South. A cup of fresh ginger tea is the old answer to a queasy morning or a rough car ride.',
   ['A 1-inch piece of fresh ginger, thinly sliced (no need to peel)', '2 cups water', 'Honey or a squeeze of lemon (optional)'],
   ['Simmer the ginger in the water, covered, for 10 to 15 minutes.', 'Strain, and let it cool to a comfortable warmth.', 'Take small, slow sips; they sit better than big gulps. Up to 3 cups a day.'],
   'Ginger is a root, and roots are stubborn. That is why we simmer them instead of steeping them. Ten minutes on the stove does what an hour in a teacup cannot.',
   'People with gallstones, unless their doctor agrees. If pregnant, ask your doctor or midwife before using it regularly, even though it is a common kitchen remedy for morning queasiness. Anyone it gives heartburn.',
   'In larger amounts ginger may slow blood clotting and add to the effects of diabetes and blood-pressure medicines. Ask your pharmacist if you take blood thinners such as warfarin, or those medicines.',
   'vomiting lasts more than a day or two, you cannot keep fluids down, or you notice dehydration (little urine, dizziness, great thirst); or there is blood in vomit, severe belly pain, or vomiting after a head injury.')

rx(1, 'Peppermint Tea', 'For an over-full, gassy feeling', 'Infusion',
   'A cup of peppermint after a big meal is a habit that crosses many kitchens and centuries. Its cool, fresh taste has traditionally been used to settle the over-full, gassy feeling that follows a heavy supper.',
   ['1 teaspoon dried peppermint, a small handful of fresh leaves, or 1 tea bag', '1 cup boiling water', 'A saucer to cover the cup'],
   ['Pour the boiling water over the leaves.', 'Cover and steep for 5 to 10 minutes, then strain.', 'Sip warm after a meal. Up to 3 cups a day.'],
   'Peppermint grows as if it has somewhere to be. Give it a pot or a corner of the garden to itself, or it will take the whole bed. A plant that generous was meant to be shared.',
   'People with heartburn, acid reflux (GERD) or a hiatal hernia: peppermint can relax the valve at the top of the stomach and make reflux worse. Ask a pediatrician before giving it to children.',
   'Never take peppermint essential oil by mouth, and never put it on or near a baby\'s or young child\'s face. Peppermint can interact with some medicines, including cyclosporine; ask your pharmacist.',
   'bloating or belly pain is severe, keeps returning, or comes with fever, vomiting or blood in the stool; or you notice unexplained weight loss or a lasting change in bowel habits.')

rx(1, 'Fennel Seed Tea', 'For bloating after a meal', 'Infusion',
   'Fennel seeds have been chewed after meals across India, the Middle East and the Mediterranean for generations; you may still find a small dish of them by the door of an Indian restaurant. Steeped as a tea, they are a traditional comfort for bloating and gas.',
   ['1 teaspoon whole fennel seeds', '1 cup boiling water', 'A mortar and pestle, or the back of a spoon', 'A saucer to cover the cup'],
   ['Lightly crush the seeds to open them.', 'Pour the boiling water over them, cover and steep for 10 minutes.', 'Strain and sip warm after a meal. Up to 3 cups a day.'],
   'Crush the seeds just before you use them. Whole seeds keep their flavor for a long time; ground ones lose it within weeks. Buy them whole and crush as you go.',
   'Babies and young children, unless a pediatrician advises it. Anyone pregnant or breastfeeding. People allergic to celery, carrot or mugwort. People with hormone-sensitive conditions: fennel has mild estrogen-like compounds.',
   'Fennel may interact with birth control and other hormone medicines, tamoxifen, and some prescription medicines such as ciprofloxacin. Ask your pharmacist.',
   'bloating is constant or worsening, lasts for weeks, or comes with pain, fever, vomiting, or a swollen, hard belly.')

rx(1, 'Apple Cider Vinegar, Diluted', 'For a heavy feeling after a rich meal', 'Diluted drink',
   'Country households kept a jug of apple cider vinegar for everything from pickling to cleaning windows. A spoonful stirred into a full glass of water was a traditional sip with, or just before, a heavy meal.',
   ['1 to 2 teaspoons apple cider vinegar', '1 full glass (8 oz) of water', 'A drinking straw'],
   ['Stir the vinegar into the full glass of water.', 'Drink it through a straw, with or just before a meal.', 'Rinse your mouth with plain water afterward. No more than once or twice a day.'],
   'Never undiluted. Not a shot, not a spoonful from the bottle. Vinegar is an acid; our grandmothers cleaned windows with it. Give it the same respect when it goes inside you.',
   'People with acid reflux, stomach ulcers or slow stomach emptying (gastroparesis). People with low potassium or kidney disease. Children.',
   'Undiluted vinegar can burn the throat and wear away tooth enamel; never put it on skin undiluted either. It may interact with insulin and other diabetes medicines, diuretics and digoxin. Ask your pharmacist.',
   'indigestion is frequent or severe, or comes with trouble swallowing, vomiting, black stools or weight loss. Call 911 for chest pain or pressure, which can feel like indigestion.')

rx(1, 'Cinnamon-Ginger Tea', 'For a chilly evening and an unsettled tummy', 'Decoction',
   'Cinnamon and ginger simmered together is a warming drink found in many traditions. It was a common cup on cold nights, after a long day outdoors, or when the stomach felt unsettled and a little chilled.',
   ['1 cinnamon stick (Ceylon, if you can find it)', '4 or 5 thin slices of fresh ginger', '2 cups water', 'Honey (optional)'],
   ['Put the cinnamon and ginger in a small pot with the water.', 'Cover and simmer gently for 10 to 15 minutes.', 'Strain, sweeten lightly if you like, and sip warm. 1 or 2 cups a day.'],
   'When the snow comes early and the woodstove is still catching up, this is what simmers on top of it. Not every comfort needs a reason beyond warmth. Some cups are simply for sitting with.',
   'People with liver disease: common (cassia) cinnamon contains coumarin, which can be hard on the liver in large, regular amounts. Anyone allergic to cinnamon. If pregnant, ask first.',
   'Cinnamon and ginger may add to the effects of diabetes medicines, and ginger may slow blood clotting; ask your pharmacist if you take either kind of medicine. A stick in a pot of tea is very different from spoonfuls of cinnamon or supplements.',
   'stomach upset lasts more than a couple of days, or comes with fever, vomiting or severe pain.')

# ---- Rest & calm
rx(2, 'Chamomile Tea', 'For winding down at the end of the day', 'Infusion',
   'Chamomile is one of the most widely enjoyed herbal teas in the world. Its small, apple-scented flowers have long been steeped as an evening cup before bed, and as a gentle drink for a mildly unsettled stomach.',
   ['1 tablespoon dried chamomile flowers, or 1 tea bag', '1 cup boiling water', 'A saucer to cover the cup'],
   ['Pour the boiling water over the flowers, cover and steep for 5 to 10 minutes.', 'Strain and sip slowly, ideally 30 to 60 minutes before bed.', 'Dim the lights and set the phone aside while you drink it.'],
   'The tea is only part of it. Sitting down, holding something warm, letting the day end: that ritual is as old as the remedy. I drink mine on the porch, listening to the creek.',
   'People allergic to ragweed, daisies, marigolds or chrysanthemums, which belong to the same plant family. If pregnant or breastfeeding, ask your doctor first.',
   'Chamomile may add to the drowsiness of sedatives, sleep medicines and alcohol, and may interact with blood thinners such as warfarin, and with cyclosporine. Ask your pharmacist. Stop 2 weeks before planned surgery.',
   'trouble sleeping lasts more than a few weeks or affects your days, or comes with low mood, worry you cannot set down, loud snoring, or pauses in breathing at night.')

rx(2, 'Lemon Balm Tea', 'For a restless, unsettled mind', 'Infusion',
   'Lemon balm is a gentle, lemon-scented member of the mint family that has grown in monastery and cottage gardens since the Middle Ages. A cup of its tea has traditionally been taken to ease restlessness and help a busy mind settle.',
   ['1 to 2 teaspoons dried lemon balm, or a small handful of fresh leaves', '1 cup boiling water', 'A saucer to cover the cup', 'Honey (optional)'],
   ['Bruise fresh leaves lightly between your fingers.', 'Pour the boiling water over the leaves, cover and steep for 10 minutes.', 'Strain and sip warm. Up to 3 cups a day.'],
   'Lemon balm is the friendliest plant in my garden. Brush past it and the whole path smells of lemons. I keep a patch by the door so the scent greets me coming home.',
   'People with a thyroid condition, or who take thyroid medicine: lemon balm may affect thyroid hormone. Anyone pregnant or breastfeeding. Stop 2 weeks before planned surgery.',
   'It can make you drowsy. Do not combine it with sedatives, sleep medicines or alcohol, and do not drive if you feel sleepy. Ask your pharmacist if you take any medicine that acts on the nervous system.',
   'restlessness, worry or low mood lasts more than two weeks or gets in the way of daily life. If you have thoughts of harming yourself, call or text 988 right away.')

rx(2, 'Lavender Pillow Sachet', 'For a calm, quiet bedtime', 'Scent only',
   'Lavender has been tucked into linen chests and pillowcases for centuries, for its clean, sweet scent. Many people find the fragrance relaxing at the end of the day.',
   ['2 to 3 tablespoons dried lavender buds', 'A small cotton or muslin drawstring bag (or a clean sock, tied off)', 'Ribbon or string'],
   ['Fill the bag with lavender buds and tie it closed.', 'Tuck it inside your pillowcase or beside your pillow. Squeeze it gently to release the scent.', 'Refresh the buds every month or two, when the scent fades.'],
   'I hang bundles of lavender from the cabin rafters to dry each July, and the whole room smells of summer for weeks. Not every comfort has to be swallowed. Some are simply breathed in.',
   'Anyone whose asthma or allergies are set off by strong scents. Keep sachets away from babies, young children and pets.',
   'Use the dried flowers, not essential oil. Lavender oil should never be swallowed or put on skin undiluted, and repeated use of lavender oil products on young boys has been linked to hormone-like effects. Essential oils can also harm cats and dogs.',
   'sleep problems last more than a few weeks or affect your days, or you notice loud snoring, gasping or pauses in breathing at night.')

# ---- Skin
rx(3, 'Oatmeal Bath', 'For dry, itchy skin', 'Bath',
   'Oats have been added to bathwater to soothe dry, itchy skin since ancient times. Finely ground, or "colloidal," oatmeal is still a familiar ingredient in skin-protectant products sold in pharmacies today.',
   ['1 cup plain, uncooked rolled oats', 'A blender or food processor', 'A lukewarm bath', 'A soft towel and a fragrance-free moisturizer'],
   ['Blend the oats into a very fine powder. A spoonful stirred into warm water should turn it milky.', 'Sprinkle the powder into the running bath and stir. Soak for 15 to 20 minutes.', 'Pat (do not rub) dry and moisturize within a few minutes.'],
   'My grandmother tied her oats into an old stocking and floated it in the tub. Less mess, same comfort. Squeeze it out and you have a milky rinse for elbows and knees.',
   'Anyone allergic to oats. For babies and young children, ask your pediatrician first.',
   'Oats make the tub very slippery: use a bath mat and take care getting in and out. Keep the water lukewarm; hot water dries the skin even more.',
   'the itch lasts more than two weeks, keeps you awake, covers much of your body, or comes with fever, blisters, oozing or signs of infection. Call 911 for hives with swelling of the face, lips or tongue, or trouble breathing.')

rx(3, 'Aloe Gel', 'For minor sunburn', 'Fresh gel',
   'Aloe vera has been kept on sunny windowsills for generations as a living first-aid kit. The clear, cool gel inside its leaves has long been spread on skin that has had a little too much sun.',
   ['A fresh lower leaf from an <i>Aloe vera</i> plant, or pure aloe gel without alcohol or fragrance', 'A clean knife', 'Cool water'],
   ['First cool the skin with cool (not icy) water or a damp cloth.', 'Stand the cut leaf upright for 10 minutes to drain the yellow sap. Rinse, slice open and scoop out the clear gel.', 'Test a little on a small patch of skin. If all is well, spread a thin layer 2 or 3 times a day.'],
   'An aloe plant asks very little: sun, a little water, and to be left alone. The yellow sap just under the skin is bitter and irritating, which is why we let it drain away. Use only the clear gel.',
   'People allergic to aloe, or to garlic, onions or tulips (related plants). Do not use on deep or open wounds, or on severe or widely blistered burns.',
   'Never take aloe latex or whole-leaf aloe by mouth; it is a harsh laxative and can be harmful. Drink plenty of water after a sunburn and keep out of the sun while the skin recovers.',
   'a sunburn blisters over a large area, or comes with fever, chills, headache, confusion, nausea or dizziness; the person burned is a baby or young child; or there are signs of infection.')

rx(3, 'Cool Compress', 'For a minor bump, a bite, or a hot, tired face', 'Compress',
   'A cloth wrung out in cool water is the simplest comfort in this book, and one of the oldest. Cold has long been used to calm the swelling of a minor bump, the itch of a bite or the flush of a hot day.',
   ['A clean washcloth or small cotton towel', 'A bowl of cool water (a few ice cubes, if you like)', 'Or a bag of frozen peas wrapped in a thin towel'],
   ['Soak the cloth in the water and wring it out.', 'Hold it on the area for 10 to 15 minutes, refreshing it as it warms.', 'Rest at least 20 minutes between sessions. Never put ice directly on bare skin.'],
   'Up here the creek runs cold even in August. After a long day splitting wood, a cloth wrung out in creek water and laid on the back of my neck is as good a comfort as anything I know.',
   'People with poor circulation, Raynaud\'s phenomenon, or reduced feeling in the skin (for example from diabetes), unless their doctor agrees.',
   'Check the skin every few minutes; stop if it turns white, waxy or numb. Do not use cold on open wounds.',
   'a blow to the head is followed by confusion, vomiting, drowsiness, a worsening headache or passing out (call 911); you cannot bear weight or move a limb; or swelling and pain grow worse over a day or two.')

rx(3, 'Calendula Salve', 'For minor scrapes and dry, chapped skin', 'Salve',
   'Calendula, or pot marigold (<i>Calendula officinalis</i>), was a staple of cottage gardens. Its orange petals, infused into oil and thickened with beeswax, make a soft salve traditionally used on minor scrapes and chapped skin.',
   ['½ cup dried calendula flowers (not ornamental <i>Tagetes</i> marigolds)', 'About 1 cup olive oil', '1 oz (28 g) beeswax', 'A double boiler, cheesecloth, and small clean tins'],
   ['Cover the flowers with oil in a double boiler. Warm on the lowest heat for 2 to 3 hours; never let it simmer or smoke.', 'Strain through cheesecloth, squeezing well. Return the oil to the pot and stir in the beeswax until melted.', 'Pour into dry tins, cool, then label and date.'],
   'A salve is only oil the herb has rested in, thickened enough to stay put. Keep water out of it: a dry jar, a dry spoon and clean fingers will keep it good for about a year.',
   'People allergic to ragweed, daisies, chamomile or other daisy-family plants. Not for deep cuts, puncture wounds, bites from animals or people, burns, or any wound that looks infected.',
   'For the outside of the body only. Always wash a scrape with soap and water first. Patch-test on a small area and stop if it turns red or itchy.',
   'a wound is deep or gaping, still bleeds after 10 minutes of firm pressure, came from a dirty or rusty object, or shows spreading redness, warmth, pus, red streaks or fever. Ask whether your tetanus shot is up to date.')

rx(3, 'Plantain Leaf Poultice', 'For a minor bug bite or sting', 'Poultice',
   'Broadleaf plantain (<i>Plantago major</i>) is not the banana-like fruit but a low, common weed of lawns and paths. Country children were taught to crush a clean leaf and press it onto a bite or sting for some cool relief.',
   ['2 or 3 fresh plantain leaves, identified with certainty and picked from a clean place', 'Clean water', 'A clean bowl and spoon, or a mortar', 'A bandage or clean cloth'],
   ['For a bee sting, first scrape out the stinger with a fingernail or card.', 'Rinse the leaves well, then crush them with a few drops of water until juicy.', 'Press the mash onto the bite, cover, and leave for 15 to 30 minutes.'],
   'Plantain leaves have strong ribs that run side by side from base to tip, and stringy threads show when you tear one. Even so, if you are not certain, leave it be. Pick away from roadsides, sprayed lawns and dog paths.',
   'Anyone not completely sure of the plant. People allergic to plantain. Anyone with a known severe sting allergy should follow their doctor\'s emergency plan instead.',
   'For the outside of the body only, and not on deep wounds. Stop if the skin becomes red or itchy.',
   'there is swelling of the face, lips or throat, hives all over, dizziness or trouble breathing (call 911); a bite grows red, hot or painful over a day or two; or a rash or fever follows a tick bite.')

# ---- Aches & everyday comfort
rx(4, 'Warm Compress', 'For tired, achy muscles', 'Compress',
   'Warmth is one of the oldest comforts for stiff and tired muscles. A towel wrung out in warm water and laid across the shoulders or lower back after a long day of work was something nearly every grandmother knew.',
   ['A small towel', 'A bowl of comfortably warm water', 'A dry towel to lay on top and hold in the warmth'],
   ['Soak the towel and wring it out well.', 'Test it on your inner wrist: warm, never hot. Lay it on the sore area and cover it with the dry towel.', 'Leave it for 15 to 20 minutes, rewarming as it cools.'],
   'When I was young I thought the warmth was the remedy. Now I think it is also the stillness that comes with it. You cannot hurry while you lie under a warm towel.',
   'Fresh injuries, sprains and strains in the first 48 hours (use a cool compress instead). Joints that are swollen, hot or red. People with reduced feeling in the skin, unless their doctor agrees.',
   'Never use on broken skin, never fall asleep with heat on your body, and check your skin regularly for redness.',
   'pain follows an injury or fall, comes with numbness, tingling or weakness, wakes you at night, or lasts more than a week or two. Call 911 for chest pain or pressure, or pain spreading to the arm, jaw or back.')

rx(4, 'Epsom Salt Soak', 'For tired feet and a worn-out body', 'Soak',
   'Epsom salt (magnesium sulfate) takes its name from Epsom, England, where a bitter mineral spring became famous in the 1600s. A warm soak with a cup or two of it is a long-standing way to unwind tired feet and a weary body.',
   ['Epsom salt (USP grade, from a pharmacy or grocery store)', 'A warm bath, or a basin for your feet', 'A towel and a non-slip mat'],
   ['For a bath, dissolve 2 cups of Epsom salt in a tub of warm water. For a foot soak, use about ½ cup in a basin.', 'Soak for 15 to 20 minutes.', 'Rinse, pat dry and moisturize.'],
   'After a day of hauling water and stacking wood, my feet have earned a soak. Whether it is the salt, the warmth or simply sitting still for twenty minutes, I have never regretted one.',
   'People with diabetes or poor circulation: ask your doctor before soaking your feet. Anyone with open cuts, sores or burns. If pregnant or living with a heart condition, keep the water warm, never hot.',
   'For soaking only: never drink Epsom salt unless a doctor tells you to. Test the water with your wrist or elbow, and stand up slowly in case you feel light-headed.',
   'foot pain lasts more than a couple of weeks, or you notice swelling, numbness, color changes or a sore on your foot, especially if you have diabetes.')

rx(4, 'Rice Sock Heat Pack', 'For a stiff neck or a chill you cannot shake', 'Dry heat',
   'Before electric heating pads, households warmed bags of dried corn, grain or salt by the stove and wrapped them in cloth. A rice sock is the modern kitchen version: a soft, moldable pack of dry warmth.',
   ['A clean, 100% cotton sock with no holes', '2 to 3 cups uncooked white rice', 'A microwave and a cup of water'],
   ['Fill the sock about two-thirds with rice and tie a tight knot.', 'Heat it beside a cup of water for 1 minute, then in 15-second steps. Shake to spread the heat.', 'Test on your inner wrist, then lay it across your neck or shoulders for up to 20 minutes.'],
   'My grandmother filled flour sacks with dried corn and warmed them by the stove. Same idea, same comfort. Whatever you use, test it on your wrist before it touches your neck.',
   'Babies and young children. Anyone who cannot easily feel heat or move the pack away, including people with diabetic nerve damage. New injuries in their first 48 hours.',
   'Overheated rice can scorch, burn skin, or even catch fire: heat in short bursts and never leave the microwave. Never sleep with it. Replace the rice if it smells burnt or the sock wears thin.',
   'neck pain follows an injury or fall, comes with numbness or weakness in an arm, or lasts more than a week or two. Seek care right away for a fever with a stiff neck and headache.')

rx(4, 'Clove for a Sore Tooth', 'For a sore tooth on the way to the dentist', 'Short-term only',
   'Cloves are the dried flower buds of a tropical tree and have been kept in kitchens for centuries. Resting a whole clove against a sore gum is an old way to take the edge off a toothache until you can reach a dentist.',
   ['1 or 2 whole dried cloves', '½ teaspoon salt in 1 cup warm water, for rinsing'],
   ['Rinse your mouth gently with the warm salt water and spit it out.', 'Rest a whole clove between your cheek and the sore gum, near the tooth, for 10 to 15 minutes. Then remove it.', 'Use only until you can see a dentist, ideally within a day or two.'],
   'A clove can buy you a quieter evening. It cannot fix what is wrong with the tooth. Pain in a tooth is a message, and the only person who can answer it properly is a dentist.',
   'Children: never give cloves or clove oil to a child; clove oil can be dangerous if swallowed. Anyone pregnant or breastfeeding. People with bleeding disorders or upcoming dental work or surgery.',
   'Do not chew or swallow the clove. Never pour clove oil on the gums or swallow it; it can burn the mouth. Clove may slow blood clotting; ask your pharmacist if you take blood thinners.',
   'a toothache lasts more than a day or two: see a dentist, and go the same day for facial swelling, fever, a bad taste or pus. Go to the ER or call 911 if swelling reaches the eye or neck or makes it hard to swallow or breathe.')

rx(4, 'Cranberry Spritzer', 'A tart old habit for staying well watered', 'Drink',
   'Cranberries grow wild in North American bogs, and a glass of cranberry juice has long been a household habit, especially among women. Much of the old wisdom here is simply to drink plenty of fluids. Research on cranberry and urinary health is mixed.',
   ['¼ cup unsweetened, 100% cranberry juice (not "cocktail")', '¾ cup water or sparkling water', 'A little honey or a slice of orange (optional)'],
   ['Stir the cranberry juice into the water.', 'Taste, and sweeten lightly if you need to.', 'Sip with a meal. One glass a day is plenty, alongside plenty of plain water.'],
   'Cranberry is a kind fruit but a poor substitute for a doctor. If it burns when you pass water, that is not a job for the kitchen. Make the call, and make it soon.',
   'People taking warfarin or other blood thinners, as cranberry may increase their effect. People with a history of kidney stones. People allergic to aspirin, as cranberry contains salicylic acid.',
   'Cranberry is not a treatment for a urinary infection. Sweetened juice cocktails are high in sugar; count them if you manage your blood sugar.',
   'urinating burns or hurts, you need to go often or urgently, or urine looks cloudy or bloody. Go promptly for fever, chills, back or side pain, or new confusion in an older adult. Pregnant women, men and children with urinary symptoms should always see a doctor.')

def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def ol(items): return '<ol>' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'
def card(num, r):
    return f'''<div class="rx"><div class="in">
  <div class="rxt"><div class="badge"><small>NO.</small>{num}</div><div><h4>{r["title"]}</h4><div class="for">{r["for_"]}</div></div><span class="tag">{r["tag"]}</span></div>
  <div class="rxb"><div>
    <h5>Traditional use</h5><p>{r["use"]}</p>
    <h5>What you need</h5>{ul(r["need"])}
    <h5>How to make it</h5>{ol(r["how"])}
    <h5>Cautions &amp; interactions</h5><p>{r["caution"]}</p>
  </div><div>
    <div class="sn"><h5>Solomon's note</h5><p>{r["note"]}</p></div>
    <div class="av"><h5>Who should avoid it</h5><p>{r["avoid"]}</p></div>
    <div class="dr"><h5>See a doctor if…</h5><p>{r["doctor"]}</p></div>
  </div></div></div></div>'''

toc_part('Part 3 · The 25 remedies')
num = 0
for gi, (gname, gsub, glead, gbody) in enumerate(GROUPS):
    items = [r for g, r in R if g == gi]
    first = num + 1
    nums = list(range(first, first + len(items)))
    chips = ''.join(f'<span><b>{k}</b>{r["title"]}</span>' for k, r in zip(nums, items))
    rng = f'Remedies {nums[0]}–{nums[-1]}'
    head = f'<div class="rxhead"><span>Part 3 · The 25 remedies</span><span>{gname}</span></div>'
    intro = f'''<div class="gi"><div class="kick">{rng}</div><h2>{gname}</h2>
      <p class="pull" style="margin:0 0 10px">{gsub}</p><p class="lead">{glead}</p><p>{gbody}</p><div class="glist">{chips}</div>
      <div class="gq"><div class="rule"></div><p>"{GQ[gname]}"</p><span>Solomon</span></div></div>'''
    # first page: intro + one card, then two cards per page
    queue = list(zip(nums, items))
    k, r = queue.pop(0)
    pg = page(f'{head}<div class="cards">{intro}{card(k, r)}</div>', cls='rxpage')
    toc_row(gname, pg, rng.replace('Remedies ', ''))
    while queue:
        pair, queue = queue[:2], queue[2:]
        page(f'{head}<div class="cards">' + ''.join(card(k, r) for k, r in pair) + '</div>', cls='rxpage')
    num += len(items)

# ================================================================ Part 4: research
n = page('''<div class="kick">Part 4 · An honest word</div><h2>What the research says, in general</h2>
  <p class="lead">People often ask me, "Does it work?" The honest answer is that it depends on the remedy, and on what you mean by "work."
  Here is the general picture, as plainly as I can give it.</p>
  <div class="rs">
   <div><h3>Some supporting research</h3><p>Studied in people, with some encouraging results for easing symptoms, though studies are often small and results vary.</p>
    <ul><li>Honey for cough, in adults and children over 1</li><li>Ginger for queasiness</li><li>Saltwater gargles, commonly suggested for sore-throat comfort</li>
    <li>Colloidal oatmeal, an accepted ingredient in over-the-counter skin-protectant products</li><li>Warmth and cold for everyday aches and minor bumps</li></ul></div>
   <div><h3>Mixed or limited</h3><p>Studied, but the results disagree, or there are too few good studies to say much.</p>
    <ul><li>Elderberry</li><li>Cranberry and urinary health</li><li>Chamomile and lemon balm for relaxation and sleep</li><li>Lavender scent</li>
    <li>Peppermint (most studies use peppermint oil capsules, which are not the same as tea)</li><li>Aloe for sunburn</li><li>Thyme</li>
    <li>Clove (its oil is used in some dental products; home use is not well studied)</li></ul></div>
   <div><h3>Mainly tradition</h3><p>Used for generations, but with little or no good research in people.</p>
    <ul><li>Sage gargle</li><li>Marshmallow root</li><li>Fennel seed tea</li><li>Calendula salve</li><li>Plantain leaf</li>
    <li>Epsom salt soaks (whether magnesium passes through the skin is unproven)</li><li>Apple cider vinegar with meals</li><li>Cinnamon-ginger tea</li></ul></div>
  </div>
  <h3>How I think about it</h3>
  <ul class="ticks">
   <li><b>Tradition is not proof.</b> A remedy used for a thousand years may simply be pleasant and harmless, or it may carry a risk nobody
   ever connected to it.</li>
   <li><b>"Natural" does not mean safe.</b> Some of the strongest poisons on earth are plants. The amount, the preparation and the person
   all matter.</li>
   <li><b>Research keeps moving.</b> New studies appear every year, and what we know today may change. Ask your doctor or pharmacist what is
   current.</li>
   <li><b>Herbs and supplements are not FDA-approved to treat any disease</b>, and store-bought products can vary in strength and purity.</li>
   <li><b>Comfort is still worth something.</b> A warm cup, a cool cloth and a rested body make an ordinary bad day easier, even when they
   do not change the course of an illness.</li>
  </ul>
  <div class="note"><p><b>To read more from trustworthy sources:</b> the National Center for Complementary and Integrative Health
  (nccih.nih.gov) and MedlinePlus (medlineplus.gov), both part of the U.S. National Institutes of Health, publish plain-language
  pages on many of the plants in this book.</p></div>''')
toc_part('Part 4 · An honest word'); toc_row('What the research says, in general', n)

# ================================================================ Part 5: worksheets
inv = ''.join('<tr>' + '<td></td>' * 6 + '</tr>' for _ in range(19))
n = page(f'''<div class="kick">Part 5 · Worksheets</div><h2>My home apothecary inventory</h2>
  <p style="font-size:12px">List every herb, tea, syrup and salve on your shelf. Check the use-by dates each season, and clear out anything old.</p>
  <table class="log"><tr><th style="width:24%">Item (and Latin name)</th><th style="width:12%">Form</th><th style="width:18%">Where I got it</th>
   <th style="width:12%">Date bought / made</th><th style="width:11%">Use by</th><th>Notes (who should not use it)</th></tr>{inv}</table>
  <p class="small" style="margin-top:8px">Form: dried, fresh, tea bag, syrup, salve, oil. Copy this page when it fills up.</p>''')
toc_part('Part 5 · Worksheets'); toc_row('My home apothecary inventory', n)

lg = ''.join('<tr>' + '<td></td>' * 6 + '</tr>' for _ in range(19))
n = page(f'''<div class="kick">Part 5 · Worksheets</div><h2>Remedy log</h2>
  <p style="font-size:12px">Write down what you tried, when, and how it felt. Over time, this page will tell you more than any book can. Rate comfort
  from 1 (no difference) to 5 (much more comfortable).</p>
  <table class="log"><tr><th style="width:11%">Date &amp; time</th><th style="width:19%">How I felt</th><th style="width:21%">Remedy and amount</th>
   <th style="width:9%">Comfort 1–5</th><th style="width:20%">Anything unusual?</th><th>Notes</th></tr>{lg}</table>
  <p class="small" style="margin-top:8px"><b>Stop the remedy and call your doctor</b> if you notice a rash, itching, swelling, stomach upset, unusual drowsiness or any other new symptom.</p>''')
toc_row('Remedy log', n)

med = ''.join('<tr>' + '<td></td>' * 4 + '</tr>' for _ in range(5))
herb = ''.join('<tr>' + '<td></td>' * 4 + '</tr>' for _ in range(4))
n = page(f'''<div class="kick">Part 5 · Worksheets</div><h2 style="margin-bottom:8px">Herb-and-medicine check</h2>
  <p style="font-size:12px;margin-bottom:8px">Fill this in and take it, with this book, to your doctor or pharmacist before you start using any remedy.
  Include over-the-counter medicines, vitamins and supplements.</p>
  <table class="log"><tr><th style="width:30%">My medicines</th><th style="width:16%">Dose</th><th style="width:18%">How often</th><th>What it is for</th></tr>{med}</table>
  <table class="log" style="margin-top:10px"><tr><th style="width:30%">Herbs, teas &amp; supplements I use or want to try</th><th style="width:16%">How much</th><th style="width:18%">How often</th><th>Why</th></tr>{herb}</table>
  <h3 style="margin-top:12px">Please check any that apply to me</h3>
  <ul class="chk"><li>Pregnant, trying to conceive, or breastfeeding</li><li>Diabetes or blood-sugar medicines</li><li>High blood pressure or a heart condition</li>
   <li>Blood thinner, daily aspirin, or a bleeding disorder</li><li>Kidney or liver condition</li><li>Thyroid condition</li>
   <li>Autoimmune condition or immune-suppressing medicine</li><li>Seizure disorder</li><li>Asthma</li><li>Surgery or dental work coming up</li>
   <li>Allergies (ragweed, daisies, pollen, foods): ____________</li><li>Hormone-sensitive condition</li></ul>
  <h3 style="margin-top:10px">Questions to ask</h3>
  <ol class="dots" style="margin-bottom:4px"><li>Is it safe for me to use these herbs with my medicines and health conditions?</li><li>Should I take any of them at a different time from my medicines?</li>
   <li>Which should I avoid completely?</li><li>What side effects should make me stop?</li></ol>
  <p style="font-size:11.5px;margin:6px 0 0"><b>Answers and advice</b> &nbsp;<span class="small">Date: __________ &nbsp; Spoke with: ______________________</span></p>
  <div class="lines"><div></div><div></div></div>''')
toc_row('Herb-and-medicine check', n)

def fill(rows): return '<div class="fill">' + ''.join(f'<span>{r}</span><i></i>' for r in rows) + '</div>'
n = page('''<div class="kick">Part 5 · Worksheets</div><h2>Emergency numbers</h2>
  <p style="font-size:12px">Fill this in today, while all is well. Post a copy by the phone and keep one in the glove box.</p>
  <div class="two stretch" style="grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:12px">
   <div class="warnbox" style="margin:0;text-align:center"><h3 style="font:800 30px 'Playfair Display',serif;margin:0">911</h3><p style="margin:2px 0 0;font-size:11px">Emergencies: breathing trouble, chest pain, stroke signs, severe bleeding</p></div>
   <div class="green" style="text-align:center"><h3 style="font:800 18px 'Playfair Display',serif;margin:6px 0 4px">1-800-222-1222</h3><p style="margin:0;font-size:11px">Poison Help, 24 hours, free and confidential</p></div>
   <div class="parch" style="text-align:center"><h3 style="font:800 30px 'Playfair Display',serif;margin:0">988</h3><p style="margin:2px 0 0;font-size:11px">Suicide &amp; Crisis Lifeline: call or text, any hour</p></div>
  </div>''' +
  fill(['My doctor', 'Dentist', 'Pharmacy', 'Nearest urgent care', 'Nearest emergency room', 'Emergency contact 1', 'Emergency contact 2', 'A nearby neighbor']) +
  '''<h3>Directions to my home</h3>
  <p class="small" style="margin:-3px 0 2px">Written for someone who has never been there: road names, landmarks, the turn that is easy to miss, and GPS coordinates if you have them.</p>
  <div class="lines"><div></div><div></div><div></div><div></div></div>
  <h3>Health notes for an emergency</h3>''' +
  fill(['My allergies', 'Medicine list kept at', 'Health conditions']))
toc_row('Emergency numbers', n)

# ================================================================ closing
n = page('''<div class="kick">A closing note</div><h2>The old ways, carried forward</h2>
  <p class="lead">When my grandmother passed, the jars on her kitchen shelf were divided among the family. I took the one marked
  "chamomile" in her careful hand. It sits on my own shelf now, and it still holds chamomile.</p>
  <p>What I have tried to pass along in these pages is not only her recipes but the spirit behind them: pay attention, use what is simple,
  and look after one another. And I have tried to add what she would have wanted to know: which plants quarrel with which medicines, who
  should step back, and when the kindest thing to do is pick up the phone and call the doctor.</p>
  <p>Start small. Learn one remedy well before you learn the next. Write things down. Grow a pot of mint or thyme on a windowsill and get to
  know it through the seasons. The old ways were never about miracles. They were about care: a warm cup handed over without a word, a cool
  cloth on a hot forehead, someone sitting with you until the worst of it passes.</p>
  <div class="quote" style="margin-top:30px">"Use what is simple, respect what is strong,<br>and never be too proud to call the doctor."<span>Solomon Reed</span></div>
  <div class="legal"><b>Important information.</b> This book offers general education about traditional practices only. It is not medical
  advice, and it is not a substitute for diagnosis, treatment or advice from a physician or other qualified healthcare professional. Always
  consult your physician before using any remedy in this book, and follow their guidance over anything written here, especially if you are
  pregnant or breastfeeding, caring for a child, have a health condition or take any medicine. No results are promised or implied;
  individual responses vary, and any plant can cause side effects or allergic reactions. Herbs and supplements are not approved by the U.S.
  Food and Drug Administration (FDA) to treat, cure or prevent any disease. Stop any remedy that causes discomfort, and seek medical help
  if you feel unwell. In an emergency, call 911.<br><br>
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
  <tr class="part"><td colspan="3">Closing</td></tr><tr><td class="k"></td><td>The old ways, carried forward</td><td class="n">{len(P)}</td></tr></table>'''

# remedy index below the contents table (number -> page)
idx = []
for i, (cls, body) in enumerate(P, 1):
    for m in re.finditer(r'<small>NO\.</small>(\d+)</div><div><h4>([^<]+)</h4>', body):
        idx.append((int(m.group(1)), m.group(2), i))
idx_html = '<div class="kick" style="margin-top:18px">The 25 remedies at a glance</div><div class="ridx">' + ''.join(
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
out = []
for i, (cls, body) in enumerate(P, 1):
    folio = '' if cls == 'cover' else f'<div class="folio"><span>{TITLE} · <b>Solomon Reed</b></span><span>{i}</span></div>'
    out.append(f'<section class="page {cls}">{body}{folio}</section>')
css = open(os.path.join(D, 'style.css')).read()
open(os.path.join(D, 'plan.html'), 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>{"".join(out)}</body></html>')
print('pages', len(P))
