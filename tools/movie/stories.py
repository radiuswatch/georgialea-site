"""3-minute movie stories for the automatic full-movie run (tools/movie/make_movie.py), Joseph 2026-12-28.

Every adventure is 30 scenes of 5 s: 6 under the sung theme, then 4 story parts of 6 scenes, each with 2 lines from Evie
(read at 0.4 s and 15.4 s into the part, so a line may run up to about 14 s). With the title card, the message card and the
credits the movie runs 3:00.

Each scene is (WHO, PICTURE, MOTION). WHO lists exactly who is in the shot, so nothing is guessed from the words:
  H = the child (HERO in the text), E = Emma, B = Bailey, plus the adventure's friends (FRIENDS below).
  An empty WHO means no people or dogs at all (animals named in the text are fine).
LINES has {name}; line 0 is read over the title card. The message card line is built from the order.
"""

# Who looks like what, per style. {hero} is filled in from the child's photo.
CAST = {
    'real': {
        'H': '{hero}',
        'E': ('Emma, a REAL photographed human girl about 7 years old, a real child actress with real skin and hair (NOT '
              'animated, NOT 3D, NOT a cartoon; the "Emma and Bailey" picture only shows her outfit and hairstyle: navy '
              'cardigan, white top, green plaid skirt, white knee socks, black shoes, black braids with yellow hair ties)'),
        'B': 'Bailey, a REAL living Cavalier-type puppy, white and chestnut fur, red collar (a real dog, not a toy or cartoon)',
    },
    'cartoon': {
        'H': '{hero}',
        'E': ('Emma, a 3D animated girl about 7 (navy cardigan, white top, green plaid skirt, white knee socks, black shoes, '
              'braids with yellow hair ties) exactly as in the "Emma and Bailey" picture'),
        'B': 'Bailey, a fluffy white and chestnut Cavapoo puppy with a red collar, exactly as in the "Emma and Bailey" picture',
    },
}
LOOK = {
    'real': ('Photorealistic live-action movie still from a big-budget family adventure film, vertical 9:16 frame, 35mm cinema '
             'camera, natural lighting, cinematic color grade, real human skin texture. '),
    'cartoon': 'Classic 3D animated family-movie still, vertical 9:16 frame, warm saturated colors, soft cinematic light. ',
}
CLIP = {
    'real': ('Photorealistic live-action family movie shot. {m} Locked-off static camera with a very slow push-in, keep the whole '
             'scene in frame, keep every face exactly the same as the first frame, natural realistic motion, real human children, '
             'real animals, no text.'),
    'cartoon': ('Classic 3D animated family movie shot. {m} Gentle smooth camera, keep the whole scene in frame, keep every face '
                'and outfit exactly the same as the first frame, smooth natural motion, no text.'),
}
NOBODY_ELSE = (' Nobody else is in this shot: no other people, children, adults or dogs appear or walk into the frame at any '
               'time; only who is already in the first frame.')
TAIL = (' No text, no letters, no logos anywhere. Plain clothes, no logos, no text on clothes. The hero photo is ONLY for the child\'s face, '
        'hair and skin tone: never copy its background, place, buildings, objects or vehicles; the setting is the scene described here.')

PIP = {
    'real': ('Pip, a REAL living baby sauropod as in a dinosaur nature documentary (natural reptile anatomy, small realistic eyes, '
             'bumpy pebbled scaly skin, muted sage-green with a pale cream throat and olive-teal mottled spots), gentle and '
             'baby-proportioned, shaped like "Pip"; it behaves like a real young animal (no cartoon smile or cartoon eyes)'),
    'cartoon': ('Pip, an adorable baby long-necked dinosaur (mint-green skin, pale yellow belly, little teal spots on its back, '
                'huge brown eyes) exactly as in the "Pip" picture'),
}
MOM = {
    'real': "Pip's Mom, a huge REAL adult sauropod with the same sage-green pebbled skin and olive-teal spots, long neck, gentle",
    'cartoon': "Pip's Mom, a huge gentle 3D animated long-necked dinosaur with the same mint-green skin and teal spots",
}
SANTA = {
    'real': ('Santa Claus played by a kind jolly older man with a full white beard, round gold glasses, a red suit with white fur '
             'trim, black belt and black boots'),
    'cartoon': ('Santa Claus, a kind jolly 3D animated older man with a full white beard, round gold glasses, a red suit with white '
                'fur trim, black belt and black boots'),
}
DEER = {
    'real': "Santa's reindeer, real brown reindeer with antlers and red harnesses with gold jingle bells (plain dark noses)",
    'cartoon': "Santa's reindeer, friendly 3D animated brown reindeer with antlers and red harnesses with gold jingle bells (plain dark noses)",
}

S = {}

