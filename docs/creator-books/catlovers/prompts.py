# Cat Lovers coloring books (Joseph, 2026-12-03, "Go 144"): page prompts. Higgsfield gpt_image_2_6, 3:4, medium, 2k (1.75 credits);
# covers high (2 credits). Index: 101-140 book 1, 201-240 book 2, 601-602 covers. Same style rules as the Dog Lovers books.
KIDS = ("Kids coloring book page for ages 4-8: very simple cute cartoon, extra thick black outlines, big open shapes that are easy to color, "
        "very few details, simple background. Pure black line art on white, no shading, no gray, no color, no text. Scene: ")
MANDALA = ("Adult coloring book page, intricate MANDALA style: a realistic, anatomically correct cat, head-and-shoulders portrait, its fur filled "
           "with ornate mandala, paisley, floral and zentangle patterns, framed by a decorative circular mandala background. Crisp clean black "
           "lines of medium weight, pure white background, no shading, no gray, no large solid black areas, no text. Breed: ")
KITTENS = ["a happy kitten playing with a big ball of yarn", "a kitten peeking out of a cardboard box", "a kitten chasing a butterfly in a flower garden",
  "a kitten sleeping on a pillow with a moon and stars", "a kitten looking at a goldfish in a round fishbowl", "a kitten astronaut in a space helmet floating next to a rocket, planets and stars",
  "a kitten in a birthday party hat with a cake and balloons", "a tiny kitten sitting in a teacup", "a kitten riding a bicycle", "a kitten at the beach next to a sandcastle and a bucket",
  "a kitten in a pumpkin patch", "a kitten building a snowman with a scarf", "a kitten reading a big book", "a kitten painting at an easel with a paintbrush",
  "a kitten sitting in a flower pot with tulips", "a kitten pirate with a pirate hat and a treasure chest", "a kitten playing with a toy mouse", "a kitten in a hot air balloon basket in the clouds",
  "a kitten chef in a chef hat baking cookies", "a kitten in a bubble bath with a rubber duck", "a kitten climbing a tree branch", "a kitten sitting on a cloud under a rainbow",
  "a kitten princess wearing a crown", "a kitten playing a guitar with music notes", "a kitten and a puppy hugging, best friends", "a kitten in a laundry basket full of socks",
  "a kitten flying a kite in the park", "a kitten in pajamas brushing its teeth", "a kitten holding a balloon", "a kitten superhero with a cape and a mask",
  "a kitten on a skateboard", "a kitten watering flowers with a watering can", "a kitten next to a Christmas tree and presents", "a kitten at a picnic with a basket and sandwiches",
  "a kitten fishing from a little dock on a pond", "a kitten waving from a toy train", "a kitten firefighter with a helmet and a hose", "a kitten peeking out of a paper bag",
  "three kittens stacked on top of each other", "a mother cat cuddling her kitten"]
BREEDS = ["Maine Coon", "Persian", "Siamese", "Ragdoll", "Bengal", "British Shorthair", "Sphynx", "Scottish Fold", "Abyssinian", "Russian Blue",
  "Norwegian Forest Cat", "American Shorthair", "Birman", "Exotic Shorthair", "Devon Rex", "Cornish Rex", "Burmese", "Tonkinese", "Oriental Shorthair", "Siberian",
  "Turkish Angora", "Turkish Van", "Egyptian Mau", "Manx", "Savannah", "Himalayan", "Balinese", "Bombay", "Chartreux", "Somali",
  "Ocicat", "Selkirk Rex", "LaPerm", "American Curl", "Japanese Bobtail", "Havana Brown", "Singapura", "Toyger", "Ragamuffin", "Tabby (domestic shorthair)"]
COVERS = {601: ("Front cover illustration for a kids cat coloring book for ages 4-8: two adorable cartoon kittens playing with a ball of yarn and a butterfly on green grass "
                "under a rainbow with balloons, bright cheerful colors, thick black outlines, a few crayons at the bottom, the top third of the image is a plain light "
                "pink sky left empty for a title. No text, no letters."),
          602: ("Front cover illustration for an intricate cat mandala coloring book for adults: a majestic Maine Coon cat head portrait filled with mandala and floral "
                "patterns, half of the design beautifully colored in jewel tones of teal, purple, magenta and gold, the other half still black line art, on a deep "
                "plum background, the top third of the image is plain dark plum left empty for a title. No text, no letters.")}
PAGE = {"model": "gpt_image_2_6", "aspect_ratio": "3:4", "quality": "medium", "resolution": "2k"}
COVER = {"model": "gpt_image_2_6", "aspect_ratio": "3:4", "quality": "high", "resolution": "2k"}
def all_requests():
    r = [{"index": 101 + i, "params": dict(PAGE, prompt=KIDS + s + ".")} for i, s in enumerate(KITTENS)]
    r += [{"index": 201 + i, "params": dict(PAGE, prompt=MANDALA + b + ".")} for i, b in enumerate(BREEDS)]
    r += [{"index": k, "params": dict(COVER, prompt=v)} for k, v in COVERS.items()]
    return r
if __name__ == "__main__":
    import json, sys
    R = all_requests(); assert len(R) == 82 and len(KITTENS) == 40 and len(BREEDS) == 40
    pick = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    print(json.dumps([x for x in R if not pick or str(x["index"]) in pick]))
