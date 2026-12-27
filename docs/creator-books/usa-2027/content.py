# USA 2027 coloring book series (Joseph 2026-12-27: "let's add a series of the USA 2027 coloring books to add to the store",
# "go 2400"). Four books starring Emma & Bailey, Dog Lovers store, $3.69 each, KDP files the same day.
# python3 content.py -> books/<slug>.json  (n, title, caption, scene). Dates checked with Python (calendar rules, Easter
# algorithm, convertdate for Hanukkah, lunardate for Lunar New Year, ephem for the first days of the seasons).
import json, os

PROMPT = ("Black and white coloring book page for kids: clean bold uniform black outlines on pure white, no shading, no gray, "
          "no color, no fill, no hatching, large simple shapes kids can color, white margin around the scene. "
          "The little girl Emma and her small fluffy dog Bailey, drawn as simple line art, {scene} "
          "Any other people are friendly simple cartoon kids or grown-ups, never real or famous people. "
          "Joyful, kind, kid-friendly. No text, no letters, no words, no numbers, no logos, no brand names.")
COVER = ("Bright, cheerful full-color children's coloring book cover illustration, soft clean cartoon style. The little girl "
         "Emma and her small fluffy dog Bailey {scene} Leave the top third of the picture as open sky for a title. "
         "No text, no letters, no words, no numbers, no logos.")

BOOKS = {}