S['dinosaur'] = dict(
    title='The Lost Baby Dinosaur', card=['{NAME}', 'and the', 'Lost Baby', 'Dinosaur'], friends=['Emma', 'Bailey', 'and Pip'],
    friend_cast={'pip': PIP, 'mom': MOM}, refs={'pip': 'Pip', 'mom': 'Pip'},
    music=['1-berry-woods-theme.mp3', '6-hero-march.mp3', '3-storm-chase.mp3', '1-berry-woods-theme.mp3'],
    lines=[
        '{name} and the Lost Baby Dinosaur.',
        'One sunny morning, {name}, Emma and Bailey found a big hollow log by the river. Something inside was blinking!',
        "It was a baby dinosaur named Pip, lost and far from home. Then Emma's Magic Book began to glow.",
        "The book showed Dino Valley, where Pip's mom was waiting. Off they went, past giant footprints!",
        'Then a wobbly log over rushing water. {name} carried Pip across, one careful step at a time.',
        'A sleepy triceratops was blocking the path. {name} had a funny idea. A tickle! It sneezed, and rolled aside.',
        'Then the rain came, and they huddled under a giant leaf. When the sun came back, Pip called out as loud as it could.',
        'Far away, someone called back. It was Mom! Everyone ran down the hill as fast as they could.',
        'Pip was home at last. Mom gave everyone a ride down her long neck, and {name} was the hero of the day.',
    ],
    scenes=[
        ('', 'Sunrise over Berry Woods: a sparkling river winding between berry bushes and tall trees, misty golden light. No characters.', 'Slow aerial glide along the river as the sun rises, birds fly past, water glitters.'),
        ('EB', 'Emma runs along the riverbank with Bailey bounding beside her, morning light.', 'Emma runs laughing, Bailey bounds after her, camera tracks with them.'),
        ('H', 'HERO runs down a grassy hill toward the river, waving both arms, big smile.', 'HERO runs downhill waving excitedly, camera pulls back.'),
        ('HEB', 'HERO, Emma and Bailey skip stones on the calm river, rings spreading on the water.', 'A stone skips across the water three times, the kids cheer, Bailey barks.'),
        ('HEB', 'HERO, Emma and Bailey jump together on a riverside rock, sun bursting behind them.', 'All three leap joyfully in slow motion, sunbeams flare, water sparkles.'),
        ('', 'A big hollow log drifts gently down a forest river and bumps against the grassy bank. No people.', 'The log floats slowly and bumps the bank with a soft thud, ripples spread.'),
        ('B', 'Bailey sniffs the end of a big hollow log on the riverbank, ears perked, tail wagging.', 'Bailey sniffs closer and closer, then jumps back startled as something moves inside.'),
        ('HE', 'HERO and Emma crouch and peek into a dark hollow log; only two big shiny eyes glow inside the dark log, nothing else visible.', 'The kids lean in slowly; the two eyes blink in the dark; the kids gasp.'),
        ('pip', 'Pip the baby dinosaur pokes its little head out of a hollow log on the riverbank, blinking sleepily. No people.', 'Pip slowly pokes its head out, yawns, and blinks.'),
        ('H pip', "Pip steps out of the log and sniffs HERO's outstretched hand.", 'Pip waddles out on chubby legs, sniffs the hand, then nuzzles it gently.'),
        ('pip', 'Pip looks around the unfamiliar woods and gives a small worried call. No people.', 'Pip looks left and right and gives a small worried call.'),
        ('E', 'Emma pulls a glowing old Magic Book from her satchel; golden light spills out.', "Emma opens the book and golden sparkles swirl up around her face."),
        ('', 'Close-up of an open old book: its page shows a painted valley with volcano-shaped hills, ferns and a big mother long-necked dinosaur. Only the book, no people.', 'The painted picture comes alive: the mother dinosaur raises its head.'),
        ('HEB pip', 'HERO, Emma, Bailey and Pip walk in a line along a jungle riverbank between giant ferns.', 'They march along the bank, Pip hurries on chubby legs to keep up.'),
        ('H', 'Giant three-toed dinosaur footprints in the mud; HERO kneels and puts a hand inside one.', "HERO's hand looks tiny inside the footprint; HERO looks up amazed."),
        ('', 'A fast foaming jungle river with a wobbly fallen log forming a bridge across it. No people.', 'The water rushes below, the log bridge sways a little.'),
        ('H pip', 'HERO carries Pip in both arms across a fallen log bridge over rushing water, step by careful step.', 'HERO crosses carefully, Pip clings on, water rushing below.'),
        ('HEB pip', 'HERO, Emma, Bailey and Pip cheer on the far side of the river, arms raised.', 'They high-five and cheer, Pip spins happily in a circle.'),
        ('', 'A sleepy triceratops lies across a jungle path, snoring, blocking the way. No people.', 'The triceratops snores, its big belly rising and falling, a leaf flutters on its nose.'),
        ('H', 'HERO tickles the nose of a sleeping triceratops with a long feathery fern.', 'The fern tickles, the triceratops wrinkles its nose and gives a giant sneeze.'),
        ('', 'A friendly triceratops rolls aside off a jungle path with a happy face. No people.', 'The triceratops sneezes, chuckles warmly, and rolls over out of the path.'),
        ('HEB pip', 'Rain falls; HERO, Emma, Bailey and Pip shelter together under a giant leaf like an umbrella.', 'Rain patters on the leaf, the friends huddle together, Pip snuggles close.'),
        ('', 'The rain stops, the sun breaks through and a bright rainbow arches over a green valley with volcano-shaped hills. No people.', 'The clouds part, sunbeams burst through, a rainbow appears.'),
        ('pip', 'Pip stands tall on a grassy hilltop and calls out, stretching its neck. No people.', 'Pip takes a breath, stretches its neck and calls out loudly.'),
        ('mom', "Far away, Pip's Mom, a big long-necked dinosaur, lifts her head from a lake and calls back. No people.", 'Mom raises her long neck and answers with a deep, warm call.'),
        ('HEB pip', 'HERO, Emma, Bailey and Pip run down a grassy hill toward the valley, Pip in the lead.', 'They run downhill laughing, Pip waddling as fast as it can in front.'),
        ('mom pip', 'Mom dinosaur lowers her long neck toward Pip at a golden lakeshore. No people.', 'Mom slowly lowers her neck all the way down to Pip.'),
        ('mom pip', 'Pip and Mom nuzzle cheeks tenderly, eyes closed, at the golden lakeshore. No people.', 'They nuzzle gently; Pip snuggles in.'),
        ('HEB mom', 'HERO, Emma and Bailey slide down the long neck of the big gentle mother dinosaur like a slide, laughing.', 'HERO slides down the long neck laughing, arms up; Emma and Bailey follow.'),
        ('HEB', 'HERO, Emma and Bailey walk home along a river path at sunset, turning to wave at the camera.', 'They walk away, turn and wave goodbye, the sun sets behind them.'),
    ])

