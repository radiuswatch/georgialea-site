"""Free-preview prompt templates for the instant preview worker (studio/movie-preview.php), Joseph 2026-12-31:
"each order needs to start the time it comes in". One scene per adventure (hero + Emma + Bailey + the friend when there is one),
both styles. Placeholders the worker fills: @@KID@@ (boy/girl), @@LOOK@@ (from the photo), "Movie hero VAULT" (the vault name).
Run: python3 preview_templates.py > ../../studio/movie-previews.json"""
import json, sys
sys.argv = ['make_movie.py']
import stories as ST
import make_movie as MM

PICK = {'dinosaur': 9, 'superhero': 21, 'race': 28}   # race scene 29: the medal on the winners stage, balloons and confetti   # dinosaur scene 10 (Pip sniffs the hero's hand); super hero scene 22 (hero in the suit, Emma and Bailey cheer)


def pick(adv):
    if adv in PICK:
        return PICK[adv]
    sc = ST.S[adv]['scenes']; best = None
    for i, (w, _, _) in enumerate(sc):
        t = MM.who(w)
        score = ('H' in t) * 4 + ('E' in t) * 2 + ('B' in t) * 2 + any(x not in ('H', 'E', 'B') for x in t) * 1
        if 'H' in t and (best is None or score > best[0]):
            best = (score, i)
    return best[1]


out = {}
for adv in ST.S:
    i = pick(adv); out[adv] = {'scene': i + 1}
    for style in ('cartoon', 'real'):
        st = {'key': 'VAULTxxxx', 'hero_kid': '@@KID@@', 'hero_look': '@@LOOK@@', 'style': style, 'adventure': adv}
        p = MM.pic_spec(st, i); c = MM.clip_spec(st, i, 'X')
        out[adv][style] = {'pic': p['prompt'], 'chars': p['chars'], 'clip': c['prompt']}
print(json.dumps(out, indent=1))