# ---------------------------------------------------------------- 1. 50 States Road Trip (50 pages)
S = [
 ("Alabama", "Montgomery", "the Yellowhammer State", "Huntsville is nicknamed Rocket City because it helped build the rockets that took astronauts to the Moon.", "stand next to a giant Moon rocket lying on its side at a space museum, smiling up at it."),
 ("Alaska", "Juneau", "the Last Frontier", "Alaska is the biggest state, and its mountain Denali is the tallest in North America.", "watch a moose by a snowy lake with tall mountains and swirling northern lights in the night sky."),
 ("Arizona", "Phoenix", "the Grand Canyon State", "The tall saguaro cactus grows in the wild only in the Sonoran Desert.", "walk in the desert past giant saguaro cactuses while a roadrunner zooms by and the sun sets over red rocks."),
 ("Arkansas", "Little Rock", "the Natural State", "At Crater of Diamonds State Park, visitors can dig for real diamonds and keep what they find.", "dig in a big dirt field with small shovels and a bucket, Emma holding up a sparkly little gem."),
 ("California", "Sacramento", "the Golden State", "California's coast redwoods are the tallest trees on Earth.", "stand at the bottom of giant redwood trees that reach up to the sky, looking up in wonder, ferns around them."),
 ("Colorado", "Denver", "the Centennial State", "Denver is called the Mile High City because it sits one mile above sea level.", "ride a sled down a snowy hill with the tall Rocky Mountains and pine trees behind them."),
 ("Connecticut", "Hartford", "the Constitution State", "Connecticut's state animal is the sperm whale, a giant that lives in the ocean.", "wave from a small sailboat at a friendly whale splashing its tail near a lighthouse."),
 ("Delaware", "Dover", "the First State", "On December 7, 1787, Delaware became the first state to approve the U.S. Constitution.", "stand on a sandy beach boardwalk, Emma holding a big rolled paper scroll, gulls flying overhead."),
 ("Florida", "Tallahassee", "the Sunshine State", "Gentle manatees swim in Florida's warm springs, and rockets launch from its coast.", "watch a gentle manatee swimming in clear water while a rocket lifts off far away in the sky."),
 ("Georgia", "Atlanta", "the Peach State", "Georgia is famous for its sweet, juicy peaches.", "pick big round peaches in a peach orchard, Emma holding a basket full of peaches."),
 ("Hawaii", "Honolulu", "the Aloha State", "Hawaii is the only state made up entirely of islands, and they were formed by volcanoes.", "play on a sandy beach with palm trees, a sea turtle on the sand and a volcano mountain in the distance."),
 ("Idaho", "Boise", "the Gem State", "Idaho grows more potatoes than any other state.", "dig up big potatoes in a farm field with mountains behind them, Bailey sniffing a potato."),
 ("Illinois", "Springfield", "the Prairie State", "Abraham Lincoln lived in Springfield before he became president.", "have a picnic by a big lake with tall city skyscrapers behind them and sailboats on the water."),
 ("Indiana", "Indianapolis", "the Hoosier State", "A famous 500-mile car race is held in Indianapolis every May.", "cheer at a race track as simple plain race cars zoom past, Emma waving a checkered flag."),
 ("Iowa", "Des Moines", "the Hawkeye State", "Iowa is one of the top corn-growing states in the country.", "walk between rows of tall corn stalks next to a big red barn and a tractor."),
 ("Kansas", "Topeka", "the Sunflower State", "The sunflower is the state flower, and Kansas grows a lot of wheat too.", "play in a field of giant sunflowers taller than Emma, with wheat fields behind them."),
 ("Kentucky", "Frankfort", "the Bluegrass State", "Kentucky is famous for its horse farms and a big horse race held every May.", "lean on a wooden fence while a mother horse and her foal graze in a green meadow."),
 ("Louisiana", "Baton Rouge", "the Pelican State", "The brown pelican is the state bird, and jazz music was born in New Orleans.", "listen to a cartoon jazz band playing a trumpet and drum at a street parade while a pelican watches."),
 ("Maine", "Augusta", "the Pine Tree State", "Maine catches more lobsters than any other state.", "wave from a small fishing boat with lobster traps on deck, pine trees and a rocky shore behind them."),
 ("Maryland", "Annapolis", "the Old Line State", "Maryland is famous for the blue crabs caught in the Chesapeake Bay.", "sit on a wooden dock watching a little crab walk sideways, sailboats on the bay."),
 ("Massachusetts", "Boston", "the Bay State", "Boston Common, started in 1634, is the oldest city park in the United States.", "ride a swan-shaped paddle boat on a pond in a city park with tall trees and ducks."),
 ("Michigan", "Lansing", "the Great Lakes State", "Michigan touches four of the five Great Lakes.", "build a sandcastle on a lake beach with a lighthouse and big waves behind them."),
 ("Minnesota", "Saint Paul", "the Land of 10,000 Lakes", "Minnesota really has more than 10,000 lakes!", "paddle a canoe on a calm lake surrounded by pine trees, a loon bird swimming nearby."),
 ("Mississippi", "Jackson", "the Magnolia State", "Mississippi is named after the Mississippi River, one of the longest rivers in North America.", "wave from the deck of a paddle-wheel riverboat on a wide river, magnolia flowers on the shore."),
 ("Missouri", "Jefferson City", "the Show-Me State", "Missouri is called the Cave State because it has more than 7,000 caves.", "explore a big cave with a flashlight, pointy rock formations hanging from the ceiling."),
 ("Montana", "Helena", "the Treasure State", "Montana is nicknamed Big Sky Country for its wide open skies.", "watch a herd of bison on a grassy plain under a huge sky with big puffy clouds and mountains."),
 ("Nebraska", "Lincoln", "the Cornhusker State", "Every spring, hundreds of thousands of sandhill cranes stop along Nebraska's Platte River.", "watch tall sandhill cranes landing in a shallow river at sunrise, Emma holding binoculars."),
 ("Nevada", "Carson City", "the Silver State", "Nevada got its nickname from the silver found there long ago.", "look at shiny rocks in an old mining cart on tracks in the desert, mountains behind them."),
 ("New Hampshire", "Concord", "the Granite State", "Mount Washington, New Hampshire's tallest mountain, is famous for very strong winds.", "walk through a covered wooden bridge over a stream, trees full of autumn leaves around them."),
 ("New Jersey", "Trenton", "the Garden State", "Highbush blueberries were first grown as a farm crop in New Jersey.", "pick blueberries from bushes, Emma's bucket full and Bailey with a berry on his nose."),
 ("New Mexico", "Santa Fe", "the Land of Enchantment", "Santa Fe, founded in 1610, is the oldest state capital in the United States.", "watch many big hot air balloons rising over the desert and mountains at sunrise."),
 ("New York", "Albany", "the Empire State", "New York City is the biggest city in the United States.", "stand at a railing in front of a huge waterfall with mist and a rainbow, a small tour boat below."),
 ("North Carolina", "Raleigh", "the Tar Heel State", "In 1903, the first powered airplane flight took place near Kitty Hawk.", "watch an old-fashioned wooden airplane with two wings fly low over sand dunes by the ocean."),
 ("North Dakota", "Bismarck", "the Peace Garden State", "North Dakota grows more sunflowers than any other state.", "ride in a farm wagon past rows of sunflowers, a tall grain elevator in the distance."),
 ("Ohio", "Columbus", "the Buckeye State", "Ohio is named for the buckeye tree, whose shiny nuts look like a deer's eye.", "collect shiny round buckeye nuts under a big leafy tree, a little deer peeking out."),
 ("Oklahoma", "Oklahoma City", "the Sooner State", "Oklahoma's official state meal includes fried okra, cornbread and pecan pie.", "have a picnic on the prairie with cornbread and a pie on a blanket, wildflowers and wind turbines behind them."),
 ("Oregon", "Salem", "the Beaver State", "Multnomah Falls is Oregon's tallest waterfall, 620 feet high.", "stand on a stone footbridge in front of a very tall waterfall in a green forest, a beaver on a log."),
 ("Pennsylvania", "Harrisburg", "the Keystone State", "The first zoo in the United States opened in Philadelphia in 1874.", "visit a zoo and wave at a tall giraffe and a friendly elephant."),
 ("Rhode Island", "Providence", "the Ocean State", "Rhode Island is the smallest state, but it has about 400 miles of coastline.", "watch colorful sailboats in a harbor from a sandy beach, a lighthouse on the rocks."),
 ("South Carolina", "Columbia", "the Palmetto State", "The palmetto tree is on South Carolina's state flag.", "watch baby sea turtles crawl toward the ocean on a beach with palmetto trees."),
 ("South Dakota", "Pierre", "the Mount Rushmore State", "Mount Rushmore, with four presidents carved in stone, is in South Dakota's Black Hills.", "watch prairie dogs pop out of their holes on a grassy hill, pine-covered hills behind them."),
 ("Tennessee", "Nashville", "the Volunteer State", "Nashville is called Music City because so much music is made there.", "play a guitar and a little drum on a porch, music notes floating in the air, mountains behind them."),
 ("Texas", "Austin", "the Lone Star State", "Texas is the second-largest state, after Alaska.", "stand by a wooden ranch fence with a friendly longhorn cow, cactus and a windmill behind them."),
 ("Utah", "Salt Lake City", "the Beehive State", "The Great Salt Lake is saltier than the ocean.", "float on their backs in a calm lake, smiling, with mountains behind them and bees by flowers on the shore."),
 ("Vermont", "Montpelier", "the Green Mountain State", "Vermont makes more maple syrup than any other state.", "collect sap in buckets hanging on maple trees in a snowy forest, a stack of pancakes on a tray."),
 ("Virginia", "Richmond", "the Old Dominion", "Jamestown, started in 1607, was the first permanent English settlement in America.", "look at an old wooden sailing ship with tall sails docked at a river shore."),
 ("Washington", "Olympia", "the Evergreen State", "Washington grows more apples than any other state.", "pick big apples in an orchard with a snow-capped volcano mountain in the distance."),
 ("West Virginia", "Charleston", "the Mountain State", "The New River Gorge Bridge is one of the longest steel arch bridges in the world.", "stand on a mountain lookout above a river gorge with a long arched bridge across it."),
 ("Wisconsin", "Madison", "the Badger State", "Wisconsin is called America's Dairyland and is famous for its cheese.", "pet a friendly cow on a dairy farm, a wedge of cheese on a picnic table, a barn behind them."),
 ("Wyoming", "Cheyenne", "the Equality State", "In 1869, Wyoming became the first place in the U.S. to give women the right to vote.", "ride a gentle horse on a wide open plain with mountains behind them and a cowboy hat on Emma."),
]
BOOKS['states'] = {
 'title': "Emma & Bailey's USA 2027", 'sub': '50 States Road Trip', 'short': '50 States Road Trip',
 'cover': "ride in a little red convertible car with a road map, driving on a winding road past mountains, a lighthouse, a cactus and a big red barn, an American flag waving.",
 'end': ('My Favorite State', 'Draw the state you would most like to visit with Emma and Bailey!'),
 'pages': [{'n': i + 1, 'title': s, 'caption': f'Capital: {c}. Nickname: {nk[0].upper() + nk[1:]}. {fact}', 'scene': sc} for i, (s, c, nk, fact, sc) in enumerate(S)],
}

