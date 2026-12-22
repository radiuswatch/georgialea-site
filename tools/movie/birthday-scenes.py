# All-new birthday movie plan: 50 scenes (keyframe prompt, motion prompt).
STYLE = ("Classic 3D animated family-movie still, vertical 9:16 frame, warm saturated colors, soft cinematic light. "
         "Characters exactly as in the references: the boy (same face, smile and hairline as the cartoon boy in the red hoodie; "
         "red hoodie, blue jeans, plain red sneakers), the girl Emma (navy cardigan, white top, green plaid skirt, white knee socks, "
         "black shoes, two puffs), and Bailey, a fluffy white curly-coated dog with brown ear patches and a red collar. "
         "No text, no letters, no logos anywhere. Scene: ")
S = [
 # opener (theme song)
 ("Sunrise over Berry Woods: a cozy wooden cabin on a hill, berry bushes, wildflowers, misty golden light. No characters.", "Slow sweeping aerial glide toward the cabin as the sun rises, birds fly past, leaves sway."),
 ("Emma bursts out of the cabin's front door with Bailey bounding beside her, morning light.", "Emma runs out laughing and Bailey bounds after her, camera tracks with them."),
 ("Bailey bounces through berry bushes chasing a blue butterfly, berries everywhere.", "Bailey leaps playfully after the butterfly, ears flopping, tail wagging."),
 ("The boy runs down a grassy hill waving both arms, big smile, toward the camera.", "The boy runs downhill waving excitedly, hair bouncing, camera pulls back."),
 ("The boy, Emma and Bailey spin in a circle holding hands in a flower meadow.", "They spin around laughing, Bailey hopping in the middle, petals swirl up."),
 ("The boy, Emma and Bailey jump high in the air together on a hilltop, sun bursting behind.", "All three leap joyfully in slow motion, sunbeams flare, flower petals burst around them."),
 # act 1
 ("Cozy cabin kitchen in the morning; Emma stands on tiptoe looking at a wall calendar with a red paw print drawn on one day.", "Emma gasps happily and points at the paw print, then clasps her hands with excitement."),
 ("Bailey sleeping curled up in a basket with a blanket; Emma tiptoes past with a finger to her lips.", "Bailey snores softly, ears twitching; Emma tiptoes carefully, finger on lips."),
 ("At the cabin door, Emma whispers a secret into the boy's ear; he grins wide.", "Emma cups her hand and whispers; the boy's eyes go wide and he grins and nods."),
 ("Bailey wakes up in the basket and stretches with a huge yawn.", "Bailey stretches front legs, yawns enormously, then shakes its fluffy coat."),
 ("Bailey jumps up and licks the boy's face in the cabin doorway; he laughs.", "Bailey jumps up happily and licks the boy's cheek, he laughs and hugs the dog."),
 ("Emma places a little striped party hat on Bailey's head in the kitchen.", "Emma gently sets the party hat on Bailey, Bailey tilts its head proudly, tail wagging."),
 ("The boy and Emma high-five in front of the cabin, Bailey barking happily.", "They jump and high-five, Bailey hops in a circle with excitement."),
 # act 2
 ("Sunny berry patch; the boy stretches up on tiptoes to reach a giant shiny strawberry on a tall bush.", "The boy stretches, wobbles, then plucks the giant strawberry and holds it up proudly."),
 ("Emma fills a wicker basket with blueberries; Bailey sniffs the basket curiously.", "Emma drops blueberries into the basket, Bailey sniffs closer and closer."),
 ("Bailey sneakily eats a berry, purple juice on its nose; the boy and Emma laugh.", "Bailey chomps the berry and licks its purple nose; the kids burst out laughing."),
 ("Cabin kitchen: Emma cracks an egg into a big bowl while the boy stirs batter with a wooden spoon.", "Emma cracks the egg, the boy stirs enthusiastically, a little batter splashes."),
 ("A puff of flour covers the boy's face in the kitchen; Emma giggles.", "A flour cloud puffs up, the boy blinks with a white face, both laugh hard."),
 ("The boy and Emma crouch and peek through the glowing oven window at a rising cake.", "The cake rises inside the warm oven, the kids' faces glow with excitement."),
 ("The boy places fresh berries on top of a big white frosted cake on the kitchen table.", "He carefully places berries one by one; Emma swirls frosting with a spatula."),
 ("Bailey on its hind legs sneaks a lick of frosting from the mixing bowl on a chair.", "Bailey licks the frosting bowl, then freezes guiltily with frosting on its nose."),
 ("Outside, the boy blows up a big red balloon, cheeks puffed out.", "The boy puffs his cheeks and the balloon grows bigger and bigger."),
 ("The red balloon slips away and floats up; the boy reaches after it, surprised.", "The balloon zips away into the sky, the boy gasps and starts to run after it."),
 ("The boy leaps high and catches the balloon string; Bailey cheers below.", "The boy jumps and grabs the string mid-air, lands smiling, Bailey barks happily."),
 ("Friendly squirrels and rabbits help Emma hang colorful bunting between trees.", "Squirrels scamper along branches carrying the bunting, Emma ties the ends, bunting sways."),
 ("The boy and Emma spread a red checkered tablecloth over a picnic table in the garden.", "They flap the tablecloth up and it floats down gently onto the table."),
 ("The boy and Emma wrap a present in shiny paper at the table while Bailey tries to peek over the edge.", "They fold the paper and tie a bow, Bailey pokes its nose up, Emma gently nudges it back, they laugh."),
 # act 3
 ("A dark gray cloud rolls over the decorated garden party, wind picking up.", "The dark cloud rolls in fast, shadows sweep across the garden, leaves blow."),
 ("Strong wind makes the bunting flap and napkins fly; Bailey's ears blow back.", "Napkins swirl away, the bunting whips, Bailey's ears flap wildly in the wind."),
 ("Raindrops begin to fall; the boy and Emma shield the cake with their arms.", "Rain starts to patter, the kids huddle protectively over the cake."),
 ("The boy has an idea, pointing excitedly at a big patchwork quilt on the cabin porch.", "The boy's face lights up, he points and dashes toward the quilt."),
 ("The boy and Emma hold a big patchwork quilt up like a tent over the party table; Bailey sits underneath.", "Rain drums on the quilt, the kids hold it high, Bailey stays dry and wags."),
 ("Cozy under the quilt tent, the boy, Emma and Bailey giggle while rain falls around them.", "Raindrops drip off the quilt edges, they giggle together, cozy and dry."),
 ("The rain stops, the sun peeks out, and a huge bright rainbow appears over Berry Woods.", "Clouds part, sunbeams break through and a rainbow fades in across the sky."),
 ("The party table sparkles with raindrops, everything safe; the boy and Emma cheer.", "They lower the quilt and cheer with arms up, drops sparkle in the sunlight."),
 # act 4 party
 ("Forest friends arrive at the party: rabbits, a fawn, birds and a hedgehog carrying tiny presents.", "The animals walk in a happy little parade, birds flutter, the hedgehog waddles."),
 ("Bailey in its party hat greets each forest friend, tail wagging.", "Bailey sniffs noses with a bunny and spins happily, tail wagging fast."),
 ("The boy and Bailey race across the meadow; Bailey is just ahead.", "They race side by side, the boy laughs and lets Bailey win at the end."),
 ("Emma blows giant soap bubbles; Bailey jumps to pop them.", "Shimmering bubbles float, Bailey leaps and pops them with its nose."),
 ("The boy does a silly happy dance at the party while bunnies dance along.", "The boy wiggles and spins, the bunnies hop and copy his moves."),
 ("Emma pushes the boy on a rope tree swing decorated with ribbons and flowers.", "The boy swings high and low laughing, ribbons flutter, Bailey runs back and forth below."),
 ("The boy and Bailey play tug of war with a long party ribbon.", "Bailey tugs and growls playfully, the boy pretends to lose and tumbles onto the grass laughing."),
 ("The boy and Emma carefully carry out the frosted berry cake with glowing candles.", "They walk slowly and proudly, candle flames flicker, animals gather."),
 ("Everyone gathered around the cake table singing happily, Bailey in the middle.", "Everyone sways and sings, mouths open, Bailey's tail wags in rhythm."),
 ("Bailey takes a big breath and blows out the candles on the cake.", "Bailey puffs its cheeks and blows, the flames go out in little wisps of smoke."),
 ("Confetti bursts over the party as everyone cheers.", "Colorful confetti explodes and rains down, everyone throws their arms up."),
 ("Bailey tears open a present and finds a red squeaky ball.", "Bailey pulls the paper off, grabs the ball and squeaks it proudly."),
 ("Emma walks up behind the boy holding a cupcake with a single lit candle.", "Emma tiptoes up with the cupcake, candle flickering, smiling at the camera."),
 ("The boy turns around, surprised and delighted, hands on his cheeks, looking at the cupcake.", "The boy turns, gasps, presses his hands to his cheeks and beams."),
 ("The boy closes his eyes and makes a wish over the cupcake candle.", "He closes his eyes, smiles, then blows out the candle; Bailey jumps into his arms."),
 # ending
 ("Sunset on a hilltop with fireflies; the boy, Emma and Bailey sit together watching the sky.", "Fireflies drift up, the sky glows orange and pink, Bailey rests its head on the boy's lap."),
 ("A big group hug: the boy and Emma hug with Bailey squeezed happily in the middle.", "They hug tight, Bailey licks both faces, everyone laughs."),
 ("Night in the cozy cabin: Bailey curled up asleep in its basket still wearing the party hat, the boy tucks a blanket over it.", "The boy gently tucks the blanket, Bailey sighs and smiles in its sleep, a night light glows."),
 ("The boy, Emma and Bailey walk home along a path toward the cabin at sunset, turning to wave.", "They walk away, then turn and wave goodbye to the camera, the sun sets behind them."),
]
