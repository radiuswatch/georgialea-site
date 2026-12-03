# Cat Lovers coloring books: metadata used by build.py (interiors, covers, store files, KDP listing sheets).
# Same pipeline as ../doglovers (prep.py -> build.py -> render.cjs -> store.py). Art indexes: 101-140, 201-240, covers 601-602.
BOOKS = [
 dict(n=1, id='catlovers1', slug='kitten-playtime', title='Kitten Playtime',
  sub='Big & Simple Cat Coloring Book for Kids Ages 4-8',
  long_sub='Big & Simple Cat Coloring Book for Kids Ages 4-8: 40 Cute Kitten Pages with Thick Lines',
  font='Baloo 2', fw=800, bg='#ffd9ea', ink='#6b1d52', accent='#ff4f9a', badge='#7b61ff',
  tag='40 cute kittens · big, easy shapes',
  desc=("Forty happy kittens for little hands. Big shapes and extra-thick lines make Kitten Playtime perfect for "
        "kids ages 4 to 8: kittens with balls of yarn, in boxes and teacups, at the beach, in space, at a birthday party, "
        "baking cookies, riding bikes and dressing up as pirates, firefighters, chefs and superheroes."),
  bullets=['40 cute kitten pages for ages 4-8', 'Extra-thick lines and big, easy shapes',
           'One picture per page, blank backs so markers do not bleed', 'Great with crayons, markers or pencils',
           'Large 8.5 x 11 in pages'],
  keywords=['cat coloring book for kids ages 4-8', 'kitten coloring book for kids', 'easy coloring book for toddlers',
            'cute animal coloring book kids', 'coloring books for kids ages 2-4', 'cat gifts for girls and boys', 'big simple coloring book'],
  cats=["Children's Books > Activities, Crafts & Games > Coloring Books", "Children's Books > Animals > Cats"]),
 dict(n=2, id='catlovers2', slug='cat-breed-mandalas', title='Cat Breed Mandalas',
  sub='Stress-Relief Coloring Book for Adults',
  long_sub='Stress-Relief Coloring Book for Adults: 40 Popular Cat Breeds in Beautiful Mandala Patterns',
  font='Cinzel', fw=700, bg='#2a0d2e', ink='#f3d27a', accent='#e7b84a', badge='#1f8a8a',
  tag='40 breeds · intricate mandala patterns',
  desc=("Forty beloved cat breeds, each drawn as a detailed portrait woven with mandala, paisley and floral patterns. "
        "From the Maine Coon, Persian and Siamese to the Bengal, Sphynx, Ragdoll and Scottish Fold, every page is a "
        "calming, absorbing project for experienced colorists."),
  bullets=['40 cat breeds, from Maine Coon to Sphynx', 'Detailed mandala and zentangle patterns',
           'One design per page, blank backs so markers do not bleed', 'For adults who love detail',
           'Large 8.5 x 11 in pages'],
  keywords=['cat mandala coloring book for adults', 'cat breeds coloring book', 'stress relief coloring book animals',
            'intricate coloring book cats', 'zentangle cat coloring', 'mandala coloring book adults', 'gift for cat lovers'],
  cats=['Crafts, Hobbies & Home > Coloring Books for Grown-Ups > Mandalas & Patterns', 'Crafts, Hobbies & Home > Coloring Books for Grown-Ups > Animals']),
]
PRICE = '$9.99'
PEN = 'Cat Lovers'
STORE = 'https://appplanetusa.com/catlovers/store/'