# ---------------------------------------------------------------- 2. Holidays & Celebrations 2027 (30 pages)
H = [
 ("New Year's Day", "Friday, January 1, 2027. A brand-new year begins! What will you wish for in 2027?", "wear party hats and throw confetti in the morning snow, with a banner-free garland of stars."),
 ("Martin Luther King Jr. Day", "Monday, January 18. We remember Dr. King's dream of fairness and kindness for everyone, often with a day of helping others.", "help other kids plant flowers and pick up litter in a park, everyone smiling and holding hands."),
 ("Groundhog Day", "Tuesday, February 2. If the groundhog sees its shadow, legend says six more weeks of winter!", "kneel in the snow watching a groundhog pop out of its hole and look at its shadow."),
 ("Lunar New Year", "Saturday, February 6. Families welcome the Year of the Goat with lanterns, parades and good wishes.", "watch a long cartoon dragon dance in a parade, paper lanterns hanging above, a little goat friend nearby."),
 ("Valentine's Day", "Sunday, February 14. A day to share hearts and kind words with the people you love.", "make heart-shaped cards at a table covered with paper hearts, Bailey with a heart on his collar."),
 ("Presidents' Day", "Monday, February 15. We honor the presidents of the United States, starting with George Washington.", "wear paper hats and wave small flags, with a cherry tree and a tall stone monument behind them."),
 ("St. Patrick's Day", "Wednesday, March 17. Wear green and look for lucky four-leaf clovers!", "search a field of shamrocks with a magnifying glass, a rainbow ending at a little pot of gold."),
 ("First Day of Spring", "Saturday, March 20. Flowers bloom, birds sing and the days grow longer.", "pick tulips in a garden while baby birds chirp in a nest and butterflies flutter around."),
 ("Easter", "Sunday, March 28. A spring holiday with egg hunts, baskets and new beginnings.", "hunt for decorated eggs in the grass, Emma carrying a basket and a bunny hopping by."),
 ("Earth Day", "Thursday, April 22. We take care of our planet by cleaning up, recycling and saving energy.", "clean up a beach with a recycling bin, a big smiling Earth globe balloon floating above."),
 ("Arbor Day", "Friday, April 30. A special day for planting trees.", "plant a little tree with a shovel and a watering can, birds watching from a big old tree."),
 ("Mother's Day", "Sunday, May 9. A day to say thank you to moms and the special women who care for us.", "give a bunch of flowers and a homemade card to a smiling cartoon mom on a porch."),
 ("Memorial Day", "Monday, May 31. We remember the brave service members who gave their lives for our country.", "stand quietly by a row of small flags on a green hill, Emma holding a flag over her heart."),
 ("Flag Day", "Monday, June 14. We celebrate the American flag, adopted on June 14, 1777.", "help raise a flag up a flagpole in front of a little schoolhouse, stars and stripes waving."),
 ("Juneteenth", "Saturday, June 19. A celebration of freedom and the end of slavery in the United States.", "enjoy a big outdoor family picnic and cookout with music, kites flying above."),
 ("Father's Day", "Sunday, June 20. A day to say thank you to dads and the special men who care for us.", "go fishing on a dock with a smiling cartoon dad, a big fish jumping out of the lake."),
 ("First Day of Summer", "Monday, June 21. The longest day of the year: time for sunshine and fun!", "splash in the ocean waves at the beach with a beach ball, a sun with sunglasses above."),
 ("Independence Day", "Sunday, July 4. Happy 251st birthday, United States of America!", "watch big fireworks in the night sky from a picnic blanket, Emma holding a sparkler and a flag."),
 ("National Ice Cream Day", "Sunday, July 18. The perfect day for a cool, sweet treat!", "share giant ice cream cones at an ice cream cart, Bailey licking a little dog-sized cone."),
 ("National Dog Day", "Thursday, August 26. A day to celebrate dogs, just like Bailey!", "celebrate Bailey with a doggy birthday-style party, a bone-shaped cake and other happy puppies."),
 ("Labor Day", "Monday, September 6. We honor the hard work of America's workers.", "wave at a parade of friendly cartoon workers: a firefighter, a nurse, a farmer and a builder."),
 ("Grandparents Day", "Sunday, September 12. A day to hug and thank our grandparents.", "bake cookies in a cozy kitchen with a smiling cartoon grandma and grandpa."),
 ("First Day of Fall", "Thursday, September 23. Leaves change colors and it is time for apples and pumpkins.", "jump into a big pile of autumn leaves, a basket of apples and pumpkins nearby."),
 ("Halloween", "Sunday, October 31. Costumes, jack-o'-lanterns and trick-or-treating!", "go trick-or-treating, Emma dressed as a friendly witch and Bailey as a pumpkin, jack-o'-lanterns on the steps."),
 ("Veterans Day", "Thursday, November 11. We thank all the men and women who served in the U.S. military.", "hand a thank-you card to a smiling cartoon veteran wearing a cap, a flag waving behind them."),
 ("Thanksgiving", "Thursday, November 25. A day to share a meal and give thanks.", "sit at a family dinner table with a turkey, pies and corn, everyone holding hands to give thanks."),
 ("Hanukkah", "Begins at sundown on Friday, December 24. Eight nights of lights, latkes and spinning the dreidel.", "watch candles glowing on a menorah by a window, spinning a dreidel on the table with a plate of latkes."),
 ("Christmas", "Saturday, December 25. Twinkling trees, presents and time with family.", "open presents under a decorated Christmas tree, Bailey wearing a little Santa hat."),
 ("Kwanzaa", "Sunday, December 26, to Saturday, January 1. Seven days celebrating family, community and culture.", "light candles on a kinara on a table with fruit and corn, with a happy cartoon family."),
 ("New Year's Eve", "Friday, December 31. Five, four, three, two, one... Happy New Year 2028!", "count down at a party with balloons, noisemakers and a big clock about to strike midnight."),
]
BOOKS['holidays'] = {
 'title': "Emma & Bailey's USA 2027", 'sub': 'Holidays & Celebrations', 'short': 'Holidays & Celebrations',
 'cover': "celebrate in front of a happy house with fireworks, a Christmas tree in the window, a pumpkin, Easter eggs, hearts, balloons and an American flag, all together in one joyful scene.",
 'end': ('My Favorite Holiday', 'Draw how you celebrate your favorite holiday!'),
 'pages': [{'n': i + 1, 'title': t, 'caption': c, 'scene': sc} for i, (t, c, sc) in enumerate(H)],
}