S['berry-woods'] = dict(
    title='The Berry Woods Adventure', card=["{NAME}'s", 'Berry Woods', 'Adventure'], friends=['Emma', 'and Bailey'],
    friend_cast={}, refs={},
    music=['1-berry-woods-theme.mp3', '5-magic-book-reveal.mp3', '4-old-cabin-mystery.mp3', '1-berry-woods-theme.mp3'],
    lines=[
        "{name}'s Berry Woods Adventure.",
        'One sunny morning, {name} followed a glowing butterfly deep into Berry Woods. But which way was home?',
        'Then Bailey popped out of the bushes, and Emma waved hello. Soon they were picking berries together.',
        'Emma opened her Magic Book. Its glowing page showed a map, with a winding path all the way home.',
        'They hopped across the stepping stones, and a friendly owl pointed the way with its wing.',
        'Then a thick fog rolled in. {name} and Emma held hands, and Bailey stayed close.',
        'Little fireflies lit the way like lanterns, right through a hollow tree tunnel.',
        'And there it was. Home! They ran down the hill, laughing all the way.',
        'They shared their berries as the sun went down. {name}, you found your way home, and made two new friends.',
    ],
    scenes=[
        ('', 'Sunrise over Berry Woods: a cozy wooden cabin on a hill, berry bushes, wildflowers, misty golden light. No characters.', 'Slow sweeping aerial glide toward the cabin as the sun rises, birds fly past.'),
        ('EB', "Emma runs out of a cozy cabin's front door with Bailey bounding beside her, morning light.", 'Emma runs out laughing and Bailey bounds after her, camera tracks with them.'),
        ('H', 'HERO runs through a wildflower meadow waving both arms, big smile.', 'HERO runs through the flowers waving excitedly, petals drift up.'),
        ('B', 'Bailey bounces through berry bushes chasing a blue butterfly.', 'Bailey leaps playfully after the butterfly, ears flopping, tail wagging.'),
        ('HEB', 'HERO, Emma and Bailey spin in a circle holding hands in a flower meadow.', 'They spin around laughing, Bailey hopping in the middle, petals swirl up.'),
        ('HEB', 'HERO, Emma and Bailey jump high together on a hilltop, sun bursting behind them.', 'All three leap joyfully in slow motion, sunbeams flare.'),
        ('H', 'HERO follows a softly glowing blue butterfly along a forest path into tall trees.', 'The butterfly flutters ahead and HERO follows it, curious.'),
        ('H', 'HERO stands in a tall quiet forest, looking around, unsure which way is home.', 'HERO turns slowly, looking left and right, a little unsure.'),
        ('HB', 'Bailey bursts out of a berry bush and happily licks HERO\'s hand.', 'Bailey pops out of the bush wagging and licks the hand; HERO laughs.'),
        ('E', 'Emma waves hello from a sunny forest path, smiling.', 'Emma waves and walks closer, smiling warmly.'),
        ('HEB', 'HERO, Emma and Bailey pick berries into a wicker basket in a sunny berry patch.', 'They drop berries into the basket, Bailey sniffs it curiously.'),
        ('HEB', 'Bailey with purple berry juice on its nose; HERO and Emma laugh.', 'Bailey licks its purple nose; the kids burst out laughing.'),
        ('E', 'Emma pulls a glowing old Magic Book from her satchel in the forest; golden light spills out.', 'Emma opens the book and golden sparkles swirl up around her.'),
        ('', 'Close-up of an open old book: its page shows a painted map of Berry Woods with a winding path to a little cabin. Only the book, no people.', 'Golden light traces the winding path across the painted map.'),
        ('H', 'HERO hops across flat stepping stones over a sparkling forest stream.', 'HERO hops from stone to stone, arms out for balance.'),
        ('EB', 'Emma and Bailey hop across stepping stones over a sparkling stream.', 'Emma hops carefully, Bailey leaps from stone to stone.'),
        ('', 'A friendly round owl on a mossy branch points down the path with one wing. No people.', 'The owl blinks slowly, hoots, and points with its wing.'),
        ('HEB', 'HERO, Emma and Bailey walk under a mossy branch along a forest path, looking up and waving.', 'They wave up at the branch as they walk on.'),
        ('', 'Thick soft fog rolls between tall trees in Berry Woods. No people.', 'The fog drifts slowly between the trees.'),
        ('HEB', 'HERO and Emma hold hands walking through soft fog, Bailey close beside them.', 'They walk slowly through the fog holding hands, Bailey sticks close.'),
        ('', 'Hundreds of fireflies light up like tiny lanterns in a misty forest. No people.', 'The fireflies blink on one by one and drift through the mist.'),
        ('HEB', 'Fireflies swirl around HERO, Emma and Bailey in a misty forest; the kids smile in wonder.', 'The fireflies circle around them; the kids reach out gently.'),
        ('', 'A giant hollow tree trunk tunnel in the forest, warm light glowing at the far end. No people.', 'Light glows and flickers at the end of the tunnel.'),
        ('HEB', 'HERO, Emma and Bailey crawl through a big hollow tree tunnel toward warm light, laughing.', 'They crawl forward laughing, Bailey trotting ahead.'),
        ('HEB', 'HERO, Emma and Bailey, seen from behind, stand on a hilltop looking at a cozy cabin with warm windows at sunset.', 'They stand still, then HERO points at the cabin happily.'),
        ('HEB', 'HERO, Emma and Bailey run down a grassy hill toward a cozy cabin at sunset.', 'They run downhill laughing, Bailey bounding ahead.'),
        ('HEB', 'HERO, Emma and Bailey share berries on a picnic blanket at sunset.', 'They pass the berry basket around, Bailey wags its tail.'),
        ('HEB', 'A big group hug: HERO and Emma hug with Bailey squeezed happily in the middle, sunset light.', 'They hug tight, Bailey licks both faces, everyone laughs.'),
        ('', 'An old Magic Book lying open on a picnic blanket glows gold at sunset. No people.', 'Golden sparkles rise softly from the pages.'),
        ('HEB', 'HERO, Emma and Bailey walk along a path toward a cozy cabin at sunset, turning to wave at the camera.', 'They walk away, then turn and wave goodbye, the sun sets behind them.'),
    ])

