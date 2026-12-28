#!/usr/bin/env python3
"""Scene-picture and clip specs for a Real-style "Lost Baby Dinosaur" movie, for tools/movie/spark_batch.py.

  dino_spec.py pics HERO_VAULT_NAME "HERO DESCRIPTION" OUT.json [skip scene numbers, comma list]
  dino_spec.py clips PICS_DONE.json OUT.json [skip]
First used for Shopify #1004 (2026-12-28). HERO DESCRIPTION is what the free preview used, so the movie matches it.
"""
import importlib.util, json, os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('d', os.path.join(H, 'dino-scenes.py'))
d = importlib.util.module_from_spec(s); s.loader.exec_module(d)

REAL = ("Photorealistic live-action movie still from a big-budget family adventure film, vertical 9:16 frame, 35mm cinema "
        "camera, natural lighting, cinematic color grade, real human skin texture. ")
CAST = {
    'hero': "{hero}",
    'emma': 'Emma, a REAL photographed human girl about 7 years old, a real child actress with real skin and hair (NOT animated, '
            'NOT 3D, NOT a cartoon; the "Emma and Bailey" picture only shows her outfit and hairstyle: navy cardigan, white top, '
            'green plaid skirt, white knee socks, black shoes, black braids with yellow hair ties)',
    'bailey': 'Bailey, a REAL living Cavalier-type puppy, white and chestnut fur, red collar (a real dog, not a toy or cartoon)',
    'pip': 'Pip, a REAL living baby sauropod as in a dinosaur nature documentary (natural reptile anatomy, small realistic eyes, '
           'bumpy pebbled scaly skin, muted sage-green with a pale cream throat and olive-teal mottled spots), gentle and '
           'baby-proportioned, shaped like "Pip"; it behaves like a real young animal (no cartoon smile or cartoon eyes)',
}
MOM = ('Pip\'s Mom, a huge REAL adult sauropod with the same sage-green pebbled skin and olive-teal spots, long neck, gentle')
TAIL = " No text, no letters, no logos anywhere. Plain sneakers, no logos, no text on clothes."


GROUP = ('kids', 'everyone', 'group', 'all four', 'they ', 'them ')
# Scenes with no people at all (2026-12-28, Shopify #1004: unnamed scenes got strangers in them).
NOBODY = {1, 9, 13, 16, 19, 20, 24, 29, 31, 36, 39, 41, 42, 43, 45, 46}
NOTE = {8: ' Only two eyes glow in the dark inside the log; no dinosaur is visible outside it.',
        16: ' Only the open book and its painted page are in the shot, no people.'}


def who(text, i=0):
    t = text.lower()
    if i in NOBODY:
        return ['pip'] if ('pip' in t or 'log' in t or 'mom' in t) else []
    g = any(k in t for k in GROUP)
    w = []
    if 'hero' in t or g: w.append('hero')
    if 'emma' in t or g: w.append('emma')
    if 'bailey' in t or g: w.append('bailey')
    if 'pip' in t or 'all four' in t or 'group' in t or ('log' in t and 'eyes' in t): w.append('pip')
    return w


def pics(vault, hero, out, skip):
    spec = []
    for i, (key, _motion) in enumerate(d.S, 1):
        if i in skip: continue
        w = who(key, i)
        cast = '; '.join(CAST[x].format(hero=f'the boy from the "{vault}" photo as {hero}') for x in w)
        if 'mom' in key.lower(): cast += ('; ' if cast else '') + MOM
        scene = key.replace('HERO', 'the boy')
        chars = ([vault] if 'hero' in w else []) + (['Emma and Bailey'] if ('emma' in w or 'bailey' in w) else []) + (['Pip'] if 'pip' in w or 'mom' in key.lower() else [])
        place = '' if any(k in key.lower() for k in ('lake', 'river', 'valley', 'sunset')) else ' Setting: a forest or jungle riverbank, not a beach, no ocean, no palm trees.'
        none = ' No people in this shot.' if i in NOBODY else ''
        p = REAL + (cast + '. ' if cast else '') + 'Scene: ' + scene + NOTE.get(i, '') + none + place + ' Everyone in the picture is photographed for real, nothing animated.' + TAIL
        spec.append({'label': f's{i:02d}', 'tool': 'image', 'model': 'gptimg', 'shape': 'tall', 'prompt': p[:1500], 'chars': chars[:3]})
    json.dump(spec, open(out, 'w'), indent=1)
    print(len(spec), 'pictures,', sum(len(x['prompt']) > 1490 for x in spec), 'cut at 1500')


def clips(done, out, skip):
    pics = {o['label']: o for o in json.load(open(done)) if o.get('status') == 'done'}
    spec = []
    for i, (key, motion) in enumerate(d.S, 1):
        lab = f's{i:02d}'
        if i in skip or lab not in pics: continue
        m = motion.replace('HERO', 'the boy')
        m = re.sub(r'\bsmiles?\b', 'looks content', m) if 'pip' in m.lower() else m
        p = ('Photorealistic live-action family movie shot. ' + m + ' Locked-off static camera with a very slow push-in, keep the '
             'whole scene in frame, keep every face exactly the same as the first frame, natural realistic motion, real human '
             'children, real animals, no text. Nobody else is in this shot: no other people, children, adults or dogs '
             'appear or walk into the frame at any time; only who is already in the first frame.')
        spec.append({'label': lab, 'tool': 'video', 'model': 'kling3pro', 'shape': 'tall', 'secs': 5, 'prompt': p,
                     'photo': 'https://sparkstudiosai.com/m/' + pics[lab]['file']})
    json.dump(spec, open(out, 'w'), indent=1)
    print(len(spec), 'clips')


if __name__ == '__main__':
    skip = {int(x) for x in (sys.argv[-1].split(',') if re.fullmatch(r'[\d,]+', sys.argv[-1]) else [])}
    if sys.argv[1] == 'pics': pics(sys.argv[2], sys.argv[3], sys.argv[4], skip)
    else: clips(sys.argv[2], sys.argv[3], skip)