# ---------------------------------------------------------------- 3. National Parks (30 pages)
P = [
 ("Yellowstone", "Wyoming, Montana and Idaho", "In 1872, Yellowstone became the first national park in the world. Its geyser Old Faithful erupts many times a day.", "watch a tall geyser shoot water high into the air, a bison standing nearby."),
 ("Grand Canyon", "Arizona", "The Colorado River carved this giant canyon, which is more than a mile deep.", "stand at the rim of a huge layered canyon with a river far below and a condor soaring."),
 ("Yosemite", "California", "Yosemite has giant granite cliffs and some of the tallest waterfalls in North America.", "look up at a huge granite cliff and a tall waterfall from a meadow with a deer."),
 ("Great Smoky Mountains", "Tennessee and North Carolina", "This is the most visited national park in the United States. Misty clouds make the mountains look smoky.", "hike on a forest trail with misty mountains behind them and a black bear cub peeking from a tree."),
 ("Zion", "Utah", "Hikers can walk right through the Virgin River in a narrow canyon called The Narrows.", "wade through a shallow river between very tall canyon walls."),
 ("Rocky Mountain", "Colorado", "Elk roam here, and Trail Ridge Road is one of the highest paved roads in America.", "watch a big elk with antlers in a mountain meadow with snowy peaks behind them."),
 ("Acadia", "Maine", "For part of the year, Cadillac Mountain is one of the first places in the U.S. to see the sunrise.", "watch the sun rise over the ocean from a rocky mountain top, a lighthouse below."),
 ("Everglades", "Florida", "It is the only place in the world where alligators and crocodiles live side by side.", "ride a small boat through tall grass in a swamp, an alligator and a heron nearby."),
 ("Glacier", "Montana", "Mountain goats climb the steep cliffs of this park's jagged mountains.", "watch a mountain goat on a cliff above a clear lake with jagged mountains."),
 ("Grand Teton", "Wyoming", "The jagged Teton Range rises high above lakes and meadows full of wildlife.", "watch a moose wading in a lake with sharp, pointy mountain peaks behind it."),
 ("Olympic", "Washington", "This park has a rainforest, wild ocean beaches and snowy mountains all in one place.", "walk through a mossy rainforest with giant ferns and trees covered in moss."),
 ("Mount Rainier", "Washington", "Mount Rainier is a volcano covered in glaciers, with meadows full of wildflowers.", "walk on a path through a wildflower meadow with a giant snowy volcano mountain behind them."),
 ("Denali", "Alaska", "Denali is the tallest mountain in North America, 20,310 feet high.", "watch a grizzly bear and caribou on the tundra with a giant snowy mountain behind them."),
 ("Joshua Tree", "California", "Two deserts meet here, and the park is named for its spiky Joshua trees.", "explore among funny-shaped spiky Joshua trees and big round boulders under a starry sky."),
 ("Death Valley", "California and Nevada", "This is the hottest, driest and lowest national park in the country.", "look at wavy sand dunes in a desert valley, wearing sun hats and carrying water bottles."),
 ("Sequoia", "California", "The General Sherman Tree here is the largest tree on Earth by volume.", "hug the bottom of a gigantic sequoia tree trunk, looking tiny next to it."),
 ("Bryce Canyon", "Utah", "This park is famous for hoodoos, tall spires of rock shaped by wind, water and ice.", "look out over a canyon full of tall, skinny rock spires from a wooden lookout."),
 ("Arches", "Utah", "There are more than 2,000 natural stone arches in this park.", "stand under a giant natural red rock arch with blue sky through it."),
 ("Crater Lake", "Oregon", "Crater Lake formed inside an old volcano and is the deepest lake in the United States.", "look at a round blue lake inside a volcano crater with a small island in it."),
 ("Mammoth Cave", "Kentucky", "Mammoth Cave is the longest known cave system in the world.", "explore an underground cave with a lantern, big rock columns all around them."),
 ("Carlsbad Caverns", "New Mexico", "On summer evenings, thousands of bats fly out of the cave to find food.", "watch a big swirl of friendly cartoon bats fly out of a cave entrance at sunset."),
 ("Badlands", "South Dakota", "Fossils of ancient animals have been found in these striped rocky hills.", "look at a dinosaur-like fossil in striped rocky hills, a bighorn sheep standing on a ridge."),
 ("Shenandoah", "Virginia", "Skyline Drive winds along the top of the Blue Ridge Mountains.", "sit on a stone wall at a scenic overlook with rolling mountain ridges and a winding road."),
 ("Big Bend", "Texas", "The Rio Grande river makes a big bend here, and the night skies are full of stars.", "stargaze from a tent by a river canyon under a sky full of stars and the Milky Way."),
 ("Hot Springs", "Arkansas", "Water comes out of the ground here at about 143 degrees!", "look at steam rising from warm spring water in a stone pool in the woods."),
 ("White Sands", "New Mexico", "These are the largest gypsum sand dunes in the world, and visitors can sled down them.", "slide down a big white sand dune on a round sled, laughing."),
 ("Great Sand Dunes", "Colorado", "The tallest sand dunes in North America are found here, below snowy mountains.", "climb a tall sand dune with snowy mountains behind them and a creek at the bottom."),
 ("Mesa Verde", "Colorado", "Long ago, Ancestral Puebloan people built homes right into these cliffs.", "look at stone cliff houses built under a big rock overhang in a canyon wall."),
 ("Kenai Fjords", "Alaska", "Glaciers flow down to the sea here, where whales and puffins live.", "watch a whale jump near a glacier from a boat, puffins flying by."),
 ("Indiana Dunes", "Indiana", "This park has sand dunes and beaches along the shore of Lake Michigan.", "run down a sand dune toward a lake beach with beach grass and gentle waves."),
]
BOOKS['parks'] = {
 'title': "Emma & Bailey's USA 2027", 'sub': 'National Parks Adventure', 'short': 'National Parks Adventure',
 'cover': "go hiking with backpacks on a trail with a giant waterfall, tall mountains, pine trees, a geyser, a bison and a bear cub in a beautiful national park.",
 'end': ('My Park Adventure', 'Draw the national park you would like to explore!'),
 'pages': [{'n': i + 1, 'title': t, 'caption': f'{where}. {fact}', 'scene': sc} for i, (t, where, fact, sc) in enumerate(P)],
}