S['christmas'] = dict(
    title='Christmas in Berry Woods', card=["{NAME}'s", 'Christmas in', 'Berry Woods'], friends=['Emma', 'Bailey', 'and Santa'],
    friend_cast={'santa': SANTA, 'deer': DEER}, refs={},
    music=['5-magic-book-reveal.mp3', '6-hero-march.mp3', '5-magic-book-reveal.mp3', '2-sleepy-berries.mp3'],
    lines=[
        "{name}'s Christmas in Berry Woods.",
        'Snow fell on Berry Woods. Then, jingle jingle, a sleigh landed in the clearing. It was Santa!',
        'His presents had tumbled into the snow, and he needed a helper. Emma and Bailey picked {name}!',
        '{name} dug presents out of the snow, Bailey pulled the sled, and Emma stacked them high.',
        'Every gift went back in the sleigh with a bow on top. The reindeer stamped their hooves. Time to fly!',
        'Up, up they went, over the snowy trees and across the moon!',
        'At every rooftop, {name} dropped a present down the chimney, quiet as a mouse.',
        'Back in Berry Woods, Santa gave {name} a special present. A little golden bell!',
        'Then cocoa by the fire, and one last wave as Santa flew away. Thank you, {name}, the best helper of all.',
    ],
    scenes=[
        ('', 'Snowy sunrise over Berry Woods: a cozy cabin with smoke from the chimney, snow-covered pine trees, soft pink light. No characters.', 'Slow aerial glide toward the cabin as snow falls gently.'),
        ('EB', 'Emma runs out into the snow, Bailey bounding beside her wearing a tiny red Santa hat.', 'Emma runs laughing through the snow, Bailey hops after her.'),
        ('H', 'HERO in a warm winter coat catches snowflakes on their tongue in a snowy forest.', 'HERO tilts their head back and catches snowflakes, smiling.'),
        ('HEB', 'HERO, Emma and Bailey build a snowman with a carrot nose and a scarf.', 'They pat the snowman, Emma pushes in the carrot nose, Bailey wags.'),
        ('HE', 'HERO and Emma make snow angels side by side in fresh snow.', 'They sweep their arms and legs, laughing.'),
        ('HEB', 'HERO and Emma toss soft snowballs while Bailey leaps to catch them.', 'Snowballs fly gently, Bailey jumps and snaps at the snow.'),
        ('santa deer', "Santa's red sleigh pulled by reindeer lands in a snowy forest clearing, Santa holding the reins.", 'The sleigh glides down and lands softly, snow puffs up, bells jingle.'),
        ('santa', 'Santa steps out of his red sleigh in the snowy clearing, looking worried.', 'Santa climbs down, looks around and scratches his beard.'),
        ('', 'Wrapped Christmas presents with ribbons scattered across the snow in a forest clearing. No people.', 'Snowflakes fall softly onto the scattered presents.'),
        ('HEB santa', 'Santa kneels in the snow and talks warmly with HERO, Emma and Bailey.', 'Santa talks and gestures kindly; the kids listen wide-eyed.'),
        ('HEB', 'Emma and Bailey look at each other, then point happily at HERO in the snow.', 'Emma grins and points at HERO, Bailey barks; HERO beams.'),
        ('H', 'HERO puts on a little green helper hat in the snow, grinning proudly.', 'HERO pulls the hat on and stands up tall, proud.'),
        ('H', 'HERO digs wrapped presents out of the snow and holds one up.', 'HERO brushes snow off a present and lifts it up happily.'),
        ('B', 'Bailey pulls a little wooden sled loaded with wrapped presents through the snow.', 'Bailey trots forward pulling the sled, tail wagging.'),
        ('E', 'Emma stacks wrapped presents into a tall neat pile in the snow.', 'Emma sets one more present on top and claps.'),
        ('HEB', "HERO, Emma and Bailey load wrapped presents into the back of Santa's red sleigh.", 'They lift presents into the sleigh one by one.'),
        ('H', 'HERO ties a big red bow on the top of the present pile in the sleigh.', 'HERO pulls the ribbon into a big bow and smiles.'),
        ('deer', "Santa's reindeer stamp their hooves in the snow, gold bells jingling on their harnesses. No people.", 'The reindeer stamp and toss their heads, bells jingling.'),
        ('HEB santa deer', "Santa's sleigh lifts off into the night sky with Santa, HERO, Emma and Bailey inside, reindeer in front.", 'The sleigh rises up over the trees, snow trailing behind.'),
        ('', 'A tiny sleigh and reindeer silhouette flies across a huge full moon over snowy pine trees. No people visible.', 'The silhouette glides slowly across the moon.'),
        ('HE', "HERO and Emma look over the side of a flying sleigh at twinkling village lights below, delighted.", 'They lean over and point at the lights, eyes wide.'),
        ('H santa', 'On a snowy rooftop, HERO gently drops a wrapped present down a brick chimney while Santa watches.', 'HERO lets go of the present and covers their mouth to stay quiet.'),
        ('', 'Cozy snowy village houses with glowing windows at night. No people.', 'Snow falls softly, windows glow warm.'),
        ('B', 'Bailey in a tiny Santa hat sits happily in the flying sleigh, snow sparkling around.', 'Bailey wags and barks happily as snow sparkles past.'),
        ('santa deer', "Santa's sleigh lands back in the snowy Berry Woods clearing at night.", 'The sleigh glides down and lands softly, bells jingle.'),
        ('H santa', 'Santa hands HERO a small wrapped present in the snowy clearing.', 'Santa smiles and gives the present; HERO takes it carefully.'),
        ('H', 'HERO opens a small box and finds a shiny little golden bell inside.', 'HERO lifts the golden bell and rings it gently, amazed.'),
        ('HEB', 'HERO, Emma and Bailey drink hot cocoa by a crackling fireplace in a cozy cabin, stockings hanging.', 'They sip cocoa and smile, the fire flickers, Bailey curls up.'),
        ('B', 'Bailey sneaks a gingerbread cookie from a plate by the fireplace.', 'Bailey reaches up and gently takes a cookie, tail wagging.'),
        ('HEB', "HERO, Emma and Bailey wave goodbye in the snow as Santa's sleigh flies off into the stars far away.", 'They wave up at the sky as the sleigh disappears into the stars.'),
    ])

