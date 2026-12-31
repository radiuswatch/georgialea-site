#!/usr/bin/env python3
"""Free gift with every movie: a personalized Emma and Bailey coloring book (PDF, US Letter, print at home).

    python3 tools/movie/coloring-book.py NAME OUT.pdf PAGE1.png PAGE2.png ...  [--font LuckiestGuy.ttf]

PAGE*.png are black-and-white line-art pages (2:3 portrait), made per order with gpt_image_2_6 from the child's
order photo plus the Emma and Bailey references, using PAGE_PROMPT below (one scene per page, taken from the
adventure's story). Page 1 is the cover (the child, Emma and Bailey waving). The title is drawn here, not by the
image model, so the child's name is always spelled right.
Cost: 1 credit per page; the book is 20 pages (cover + 19 from PAGES below) = ~20 credits per order (Joseph, 2026-12-19). The finished PDF goes up with
`producer.sh gift KEY coloring OUT.pdf` before `producer.sh deliver`.
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

PAGE_PROMPT = ("Children's coloring book page, clean bold black outlines on pure white, no shading, no gray, no color, "
               "no filled black areas, simple shapes a 5-year-old can color, wide margins, whole scene inside the page. "
               "{scene} The child looks like the child in the photo reference (same face shape, hair style and length), "
               "as a friendly cartoon. Emma (braids with hair ties, cardigan, plaid skirt) and her fluffy Cavapoo puppy "
               "Bailey as in the references. No text, no letters, no border.")

# 19 inside pages per adventure (HERO = the child). The cover is always: HERO, Emma and Bailey waving under a berry tree.
PAGES = {
  'superhero': ["a shooting star lands in the grass while HERO, Emma and Bailey watch", "Bailey sniffs the little glowing star",
    "Emma opens the glowing Magic Book and HERO peeks in", "HERO holds the star as sparkles swirl around", "HERO in a super suit and cape, hands on hips",
    "Bailey proudly wears a tiny cape", "HERO swings between tall trees on a rope of light", "Emma and Bailey cheer and point at the sky",
    "HERO stands on top of the town clock tower", "the wind blows leaves down the town street", "a balloon cart rolls toward the pond",
    "HERO stops the balloon cart at the edge of the pond", "a tiny kitten stuck at the top of a tall tree", "HERO swings up the tall tree",
    "HERO gently holds the kitten", "Emma cuddles the kitten while Bailey sniffs it", "HERO, Emma and Bailey share balloons in the park",
    "the three watch the sunset over the little town", "HERO, Emma and Bailey wave goodbye"],
  'berry-woods': ["HERO meets Emma and Bailey at the edge of Berry Woods", "HERO picks berries into a basket while Bailey sniffs a bush",
    "Emma opens the glowing Magic Book and HERO peeks in", "the three cross a stepping-stone stream", "HERO swings on a vine while Emma cheers",
    "Bailey chases a butterfly and HERO laughs", "they find a giant mushroom house", "a friendly owl points the way from a branch",
    "HERO and Emma climb a little hill holding hands", "a family of bunnies hops out to say hello", "they share a berry picnic on a blanket",
    "HERO builds a tiny leaf boat for the stream", "Bailey rolls in a pile of leaves", "the Magic Book shows a map with a big X",
    "they tiptoe across a log bridge", "HERO finds a sparkly treasure chest of berries", "fireflies light up as the sun goes down",
    "the three hug in front of a big round sunset", "HERO and Emma wave goodbye to Berry Woods"],
  'race': ["a winding race track through the trees with checkered flags", "Emma and Bailey look through the fence at the race track",
    "Emma opens the glowing Magic Book and HERO peeks in", "HERO in a racing suit and helmet gives a thumbs up", "a shiny race car on the starting line",
    "Bailey wears tiny racing goggles", "HERO sits in the race car with Bailey as co-pilot", "the race start lights turn green",
    "Emma waves the green flag", "HERO zooms around a bend in the race car", "the race car goes up and around a giant loop",
    "Emma cheers in the grandstand with balloons", "a little turtle crosses the race track", "HERO waits kindly while the turtle crosses",
    "HERO races toward the checkered finish line", "HERO crosses the finish line as the checkered flag waves", "Emma hugs HERO beside the race car",
    "HERO on the winners stage gets a gold medal with balloons and confetti", "HERO, Emma and Bailey wave goodbye beside the race car"],
  'dinosaur': ["a hollow log by the river with Pip the baby dinosaur peeking out", "HERO gently pets Pip while Bailey sniffs Pip's nose",
    "Emma opens the Magic Book to a map of Dino Valley", "they walk through giant ferns", "HERO points at a footprint bigger than a hand",
    "HERO carries Pip across a wobbly log bridge", "they tickle a sleeping triceratops with a fern", "the triceratops laughs and lets them pass",
    "Pip splashes in a puddle with Bailey", "they hide under a giant leaf in the rain", "a rainbow appears over the valley",
    "Pip calls from the top of a hill", "Mom dinosaur's long neck appears over the trees", "Pip and Mom nuzzle happily",
    "the kids slide down Mom's long neck", "Bailey rides on Pip's back", "HERO and Pip share a big leaf snack",
    "everyone waves goodbye at sunset", "HERO and Emma walk home holding hands with Bailey"],
  'christmas': ["HERO, Emma and Bailey catch snowflakes in Berry Woods", "they build a snowman with a carrot nose", "Bailey wears a tiny Santa hat",
    "HERO and Emma make snow angels", "they decorate a big pine tree with ornaments", "Santa's sleigh lands in the snow",
    "Santa asks HERO to be his helper", "HERO wraps presents with a big bow", "elves and HERO load the sleigh with gifts",
    "Bailey pulls a little sled full of toys", "HERO and Emma ride in Santa's sleigh over the trees", "reindeer fly past the moon",
    "they drop presents down a chimney", "a snowball fight with Emma and Bailey", "HERO drinks hot cocoa by the fire",
    "they hang stockings by the fireplace", "gingerbread cookies on a plate with Bailey sneaking one", "everyone sings carols under the stars",
    "HERO hugs Santa goodbye"],
  'birthday': ["HERO helps Emma hang balloons and bunting", "they bake a berry birthday cake", "Bailey licks frosting off a spoon",
    "HERO wraps a present for Bailey", "friends from Berry Woods arrive with gifts", "HERO and Emma play musical chairs",
    "tug of war between HERO and Bailey", "HERO swings high on a rope swing", "a piñata shaped like a star", "they carry the big cake across the meadow",
    "Bailey blows out the candles", "HERO makes a wish over a cupcake", "HERO opens a present and Bailey pops out", "everyone dances under the bunting",
    "they blow bubbles in the garden", "a party hat parade with Bailey in front", "HERO and Emma share cake on a picnic blanket",
    "they watch the sunset from the party hill", "HERO, Emma and Bailey walk home at sunset"],
}

DPI = 150
W, H = int(8.5 * DPI), int(11 * DPI)  # US Letter


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)


def line_art(p):
    """Force pure black-and-white line art (removes any gray the model added)."""
    im = ImageOps.grayscale(Image.open(p))
    return im.point(lambda v: 255 if v > 165 else 0).convert('RGB')


def place(page, art, top, bottom):
    box_w, box_h = W - 2 * 60, bottom - top
    s = min(box_w / art.width, box_h / art.height)
    art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    page.paste(art, ((W - art.width) // 2, top + (box_h - art.height) // 2))


def main():
    args = sys.argv[1:]
    fpath = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if '--font' in args:
        i = args.index('--font'); fpath = args[i + 1]; del args[i:i + 2]
    name, out, pages = args[0], args[1], args[2:]
    if not pages:
        sys.exit(__doc__)
    small = font('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    sheets = []
    for n, p in enumerate(pages):
        page = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(page)
        if n == 0:  # cover: outlined title letters so the title can be colored too
            for row, (txt, size) in enumerate([(f"{name}'s", 110), ('Coloring Adventure', 82)]):
                f = font(fpath, size)
                while d.textlength(txt, font=f) > W - 120:
                    size -= 4; f = font(fpath, size)
                d.text((W // 2, 120 + row * 125), txt, font=f, anchor='mm', fill='white', stroke_width=5, stroke_fill='black')
            d.text((W // 2, 300), 'with Emma and Bailey', font=font(fpath, 44), anchor='mm', fill='black')
            place(page, line_art(p), 350, H - 90)
        else:
            place(page, line_art(p), 60, H - 90)
        d.text((W // 2, H - 45), f"{name}'s Coloring Adventure · Emma and Bailey · page {n + 1}", font=small, anchor='mm', fill='#888')
        sheets.append(page)
    sheets[0].save(out, save_all=True, append_images=sheets[1:], resolution=DPI)
    print(f'saved {out} ({len(sheets)} pages)')


if __name__ == '__main__':
    main()