# ---------------------------------------------------------------- 4. American Landmarks (30 pages)
L = [
 ("Statue of Liberty", "New York", "This statue was a gift from France in 1886. It stands 305 feet tall from the ground to the torch.", None),
 ("Golden Gate Bridge", "California", "This famous bridge opened in 1937. Its color is called International Orange.", "look at a big suspension bridge over the bay with fog rolling in and a sailboat below."),
 ("Gateway Arch", "Missouri", "At 630 feet, it is the tallest arch in the world.", "stand in a grassy park in front of a giant shiny steel arch by a river."),
 ("Liberty Bell", "Pennsylvania", "This famous bell with a big crack is a symbol of freedom.", "look at a large old bell with a crack in it, hanging from a wooden beam."),
 ("U.S. Capitol", "Washington, D.C.", "Congress meets here to make the laws of the United States.", "stand on the lawn in front of a big white domed government building with columns."),
 ("The White House", "Washington, D.C.", "Every president since John Adams in 1800 has lived here.", "look through a fence at a big white house with columns, a fountain and a garden in front."),
 ("Washington Monument", "Washington, D.C.", "When it was finished in 1884, it was the tallest building in the world.", "fly a kite on a grassy field near a very tall stone obelisk with flags around its base."),
 ("Brooklyn Bridge", "New York", "This bridge opened in 1883 and was one of the first steel-wire suspension bridges.", "walk on a wooden walkway of an old stone bridge with pointed arches and many cables."),
 ("Hoover Dam", "Nevada and Arizona", "This giant dam holds back the Colorado River and makes electricity.", "look over a railing at a huge curved concrete dam in a rocky canyon with a lake behind it."),
 ("The Alamo", "Texas", "This old Spanish mission in San Antonio is a famous part of Texas history.", "stand in front of an old stone mission church with a curved top and trees around it."),
 ("Independence Hall", "Pennsylvania", "The Declaration of Independence and the Constitution were both signed here.", "stand in front of a red brick building with a tall white clock tower."),
 ("Plymouth Rock", "Massachusetts", "It marks where the Pilgrims are said to have landed in 1620.", "look at a big rock under a stone shelter by the sea, an old sailing ship on the water."),
 ("Cape Hatteras Lighthouse", "North Carolina", "It is the tallest brick lighthouse in the United States.", "stand on a beach by a very tall lighthouse with spiral stripes, waves rolling in."),
 ("Old North Church", "Massachusetts", "In 1775, lanterns hung in its steeple warned that British soldiers were coming.", "look up at a tall white church steeple with two glowing lanterns at night."),
 ("Monticello", "Virginia", "Thomas Jefferson's home is pictured on the back of the nickel.", "walk in a garden toward a brick house with a round dome and white columns."),
 ("Mackinac Bridge", "Michigan", "This bridge, about 5 miles long, connects Michigan's two peninsulas.", "watch a very long suspension bridge over the water from a beach with a ferry boat."),
 ("Devils Tower", "Wyoming", "In 1906, it became the first national monument in the United States.", "look up at a giant flat-topped rock tower with tall columns rising above a pine forest."),
 ("Chimney Rock", "Nebraska", "Pioneers on the Oregon Trail used this tall rock as a landmark.", "look at a tall chimney-shaped rock on the prairie with a covered wagon passing by."),
 ("Four Corners", "Arizona, Colorado, New Mexico and Utah", "It is the only place where four states meet at one point.", "stand with each foot and paw in a different square of a big cross-shaped stone marker in the desert."),
 ("Ellis Island", "New York", "From 1892 to 1954, about 12 million immigrants arrived in America here.", "arrive by ferry at a big brick building with domed towers on an island."),
 ("Fort McHenry", "Maryland", "In 1814, its flag inspired the words of the Star-Spangled Banner.", "look at a giant flag waving over a star-shaped brick fort by the water."),
 ("Smithsonian Castle", "Washington, D.C.", "This red sandstone castle, finished in 1855, was the first Smithsonian building.", "walk in a garden in front of a castle with many towers and pointed roofs."),
 ("Route 66", "From Illinois to California", "This famous old highway ran about 2,400 miles from Chicago to Santa Monica.", "ride in an old-fashioned car on a long desert road past a retro diner and a gas pump."),
 ("Pikes Peak", "Colorado", "The view from the top inspired the song America the Beautiful.", "stand at a mountain top with a view of purple mountains and wide plains, Emma singing."),
 ("Castillo de San Marcos", "Florida", "It is the oldest stone fort in the continental United States.", "walk on top of an old stone fort wall with cannons, looking out at the ocean."),
 ("Taos Pueblo", "New Mexico", "Pueblo people have lived in these adobe homes for more than 1,000 years.", "look at stacked adobe houses with wooden ladders and round outdoor ovens, mountains behind them."),
 ("Portland Head Light", "Maine", "First lit in 1791, it is the oldest lighthouse in Maine.", "sit on rocks by the sea in front of a white lighthouse and a keeper's house."),
 ("Mount Washington Cog Railway", "New Hampshire", "Built in 1869, it was the world's first mountain-climbing cog railway.", "ride a little steam train climbing a steep track up a rocky mountain."),
 ("Corn Palace", "South Dakota", "This building is covered in new pictures made from corn every year.", "stand in front of a fancy building with onion-shaped domes covered in corn patterns."),
 ("Cherry Blossoms", "Washington, D.C.", "Japan gave these cherry trees to the United States as a gift in 1912.", "walk under blooming cherry trees beside a pond with a round domed memorial building across the water."),
]
BOOKS['landmarks'] = {
 'title': "Emma & Bailey's USA 2027", 'sub': 'American Landmarks', 'short': 'American Landmarks',
 'cover': "stand on a hill waving at famous American landmarks all together: a giant green statue holding a torch, a red suspension bridge, a tall steel arch and a big white domed building, with flags and fireworks in the sky.",
 'end': ('My Landmark', 'Draw a famous place you would like to visit!'),
 'pages': [{'n': i + 1, 'title': t, 'caption': f'{where}. {fact}', 'scene': sc} for i, (t, where, fact, sc) in enumerate(L)],
}

if __name__ == '__main__':
    os.makedirs('books', exist_ok=True)
    for slug, b in BOOKS.items():
        for p in b['pages']:
            p['prompt'] = PROMPT.format(scene=p['scene']) if p['scene'] else None
            assert len(p['caption']) < 260, (slug, p['n'], len(p['caption']))
        b['cover_prompt'] = COVER.format(scene=b['cover'])
        json.dump(b, open(f'books/{slug}.json', 'w'), indent=1)
        print(slug, len(b['pages']), 'pages', max(len(p['caption']) for p in b['pages']), 'max caption chars')
