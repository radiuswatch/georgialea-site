# "The Lost Baby Dinosaur" (Joseph, 2026-12-19: "an adventure with dinosaurs, they help the baby get back to its mom").
# 54 scenes x 5 s = 4:30 of animation; with title, narration beds, end card and credits the movie runs about 5 minutes.
# Each entry: (keyframe prompt, motion prompt). Prefix the keyframe prompt with STYLE[order.style] and put the hero's
# description (from the child's photo and order: boy/girl, outfit) in place of HERO. Pass the child's photo, the Emma and
# Bailey hero art and the Pip reference (cards: tools/movie/README, Higgsfield job 87331e51-25d2-45df-a95b-17262eb6d153)
# as image references.
#
# Story: Pip, a baby long-necked dinosaur, falls asleep in a hollow log that floats down the river into Berry Woods.
# The hero, Emma and Bailey find Pip, and the Magic Book shows them Dino Valley. They follow the river, cross a wobbly log
# bridge, climb past a sleepy grumpy-looking (but kind) triceratops, hear Mom's call, and bring Pip home at sunset.
STYLE = {
  "cartoon": ("Classic 3D animated family-movie still, vertical 9:16 frame, warm saturated colors, soft cinematic light. "
              "Characters exactly as in the references: HERO, the girl Emma (navy cardigan, white top, green plaid skirt, "
              "white knee socks, black shoes, braids with yellow hair ties), Bailey (fluffy white and chestnut Cavapoo puppy, "
              "red collar) and Pip (adorable baby long-necked dinosaur, mint-green skin, pale yellow belly, little teal spots "
              "on its back, huge brown eyes). No text, no letters, no logos anywhere. Scene: "),
  "real": ("Photorealistic live-action movie still from a big-budget family adventure film, vertical 9:16 frame, 35mm "
           "cinema camera, natural lighting, cinematic color grade, real human skin texture. HERO as a real child; Emma a "
           "real girl (navy cardigan, white top, green plaid skirt, white knee socks, black shoes, braids with yellow hair "
           "ties); Bailey a real Cavalier-type puppy (white and chestnut, red collar); Pip a REAL living baby sauropod as in "
           "a dinosaur nature documentary (natural reptile anatomy, long snout with nostrils, small realistic eyes with wet "
           "reflections, no cartoon eyes or smile, bumpy pebbled scaly skin, muted sage-green with a pale cream throat and "
           "olive-teal mottled spots on its back), still gentle and baby-proportioned. No text, no letters, no logos "
           "anywhere. Scene: "),
}
# Real-style Pip reference (Joseph, 2026-12-19: "Can pip appear more real"): Higgsfield job 15e516a9-811d-4134-9676-da4a969a41f0.
# Real-style motion prompts: add "locked-off static camera, keep the whole scene in frame" where Pip is at the edge.
# The cartoon emotions in the scene list ("Pip smiles", "lip wobbles") become animal behavior in Real: ears/eyes, head
# tilt, soft calls, nuzzling.
S = [
 # opener (theme song)
 ("Sunrise over Berry Woods: a sparkling river winding between berry bushes and tall trees, misty golden light. No characters.", "Slow aerial glide along the river as the sun rises, birds fly past, water glitters."),
 ("Emma runs along the riverbank with Bailey bounding beside her, morning light.", "Emma runs laughing, Bailey bounds after her, camera tracks with them."),
 ("HERO runs down a grassy hill toward the river, waving both arms, big smile.", "HERO runs downhill waving excitedly, camera pulls back."),
 ("HERO, Emma and Bailey skip stones on the calm river, rings spreading on the water.", "A stone skips across the water three times, the kids cheer, Bailey barks."),
 ("HERO, Emma and Bailey jump together on a riverside rock, sun bursting behind them.", "All three leap joyfully in slow motion, sunbeams flare, water sparkles."),
 # act 1: finding Pip
 ("A big hollow log drifts gently down the river and bumps against the bank near the kids.", "The log floats slowly and bumps the bank with a soft thud, ripples spread."),
 ("Bailey sniffs the end of the hollow log curiously, ears perked, tail wagging.", "Bailey sniffs closer and closer, then jumps back startled as something moves inside."),
 ("HERO and Emma crouch and peek into the dark hollow log; two huge sparkly eyes blink inside.", "The kids lean in slowly; two big eyes blink in the dark; the kids gasp."),
 ("Pip the baby dinosaur pokes its little head out of the log, blinking sleepily.", "Pip slowly pokes its head out, yawns a tiny yawn, and blinks at the kids."),
 ("Close-up: Emma's face full of wonder, hands over her mouth.", "Emma gasps, eyes wide, then breaks into a delighted smile."),
 ("Pip waddles out of the log and sniffs HERO's outstretched hand.", "Pip waddles out on chubby legs, sniffs the hand, then nuzzles it happily."),
 ("Bailey and Pip touch noses, both tails wagging.", "Bailey and Pip sniff each other, touch noses, and both wag their tails."),
 ("Pip looks around the unfamiliar woods and lets out a sad little call, eyes teary.", "Pip looks left and right, its lip wobbles, and it gives a small sad call."),
 ("HERO kneels and gently pats Pip's head to comfort it.", "HERO softly pats Pip; Pip leans into the hand and calms down."),
 ("Emma pulls the glowing Magic Book from her satchel; golden light spills out.", "Emma opens the book and golden sparkles swirl up around the kids' faces."),
 ("The Magic Book's page shows a painted valley with volcano-shaped hills, ferns and a big mother dinosaur.", "The painted picture comes alive: the mother dinosaur raises its head and calls."),
 ("HERO points at the river flowing toward distant green hills; Emma nods determined.", "HERO points far away, Emma nods, Bailey barks, Pip squeaks happily."),
 # act 2: the journey
 ("The group walks along the riverbank: HERO, Emma, Bailey and Pip waddling behind in a line.", "They march along the bank, Pip hurries on chubby legs to keep up."),
 ("Pip stops to munch a big fern leaf, cheeks puffed out.", "Pip chomps the fern happily, cheeks bulging; the kids laugh."),
 ("Giant ferns and huge prehistoric flowers appear; the woods change into a jungle.", "The kids push through giant ferns, revealing a lush glowing jungle."),
 ("A huge dragonfly as big as a bird hovers in front of Bailey's nose.", "The dragonfly zips around; Bailey spins in circles trying to follow it."),
 ("Giant three-toed dinosaur footprints in the mud; HERO kneels and puts a hand inside one.", "HERO's hand looks tiny inside the footprint; Emma's jaw drops."),
 ("Pip sniffs the footprints and squeaks excitedly, tail wagging fast.", "Pip sniffs the prints, perks up and hops with excitement."),
 ("The river becomes fast with foaming white water; a wobbly fallen log forms a bridge.", "The water rushes below, the log bridge creaks and sways a little."),
 ("Emma steps onto the log bridge holding her arms out for balance.", "Emma balances carefully, arms out, wobbling then steadying."),
 ("HERO carries Pip in both arms across the log bridge, step by careful step.", "HERO crosses carefully, Pip clings on with wide eyes, water rushing below."),
 ("Bailey leaps from the log to the far bank in one brave jump.", "Bailey jumps across in slow motion, ears flying, and lands proudly."),
 ("All four cheer on the far side of the river, arms raised.", "They high-five and cheer, Pip spins happily in a circle."),
 ("A tall gentle long-necked dinosaur's head peeks over the treetops, munching leaves.", "The huge head slowly rises over the trees, chewing calmly; the kids stare up."),
 ("HERO and Emma wave up at the giant dinosaur; it smiles down at them.", "The kids wave; the giant dinosaur blinks slowly and smiles."),
 ("A sleepy triceratops lies across the path, snoring, blocking the way.", "The triceratops snores, its big belly rising and falling, a leaf flutters on its nose."),
 ("Emma whispers a plan to HERO behind a fern; HERO nods and grins.", "Emma whispers, HERO's eyes light up with a nod; Bailey listens with tilted head."),
 ("HERO tickles the triceratops's nose with a long feathery fern.", "The fern tickles, the triceratops wrinkles its nose and gives a giant sneeze."),
 ("The triceratops wakes, sneezes, and laughs, then rolls aside to let them pass.", "The triceratops sneezes, chuckles warmly, and rolls over out of the path."),
 ("The group tiptoes past the friendly triceratops, which waves its tail goodbye.", "They tiptoe past giggling, the triceratops waves its tail like a hand."),
 # act 3: the storm and the call
 ("Dark clouds roll over the jungle, wind bending the ferns.", "Clouds race in, ferns bend in the wind, light dims."),
 ("Rain starts falling; HERO, Emma, Bailey and Pip shelter under a giant leaf like an umbrella.", "Rain patters on the leaf, the friends huddle together, Pip shivers."),
 ("HERO wraps an arm around Pip and Emma tells a story to keep everyone calm.", "Emma talks softly, Pip snuggles closer, Bailey licks Pip's cheek."),
 ("The rain stops, the sun breaks through, and a bright rainbow arches over the valley.", "The clouds part, sunbeams burst through, a rainbow appears; everyone looks up."),
 ("From a hilltop, the kids see Dino Valley: smoking volcano-shaped hills, ferns, a lake and dinosaur families.", "Slow reveal of the valley as the kids step up to the edge, eyes wide."),
 ("Pip stands tall on the hilltop and lets out its biggest call.", "Pip takes a breath, stretches its neck and calls out loudly."),
 ("Far away, a big mother long-necked dinosaur lifts her head from the lake and calls back.", "Mom raises her long neck and answers with a deep, warm call."),
 ("Pip's face lights up with joy, tail wagging wildly.", "Pip hears Mom, its eyes sparkle and it bounces up and down."),
 ("The group runs down the hill toward the valley, Pip in the lead.", "They run downhill laughing, Pip waddling as fast as it can in front."),
 # reunion
 ("Mom dinosaur lowers her long neck toward Pip at the lakeshore.", "Mom slowly lowers her neck all the way down to Pip."),
 ("Pip and Mom nuzzle cheeks tenderly, eyes closed, at the golden lakeshore.", "They nuzzle gently; Mom hums softly; Pip snuggles in."),
 ("HERO and Emma hug each other happily, watching the reunion, Bailey jumping between them.", "The kids hug and laugh, Bailey hops in a happy circle."),
 ("Mom dinosaur bows her head to HERO, who reaches up and touches her nose.", "Mom lowers her head; HERO gently touches her nose and she smiles."),
 ("Mom lets HERO, Emma and Bailey climb up and slide down her long neck like a slide.", "HERO slides down the long neck laughing, arms up; Emma and Bailey follow."),
 ("Pip gives Bailey a big lick; Bailey licks back; everyone laughs.", "Pip licks Bailey's face, Bailey licks back, the kids laugh."),
 # ending
 ("Sunset over Dino Valley with fireflies; HERO, Emma, Bailey, Pip and Mom sit together watching the sky.", "Fireflies drift up, the sky glows orange and pink, Pip curls up against Mom."),
 ("Pip falls asleep curled against Mom; HERO gently puts a fern blanket over Pip.", "HERO tucks the fern over Pip, Pip smiles in its sleep, Mom watches warmly."),
 ("The Magic Book glows; HERO, Emma and Bailey wave goodbye to Pip and Mom.", "Golden sparkles swirl around the kids as they wave; Mom dips her neck in goodbye."),
 ("HERO, Emma and Bailey walk home along the river path at sunset, turning to wave at the camera.", "They walk away, turn and wave goodbye, the sun sets behind them."),
]