S['birthday'] = dict(
    title="Bailey's Big Birthday Party", card=["Bailey's Big", 'Birthday Party', 'starring', '{NAME}'], friends=['Emma', 'and Bailey'],
    friend_cast={}, refs={},
    music=['1-berry-woods-theme.mp3', '6-hero-march.mp3', '1-berry-woods-theme.mp3', '2-sleepy-berries.mp3'],
    lines=[
        "Bailey's Big Birthday Party, starring {name}.",
        "Today was a very special day in Berry Woods. It was Bailey's birthday, and {name} was the guest of honor!",
        'They picked the biggest berries, and baked a cake. Oops, a puff of flour!',
        'Bailey sneaked a lick of frosting, and the forest friends hung the decorations.',
        'Then a storm cloud rolled in! {name} had an idea. A big quilt tent kept the party dry, until a rainbow came out.',
        'The guests arrived, bunnies, a hedgehog and a little fawn, each with a tiny present.',
        'They raced, blew bubbles, swung on the swing, and {name} danced the silliest dance of all.',
        'Then came the cake! Bailey took a big breath, and blew out every candle.',
        'And there was a surprise for {name} too, a cupcake and a wish. The best party in all of Berry Woods.',
    ],
    scenes=[
        ('', 'Sunrise over Berry Woods: a cozy wooden cabin on a hill, berry bushes, wildflowers, misty golden light. No characters.', 'Slow sweeping aerial glide toward the cabin as the sun rises, birds fly past.'),
        ('EB', "Emma bursts out of a cozy cabin's front door with Bailey bounding beside her, morning light.", 'Emma runs out laughing and Bailey bounds after her.'),
        ('B', 'Bailey bounces through berry bushes chasing a blue butterfly.', 'Bailey leaps playfully after the butterfly, ears flopping.'),
        ('H', 'HERO runs down a grassy hill waving both arms, big smile, toward the camera.', 'HERO runs downhill waving excitedly, camera pulls back.'),
        ('HEB', 'HERO, Emma and Bailey spin in a circle holding hands in a flower meadow.', 'They spin around laughing, Bailey hopping in the middle.'),
        ('HEB', 'HERO, Emma and Bailey jump high together on a hilltop, sun bursting behind.', 'All three leap joyfully in slow motion, sunbeams flare.'),
        ('E', 'Cozy cabin kitchen; Emma stands on tiptoe looking at a wall calendar with a red paw print drawn on one day (no writing).', 'Emma gasps happily and points at the paw print.'),
        ('HE', "At the cabin door, Emma whispers a secret into HERO's ear; HERO grins wide.", 'Emma whispers; HERO\'s eyes go wide and HERO grins and nods.'),
        ('EB', 'Emma places a little striped party hat on Bailey\'s head in the kitchen.', 'Emma gently sets the party hat on Bailey; Bailey tilts its head proudly.'),
        ('H', 'In a sunny berry patch, HERO stretches up on tiptoes to pick a giant shiny strawberry.', 'HERO stretches, wobbles, then picks the strawberry and holds it up proudly.'),
        ('HE', "A puff of flour covers HERO's face in the cabin kitchen; Emma giggles.", 'A flour cloud puffs up, HERO blinks with a white face, both laugh.'),
        ('HE', 'HERO places fresh berries on top of a big white frosted cake while Emma swirls frosting.', 'HERO places berries one by one; Emma swirls frosting with a spatula.'),
        ('B', 'Bailey on its hind legs sneaks a lick of frosting from a mixing bowl on a chair.', 'Bailey licks the bowl, then freezes guiltily with frosting on its nose.'),
        ('H', 'In the garden, HERO blows up a big red balloon, cheeks puffed out.', 'HERO puffs and the balloon grows bigger and bigger.'),
        ('E', 'Friendly squirrels and rabbits help Emma hang colorful bunting between two trees.', 'Squirrels scamper along the branches with the bunting; Emma ties the ends.'),
        ('', 'A dark gray cloud rolls over a decorated garden party table, wind blowing the bunting. No people.', 'The cloud rolls in, shadows sweep across the garden, the bunting flaps.'),
        ('HEB', 'HERO and Emma hold a big patchwork quilt up like a tent over the party table in the rain; Bailey sits dry underneath.', 'Rain drums on the quilt, the kids hold it high, Bailey wags.'),
        ('', 'The rain stops and a huge bright rainbow appears over Berry Woods and the garden party. No people.', 'Clouds part, sunbeams break through and the rainbow fades in.'),
        ('', 'Forest animals arrive at a garden party: two rabbits, a little fawn, a hedgehog and songbirds carrying tiny presents. No people.', 'The animals walk in a happy little parade, birds flutter.'),
        ('B', 'Bailey in a party hat touches noses with a little rabbit in the garden.', 'Bailey sniffs noses with the bunny and spins happily.'),
        ('HB', 'HERO and Bailey race across a sunny meadow, Bailey just ahead.', 'They race side by side; HERO laughs and lets Bailey win.'),
        ('EB', 'Emma blows giant soap bubbles in the garden while Bailey jumps to pop them.', 'Shimmering bubbles float, Bailey leaps and pops them with its nose.'),
        ('HE', 'Emma pushes HERO on a rope tree swing decorated with ribbons and flowers.', 'HERO swings high and low laughing, ribbons flutter.'),
        ('H', 'HERO does a silly happy dance in the garden while two bunnies hop along.', 'HERO wiggles and spins, the bunnies hop and copy.'),
        ('HE', 'HERO and Emma carefully carry out a frosted berry cake with glowing candles.', 'They walk slowly and proudly, candle flames flicker.'),
        ('B', 'Bailey in a party hat takes a big breath and blows out the candles on the berry cake.', 'Bailey puffs its cheeks and blows; the flames go out in little wisps.'),
        ('HEB', 'Confetti bursts over the garden party as HERO, Emma and Bailey cheer.', 'Colorful confetti rains down, they throw their arms up.'),
        ('HE', 'Emma gives HERO a cupcake with a single lit candle; HERO is surprised and delighted.', 'HERO turns, gasps and smiles as Emma holds out the cupcake.'),
        ('HB', 'HERO closes their eyes and blows out the cupcake candle; Bailey jumps into their arms.', 'HERO blows out the candle and Bailey jumps up for a hug.'),
        ('HEB', 'Sunset on a hilltop with fireflies; HERO, Emma and Bailey sit together watching the sky.', 'Fireflies drift up, the sky glows orange and pink.'),
    ])

# Super Hero Adventure (Joseph, 2026-12-30: "Name it Super Hero adventure"). An original hero: purple and gold suit, gold
# cape, gold star, golden rope-lights from star wristbands; never a red and blue web suit, a spider symbol or a full mask.
SUIT = ('wearing a purple super suit with gold trim, a short gold cape, a big gold star on the chest and gold star '
        'wristbands, plain purple boots, NO mask, face fully visible')
KIT = {
    'real': 'Mittens, a REAL tiny orange tabby kitten with white paws (a real kitten, not a toy or cartoon)',
    'cartoon': 'Mittens, a tiny fluffy 3D animated orange tabby kitten with white paws and big green eyes',
}

S['superhero'] = dict(
    title='The Super Hero Adventure', card=['{NAME}', 'and the', 'Super Hero', 'Adventure'], friends=['Emma', 'Bailey', 'and Mittens'],
    friend_cast={'kit': KIT}, refs={},
    # Joseph, 2026-12-31: "Do the same for the super hero adventure for Emma and Bailey as well" (whole movie)
    outfit_from=0,   # Joseph, 2026-12-31: "Emma and Bailey should wear the costumes for the full movie"
    outfit=(' In this story Emma wears her own navy blue super suit with gold trim, a short gold cape and a plain gold star on the '
            'chest (no letter), navy boots, NO mask, face fully visible, her braids with yellow hair ties showing, instead of her cardigan and '
            'skirt, and Bailey wears a tiny navy super suit with a little gold star and a tiny gold cape.'),
    music=['6-hero-march.mp3', '5-magic-book-reveal.mp3', '3-storm-chase.mp3', '6-hero-march.mp3'],
    lines=[
        '{name} and the Super Hero Adventure.',
        "One morning in Berry Woods, {name}, Emma and Bailey saw a shooting star land in the grass. Emma's Magic Book began to sparkle.",
        'The book said: this star chooses a hero with a kind heart. And it chose {name}! Whoosh! A golden super suit, and a cape for Bailey too.',
        '{name} held up both hands, and golden ropes of light shot out. Up, up, and swing! Over the treetops and into Berry Town.',
        'From the top of the clock tower, {name} could see the whole town. Then a big gust of wind came roaring down the street.',
        'Oh no! A balloon cart was rolling toward the pond, with nobody holding on. {name} swung down and caught it, just in time.',
        'Then they heard a tiny meow. A little kitten named Mittens was stuck at the very top of the tallest tree.',
        '{name} swung up, scooped up Mittens, and came gently back down. Hooray! Bailey wagged and wagged.',
        'As the sun went down, {name} smiled. Being a super hero means being brave, and kind. Berry Town is safe, thanks to {name}!',
    ],
    scenes=[
        ('', 'Sunrise over Berry Woods with a small cozy town of colorful rooftops and a clock tower beyond the trees, misty golden light. No characters.', 'Slow aerial glide over the trees toward the little town as the sun rises.'),
        ('EB', 'Emma runs through a sunny meadow at the edge of Berry Woods with Bailey bounding beside her.', 'Emma runs laughing, Bailey bounds after her, camera tracks with them.'),
        ('H', 'HERO runs across the sunny meadow waving both arms, big smile.', 'HERO runs toward the camera waving excitedly, camera pulls back.'),
        ('HEB', 'HERO, Emma and Bailey play tag around a big berry tree in the meadow.', 'They run around the tree laughing, Bailey darts between them.'),
        ('', 'A shooting star streaks across the bright morning sky and lands softly in tall meadow grass with a warm golden glow. No people.', 'The star streaks down and lands with a gentle golden flash; sparkles drift up from the grass.'),
        ('B', 'Bailey sniffs a small glowing gold star lying in the tall grass, ears perked, tail wagging.', 'Bailey sniffs closer, the star twinkles, Bailey wags and hops back.'),
        ('HE', 'HERO and Emma kneel in the grass and gaze at a small glowing gold star, amazed.', 'The kids lean in slowly; the star pulses with soft golden light on their faces.'),
        ('E', 'Emma pulls a glowing old Magic Book from her satchel; golden light spills out.', 'Emma opens the book and golden sparkles swirl up around her face.'),
        ('', 'Close-up of an open old book: its page shows a painted gold star shining over a painted little town with a clock tower. Only the book, no people.', 'The painted star on the page begins to twinkle and glow.'),
        ('H', 'HERO holds the glowing gold star in cupped hands as golden sparkles swirl all around.', 'Golden sparkles swirl faster and faster around HERO, light glows brighter.'),
        ('H', f'HERO stands proud in the meadow, now {SUIT}, hands on hips, cape fluttering in the breeze.', 'The cape flutters, HERO smiles and plants hands on hips; sparkles fade away.'),
        ('B', 'Bailey proudly wears a tiny gold cape, chest puffed out, in the meadow.', 'Bailey puffs out his chest, the little cape flutters, tail wags.'),
        ('H', f'HERO, {SUIT}, raises both arms; glowing golden ropes of light shoot from the wristbands up to a high tree branch.', 'Golden light ropes shoot upward and catch the branch; HERO grips them, ready to swing.'),
        ('H', f'HERO, {SUIT}, swings between tall trees on a glowing golden rope of light, cape flying.', 'HERO swings in a smooth arc between the trees, cape streaming behind.'),
        ('EB', 'Emma and Bailey cheer and point up at the sky from the meadow.', 'Emma jumps and cheers, Bailey barks happily, both looking up.'),
        ('', 'A cozy little town main street with colorful shops, a pond and a tall clock tower, sunny day. No people.', 'Slow glide down the empty sunny street toward the clock tower.'),
        ('H', f'HERO, {SUIT}, stands on top of the town clock tower looking out over the rooftops, cape blowing.', 'HERO gazes over the town, cape blowing in the wind, camera slowly circles.'),
        ('', 'A strong gust of wind blows leaves and bunting down an empty town street, trees bending. No people.', 'Leaves swirl down the street, bunting flaps hard, trees sway in the gust.'),
        ('', 'A colorful balloon cart rolls by itself down a sloping town street toward a pond, balloons bobbing. No people.', 'The cart rolls faster down the slope, balloons bobbing and tugging.'),
        ('H', f'HERO, {SUIT}, swings down toward the town street on a glowing golden rope.', 'HERO swoops down on the light rope, cape streaming, eyes on the street.'),
        ('H', f'HERO, {SUIT}, holds the handle of a colorful balloon cart at the very edge of a pond, heels planted.', 'HERO pulls back hard and the cart stops right at the water; balloons bounce.'),
        ('HEB', f'Emma and Bailey run up and cheer beside HERO ({SUIT}) and the saved balloon cart.', 'Emma throws her arms up, Bailey jumps around, HERO grins.'),
        ('kit', 'A tiny orange tabby kitten clings to the very top branch of a tall tree, meowing. No people.', 'The kitten wobbles on the branch and gives a tiny meow.'),
        ('HE', f'HERO ({SUIT}) and Emma look up at a tall tree and point.', 'They look up and point, Emma covers her mouth worried.'),
        ('H', f'HERO, {SUIT}, swings up the tall tree on a glowing golden rope.', 'HERO rises up past the branches on the light rope, cape flowing.'),
        ('H kit', f'HERO, {SUIT}, gently scoops up the tiny orange kitten at the top of the tree.', 'HERO slowly lifts the kitten and holds it close; the kitten snuggles in.'),
        ('H kit', f'HERO, {SUIT}, glides gently down from the tree holding the kitten, cape spread out.', 'HERO drifts softly down to the grass, holding the kitten safe.'),
        ('HEB kit', f'HERO ({SUIT}) hands the tiny kitten to Emma while Bailey sniffs it gently.', 'Emma cuddles the kitten, Bailey sniffs its nose, everyone smiles.'),
        ('HEB', f'HERO ({SUIT}), Emma and Bailey stand on a hill above the little town at sunset, the cape blowing.', 'The cape blows in the warm breeze, the sun sinks behind the town.'),
        ('HEB', f'HERO ({SUIT}), Emma and Bailey walk home along a path at sunset, turning to wave at the camera.', 'They walk away, turn and wave goodbye, the sun sets behind them.'),
    ])

# The Big Race Adventure (Joseph, 2026-12-31: "an adventure with racing cars ... driving uniform same choices for boys and girls
# ... the kids drive the race car and at the end they stand on the stage and get the medal around their neck with balloons and
# confetti falling"). Our own race cars and track: never a toy brand name or logo, no flame logo, no orange toy track.
# One child: Emma rides in the passenger seat with Bailey on her lap (Joseph, 2026-12-31). 2-3 children: they drive one at a time and
# the others cheer in the pit with Emma and Bailey (make_movie.scene).
# RACESUIT and CAR use the same color choices as the super suit (SUITS in movie/lib.php); "purple" is swapped for the chosen color.
RACESUIT = ('wearing a purple racing suit with white racing stripes and a white chest patch, matching purple racing gloves, '
            'a purple racing helmet with the visor up, face fully visible')
CAR = ('a small shiny purple kid-size two-seat race car (a driver seat and a passenger seat side by side) with white racing stripes and '
       'a big white circle on the hood, open cockpit, chunky black tires, no writing or logos on the car')
TURT = {
    'real': 'Shelly, a REAL small green turtle with a patterned shell (a real turtle, not a toy or cartoon)',
    'cartoon': 'Shelly, a small cute 3D animated green turtle with a patterned shell and big friendly eyes',
}

S['race'] = dict(
    title='The Big Race Adventure', card=['{NAME}', 'and the', 'Big Race', 'Adventure'], friends=['Emma', 'Bailey', 'and Shelly'],
    friend_cast={'turt': TURT}, refs={},
    # samples 2026-12-31: without this several scenes landed on a beach
    setting=' Setting: the Berry Woods race track among tall green trees and grassy hills; no beach, no ocean, no sand.',
    # Joseph, 2026-12-31: "Put her and Bailey in racing uniforms also" (whole movie)
    outfit_from=0,   # Joseph, 2026-12-31: "Emma and Bailey should wear the costumes for the full movie"
    outfit=(' In this story Emma wears a navy blue racing suit with yellow racing stripes and a plain white chest patch (no letter), '
            'navy racing gloves and a navy racing helmet with the visor up (her braids with yellow hair ties showing) instead of her cardigan '
            'and skirt, and Bailey wears a tiny red racing jacket and a tiny red racing helmet with little round goggles (Joseph: "With helmets also for them").'),
    music=['6-hero-march.mp3', '5-magic-book-reveal.mp3', '3-storm-chase.mp3', '6-hero-march.mp3'],
    lines=[
        '{name} and the Big Race Adventure.',
        'One sunny morning in Berry Town, {name}, Emma and Bailey heard engines humming. The Berry Woods Grand Race was today!',
        "Emma's Magic Book began to sparkle, and whoosh! A racing suit, a helmet, and {name}'s very own race car!",
        'Emma and Bailey hopped into the passenger seat. Engines on! Ready, set, go! {name} zoomed off down the twisty track.',
        'Around the bends, through Berry Woods, and around the big swooping curve! The crowd cheered and cheered.',
        'Oh no! A little turtle named Shelly was crossing the track. {name} slowed right down and waited, so Shelly was safe.',
        'Then {name} sped up again, past the berry trees, faster and faster toward the finish line!',
        'The checkered flag waved, and {name} crossed the finish line first! Emma and Bailey cheered and cheered.',
        'On the winners stage, {name} got a shiny gold medal. Balloons floated up and confetti fell everywhere. What a race, {name}!',
    ],
    scenes=[
        ('', 'Sunrise over Berry Woods: a colorful race track with red and white curbs winds through the trees past a little town, checkered flags fluttering. No characters.', 'Slow aerial glide along the winding track toward the little town as the sun rises.'),
        ('EB', 'Emma and Bailey walk down a sunny little town street hung with checkered race flags and bunting.', 'Emma skips along, Bailey trots beside her, flags flutter overhead.'),
        ('H', 'HERO runs down the sunny town street waving both arms, big smile.', 'HERO runs toward the camera waving excitedly, camera pulls back.'),
        ('HEB', 'HERO, Emma and Bailey look through a fence at a shiny race track with colorful flags, amazed.', 'The kids lean on the fence and point, Bailey stands up on his back legs to see.'),
        ('E', 'Emma pulls a glowing old Magic Book from her satchel; golden light spills out.', 'Emma opens the book and golden sparkles swirl up around her face.'),
        ('H', 'HERO stands in a swirl of golden sparkles beside the race track, eyes wide with wonder.', 'Golden sparkles swirl faster and faster around HERO, light glows brighter.'),
        ('H', f'HERO stands proud beside the race track, now {RACESUIT}, hands on hips, big smile.', 'HERO grins and gives a thumbs up; the last sparkles fade away.'),
        ('', f'Close-up of {CAR}, gleaming on the starting grid as golden sparkles fade. No people.', 'Sparkles drift off the shiny car, sunlight glints along the stripes.'),
        ('B', 'Bailey proudly wears tiny round racing goggles, sitting up straight, tail wagging.', 'Bailey tilts his head, the goggles glint, tail wags.'),
        ('HEB', f'HERO, {RACESUIT}, sits in the driver seat of {CAR} on the starting line with Emma in the passenger seat holding Bailey on her lap, Bailey in tiny goggles.', 'HERO grips the wheel and grins, Emma bounces in her seat, Bailey barks happily.'),
        ('', 'A big race start light on a pole beside the track glows red, then yellow, then green. No people.', 'The lights switch from red to yellow to green.'),
        ('E', 'Emma waves a small green flag high in the air, cheering, at the start of a race.', 'Emma swings the little green flag in a big arc.'),
        ('HEB', f'HERO, {RACESUIT}, drives {CAR} away from the starting line with Emma in the passenger seat holding Bailey on her lap, Bailey\'s ears flapping.', 'The car rolls forward toward the camera, Emma cheers, Bailey\'s ears flap in the wind.'),
        ('HEB', f'HERO, {RACESUIT}, drives {CAR} around a twisty bend through tall Berry Woods trees with Emma in the passenger seat holding Bailey on her lap.', 'The car leans into the bend and speeds through the trees, leaves swirl.'),
        ('HEB', f'HERO, {RACESUIT}, drives {CAR} around a big swooping curve of the race track with Emma in the passenger seat holding Bailey on her lap, everyone smiling.', 'The car swoops gently around the big curve.'),
        ('', 'A colorful grandstand full of flags and balloons beside the race track, flags waving. No people.', 'Flags wave and balloons bob along the grandstand.'),
        ('HEB', f'HERO, {RACESUIT}, drives {CAR} past berry trees, waving at the camera with Emma in the passenger seat holding Bailey on her lap.', 'The car zips past, HERO and Emma wave, berry trees blur by.'),
        ('turt', 'A little green turtle slowly crosses the race track. No people.', 'The turtle takes slow little steps across the track.'),
        ('HEB turt', f'HERO, {RACESUIT}, has stopped {CAR} gently, waiting kindly while a little turtle crosses the track in front with Emma in the passenger seat holding Bailey on her lap.', 'HERO smiles and waits, the turtle steps slowly past, Bailey tilts his head.'),
        ('H turt', f'HERO, {RACESUIT}, kneels on the grass beside the track smiling at the little turtle.', 'HERO waves gently, the turtle blinks and nods.'),
        ('E', 'Emma claps proudly and gives a big thumbs up, at a race track.', 'Emma claps and gives a big thumbs up.'),
        ('HEB', f'HERO, {RACESUIT}, drives {CAR} down a long straight of the race track with Emma in the passenger seat holding Bailey on her lap.', 'The car speeds toward the camera, wind rushing past.'),
        ('', 'The finish line: a big checkered arch over the race track with flags on both sides, sunny. No people.', 'Flags flutter on the checkered arch, sunshine sparkles.'),
        ('HEB', f'HERO, {RACESUIT}, drives {CAR} across the finish line under the checkered arch, a checkered flag waving with Emma in the passenger seat holding Bailey on her lap.', 'The car crosses the line, the checkered flag waves, HERO and Emma throw their fists up.'),
        ('HEB', f'HERO, {RACESUIT}, and Emma climb out of {CAR} and hug while Bailey jumps happily.', 'Emma hugs HERO, Bailey jumps around them, everyone laughs.'),
        ('', 'A winners stage with three plain steps (gold in the middle and highest, silver and bronze), no numbers or writing on the steps, decorated with gold stars and bunches of balloons, sunny. No people.', 'Balloons bob gently in the breeze around the winners stage.'),
        ('H', f'HERO, {RACESUIT}, stands on the top step of the winners stage (plain gold step, no numbers), waving both arms.', 'HERO waves and grins, balloons bob behind.'),
        ('HE', f'Emma hangs a shiny gold medal on a ribbon around HERO\'s neck on the top step of the winners stage (plain gold step, no numbers), HERO {RACESUIT}.', 'Emma gently places the medal, HERO looks down at it and beams.'),
        ('HEB', f'HERO ({RACESUIT}) holds up a shiny gold medal on the top step of the winners stage (plain gold step, no numbers) while colorful balloons float up and confetti falls everywhere, Emma and Bailey cheering below.', 'Confetti rains down, balloons float up, HERO lifts the medal high, Emma and Bailey cheer.'),
        ('HEB', f'HERO ({RACESUIT}), Emma and Bailey stand beside {CAR} at sunset, the gold medal shining, turning to wave at the camera.', 'They wave goodbye, the medal glints, the sun sets behind the track.'),
    ])

LAYOUT = [(0, 6), (6, 12), (12, 18), (18, 24), (24, 30)]  # opener + 4 story parts (scene index ranges)
assert all(len(v['scenes']) == 30 and len(v['lines']) == 9 for v in S.values())
