#!/usr/bin/env python3
"""Automatic full movie for a paid order: payment -> pictures -> clips -> narration -> gifts -> movie -> checks -> Joseph's OK.
(Joseph, 2026-12-28: "Just build out these new tools so they are in place for the next order"; "there is really no margin
for error".) Docs: movie/RUNBOOK.md, "Paid orders".

    make_movie.py plan KEY [--message "TEXT"] [--sign "Love, ..."] [--style real|cartoon]
        Reads the order (never the email), puts the child's photo in the Brand Vault, describes the child, writes the plan
        and prints it: story, style, cost, and the message card exactly as it will read. Look at the message: fix only an
        obvious typo (run plan again with --message) and tell Joseph what you changed.
    make_movie.py run KEY [--cap 3000] [--accept s07,s19]
        (--accept: pictures you looked at yourself after the check failed them twice and found fine, e.g. a raised leg
        the checker took for an extra one. Never accept a stranger, missing character, text or a broken body.)
        Does everything, checking at every step, and stops at "LOOK" with contact sheets of the finished movie:
          1. 30 scene pictures (GPT Image 2), each checked by a vision model against who should be in it (extra people or
             dogs, missing characters, text, broken bodies). A failed picture is remade once; a second fail stops the run.
          2. 30 clips (Kling 3 Pro, 5 s) from the checked pictures, the "nobody else" rule in every prompt.
          3. Cast check on every clip (cast_check.py). A failed clip is remade once; if it fails again it becomes a slow
             push on its checked picture (no strangers possible). Then rechecked.
          4. Evie reads 10 lines (title, 8 story lines, the message), one creation each; every line is heard back by
             speech-to-text and must match the words, and must fit its slot. A failed line is remade once.
          5. Gifts: 4 posters starring the child (two movie pictures plus the same two scenes in the other style, sharpened, name drawn on) and a 20-page coloring book.
          6. The movie (3:00), then qa.py, then contact sheets. Spending never goes over --cap (credits at cost).
        Running it again carries on where it stopped (state in ~/movie-work/KEY).
    make_movie.py deliver KEY
        Only after looking at the sheets: uploads the gifts and the movie; status awaiting_approval, Joseph gets the
        Review / Approve / Redo email. Then takes the photo out of the Brand Vault. The customer gets nothing until Joseph
        presses Approve.
"""
import base64, difflib, importlib.util, json, os, re, subprocess, sys, tempfile, textwrap, time

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(H))
sys.path.insert(0, H)
import stories as ST  # noqa: E402

STUDIO = '/home1/thrypjmy/public_html/appplanetusa/studio'
TMP = '/home1/thrypjmy/studio-data/tmp'
# Crew's book (2026-12-28): one page put the boy in Emma's cardigan and plaid skirt, the cover had letters on his shirt.
DRESS = {'boy': 'The boy wears a plain t-shirt with nothing printed on it, long jeans and sneakers: no skirt, no dress, no cardigan. '
                'Only Emma wears the cardigan and plaid skirt.',
         'girl': 'The girl wears plain play clothes with nothing printed on them, different from Emma\'s cardigan and plaid skirt.',
         'child': 'The child wears plain play clothes with nothing printed on them, different from Emma\'s cardigan and plaid skirt.',
         'many': 'The hero children wear plain play clothes with nothing printed on them, different from Emma\'s cardigan and plaid skirt.'}
WORK = os.path.expanduser('~/movie-work')
COST = {'image': 6, 'video': 56, 'voice': 19, 'upscale': 1}
MU = R + '/docs/emma-bailey/music/'
THEME = R + '/docs/emma-bailey/theme/theme-version-2.mp3'
FONT = R + '/docs/listing-videos/fonts/Montserrat-ExtraBold.ttf'
V = "fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,format=yuv420p"
ENC = ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
POSTERS = {'dinosaur': (4, 17), 'berry-woods': (5, 27), 'christmas': (3, 27), 'birthday': (5, 26), 'superhero': (16, 28), 'race': (14, 28)}  # scene indexes


def say(*a):
    print(*a, flush=True)


def stop(msg, code=3):
    say('STOP:', msg); sys.exit(code)


# ---------- server helpers (keys stay on the server) ----------
def server(body):
    with tempfile.NamedTemporaryFile('w', suffix='.php', delete=False) as f:
        f.write(body)
    try:
        r = subprocess.run(['bash', R + '/tools/marketing/ck.sh', STUDIO, f.name], capture_output=True, text=True, timeout=900)
    finally:
        os.unlink(f.name)
    out = [json.loads(l[5:]) for l in r.stdout.splitlines() if l.startswith('JSON:')]
    if not out:
        stop('server step gave no answer: ' + (r.stdout + r.stderr)[-400:])
    return out[0]


def b64(x):
    return base64.b64encode(json.dumps(x).encode()).decode()


def vision(items, system):
    """items: [{"n","prompt","images":[urls]}] -> {n: {"pass":bool,"problems":[...]} or None}"""
    res = {}
    for k in range(0, len(items), 12):
        body = r'''require_once __DIR__ . '/lib.php'; require_once __DIR__ . '/drama.php';
$out = []; $sys = base64_decode('%s');
foreach (json_decode(base64_decode('%s'), true) as $it) {
  $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => ST_DRAMA_LLM, 'system_prompt' => $sys, 'prompt' => $it['prompt'], 'image_urls' => $it['images'], 'reasoning' => true]);
  $t = (string)($r['body']['output'] ?? ''); preg_match('/\{.*\}/s', $t, $m); $out[$it['n']] = ['code' => $r['code'], 'out' => $m[0] ?? substr($t, 0, 400)];
}
echo 'JSON:', json_encode($out), "\n";''' % (base64.b64encode(system.encode()).decode(), b64(items[k:k + 12]))
        for n, r in server(body).items():
            try:
                v = json.loads(r['out'])
                res[n] = v if r['code'] == 200 and 'pass' in v else None
            except Exception:
                res[n] = None
    return res


def share(files):
    out = subprocess.run(['bash', R + '/tools/studio/share.sh', 'up'] + files, cwd=R, capture_output=True, text=True).stdout.split()
    key = [w for w in out if len(w) == 24 and not w.startswith('http')][0]
    return key, [u for u in out if u.startswith('https')]


def unshare(key):
    subprocess.run(['bash', R + '/tools/studio/share.sh', 'rm', key], cwd=R, capture_output=True)


def batch(cmd, *a):
    r = subprocess.run([sys.executable, H + '/spark_batch.py', cmd] + list(a), capture_output=True, text=True)
    if r.returncode:
        stop('spark_batch failed: ' + (r.stdout + r.stderr)[-400:])
    return r.stdout


def ff(args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)


def dl(url, out):
    subprocess.run(['curl', '-sf', '--retry', '3', '-b', 'humans_21909=1', '-o', out, url], check=True)


# ---------- state ----------
class State(dict):
    def __init__(self, key):
        self.dir = os.path.join(WORK, key); os.makedirs(self.dir, exist_ok=True)
        self.f = os.path.join(self.dir, 'state.json')
        super().__init__(json.load(open(self.f)) if os.path.exists(self.f) else {'key': key, 'spent': 0})

    def save(self):
        json.dump(self, open(self.f, 'w'), indent=1)

    def p(self, *a):
        return os.path.join(self.dir, *a)


def spend(st, n, cap, what):
    if st['spent'] + n > cap:
        stop(f'{what} would cost {n} credits; spent {st["spent"]} of the {cap} cap. Ask Joseph for more (credits and dollars).')


def run_jobs(st, name, spec, cap):
    """Start a spec list (once), poll until every job is done or failed; returns {label: job}."""
    out = st.p(name + '.json')
    if not os.path.exists(out):
        n = sum(COST[s['tool']] for s in spec)
        spend(st, n, cap, name)
        sp = st.p(name + '_spec.json'); json.dump(spec, open(sp, 'w'))
        batch('start', sp, out)
        st['spent'] += n; st.save()
        say(f'{name}: started {len(spec)} creations ({n} credits)')
    while True:
        batch('poll', out)
        jobs = json.load(open(out))
        running = [j for j in jobs if j.get('status') not in ('done', 'failed')]
        if not running:
            break
        say(f'{name}: {len(jobs) - len(running)}/{len(jobs)} finished'); time.sleep(40)
    last = {}
    for j in jobs:
        last[j['label']] = j  # a remake appended later wins
    return last


# ---------- the plan ----------
def order(key):
    body = r'''$o = json_decode((string)@file_get_contents('/home1/thrypjmy/movie-orders/orders/%s/order.json'), true) ?: [];
echo 'JSON:', json_encode(['adventure' => $o['adventure'] ?? '', 'style' => $o['style'] ?? '', 'name' => $o['child']['name'] ?? '',
  'hero' => $o['child']['hero'] ?? '', 'suit' => $o['child']['suit'] ?? '', 'message' => $o['message'] ?? '', 'relationship' => $o['relationship'] ?? '',
  'status' => $o['status'] ?? '', 'photo' => is_file('/home1/thrypjmy/movie-orders/orders/%s/photo.jpg'),
  'more' => array_map(fn($k) => ['name' => $k['name'] ?? '', 'hero' => $k['hero'] ?? '', 'suit' => $k['suit'] ?? ''], $o['more_kids'] ?? [])]), "\n";''' % (key, key)
    return server(body)


def split_message(msg):
    """'... Love, Papa and Nana' -> (body, 'Love, Papa and Nana'). Only a short sign-off at the very end counts."""
    msg = re.sub(r'([!?.])\1+', r'\1', ' '.join(msg.split()))
    m = list(re.finditer(r'(^|[.!?,]\s*|\s)([Ll]ove|[Ff]rom|[Hh]ugs|[Xx][Oo][Xx][Oo])(\s*,\s*|\s+)([A-Z].*)$', msg))
    if m:
        x = m[-1]; rest = x.group(4).strip(' ,.!')
        if 0 < len(rest.split()) <= 6 and x.start() > 0:
            word = x.group(2).capitalize().replace('Xoxo', 'XOXO')
            body = msg[:x.start() + len(x.group(1).rstrip())].strip(' ,')
            return body, (f'{word}, {rest}' if word in ('Love', 'Hugs') else f'{word} {rest}')
    return msg, ''


def typos(t):
    """Words that look like slips ('you b are'): single letters other than a / I."""
    return [w for w in re.findall(r"\b[A-Za-z]\b", t) if w not in ('a', 'A', 'I')]


def plan(key, args):
    st = State(key); o = order(key)
    if o['adventure'] not in ST.S:
        stop(f'unknown adventure {o["adventure"]!r}')
    if not o['photo']:
        stop('the child photo is gone from the order (deleted after delivery?)')
    style = args.get('style') or (o['style'] if o['style'] in ('real', 'cartoon') else 'cartoon')
    if 'hero_url' not in st:
        r = subprocess.run(['bash', H + '/auto.sh', 'hero', key], cwd=R, capture_output=True, text=True).stdout
        m = re.search(r'https://\S+', r)
        if not m:
            stop('could not put the photo in the Brand Vault: ' + r[-300:])
        st['hero_url'] = m.group(0)
    gk = lambda h: 'boy' if h == 'boy' else 'girl' if h == 'girl' else 'child'
    more = [k for k in o.get('more') or [] if k.get('name')]
    st['suits'] = [o.get('suit') or ''] + [k.get('suit') or '' for k in more]   # Super Hero suit color per child ('' = purple)
    if more and 'kids' not in st:
        # 2-3 children: auto.sh hero put their photos side by side (left to right in order) in one Brand Vault picture
        gs = [gk(o['hero'])] + [gk(k['hero']) for k in more]
        v = vision([{'n': 'hero', 'images': [st['hero_url']], 'prompt': f'This picture shows {len(gs)} children side by side. Left to right the order says: {", ".join(gs)}.'}],
                   'Describe each child in this picture, left to right, for a film costume and casting sheet. Reply JSON only: {"pass":true,'
                   '"looks":["one line per child: about N years old, skin tone, hair color, length and style, eye color if clear, and a simple '
                   'plain outfit in the colors they wear (no logos, no writing)"],"adult":true if any person is an adult}. One line per child. Never mention brands.')['hero']
        if not v or len(v.get('looks') or []) < len(gs):
            stop('could not describe every child in the photos; look at them yourself and describe each child')
        names = [o['name']] + [k['name'] for k in more]
        st['kids'] = [{'name': n, 'kid': g, 'look': l} for n, g, l in zip(names, gs, v['looks'])]
        st['hero_kid'] = gs[0]; st['hero_look'] = ' / '.join(v['looks']); st['hero_adult'] = bool(v.get('adult'))
    if 'hero_look' not in st:
        kid = gk(o['hero'])
        v = vision([{'n': 'hero', 'images': [st['hero_url']], 'prompt': f'The order says this is a {kid}.'}],
                   'Describe the child in this photo for a film costume and casting sheet. Reply JSON only: {"pass":true,'
                   '"kid":"boy or girl","age":number,"look":"one line: about N years old, skin tone, hair color, length and '
                   'style, eye color if clear, and a simple plain outfit in the colors they wear (no logos, no writing)",'
                   '"adult":true if the person is an adult}. Never mention brands.')['hero']
        if not v:
            stop('could not describe the child photo; look at it yourself and describe the child')
        st['hero_kid'] = v.get('kid') or kid; st['hero_look'] = v['look']; st['hero_adult'] = bool(v.get('adult'))
    body, sign = split_message(o['message'])
    st.update(adventure=o['adventure'], style=style, name=all_names(st, o['name']),
              message=args.get('message', st.get('message', body)), sign=args.get('sign', st.get('sign', sign)))
    st.save()
    s = ST.S[st['adventure']]
    n = 30 * COST['image'] + 30 * COST['video'] + 10 * COST['voice'] + 20 * COST['image'] + 2 * COST['image'] + 4 * COST['upscale']
    say(f'Order {key[:6]}: {s["title"]} ({style}), hero {st["name"]} ({st["hero_kid"]}): {st["hero_look"]}')
    if nkids(st) > 1:
        say(f'{nkids(st)} CHILDREN: ' + '; '.join(f'{k["name"]} ({k["kid"]}): {k["look"]}' for k in st['kids']))
        say('More children in a scene means more picture retakes: run with --cap 3600 (credits at cost, $36.00) once Joseph says Go.')
    if st.get('hero_adult'):
        say('NOTE: the photo shows an adult; the movie describes a child. Tell Joseph.')
    say(f'Message card: "{st["message"]}" / {st["sign"] or "(no sign-off)"}   (customer typed: "{o["message"]}")')
    if typos(st['message']):
        say(f'CHECK the message: possible typo {typos(st["message"])}. Fix with --message and tell Joseph what changed.')
    say(f'Planned cost at cost: {n} credits (${n / 100:.2f}); default cap 3000 credits ($30.00).')


# ---------- prompts ----------
ORD = ['first', 'second', 'third']


def nkids(st):
    return len(st.get('kids') or []) or 1


def all_names(st, first):
    n = [k['name'] for k in st.get('kids') or []] or [first]
    return n[0] if len(n) == 1 else ', '.join(n[:-1]) + ' and ' + n[-1]


def initials(st):
    """Each child's first initial for the chest star ('' if the name does not start with a plain letter)."""
    import unicodedata
    names = [k.get('name', '') for k in st.get('kids') or []] or [st.get('first') or st.get('name', '')]
    out = []
    for n in names:
        ch = unicodedata.normalize('NFD', (n.strip() or ' ')[0])[0].upper()
        out.append(ch if re.fullmatch('[A-Z]', ch) else '')
    return out


def suit_text(st):
    """The Super Hero suit in each child's chosen color with their initial on the chest star (same wording as mvk_suit
    in studio/movie-kids.php)."""
    c = [re.sub('[^a-z]', '', x or '') or 'purple' for x in (st.get('suits') or [''])]
    c = (c + ['purple'] * 3)[:nkids(st)]
    L = (initials(st) + [''] * 3)[:nkids(st)]
    if len(c) == 1:
        t = ST.SUIT.replace('purple', c[0])
        return t.replace('a big gold star on the chest', f"a big gold star on the chest with a bold capital letter {L[0]} in its center (the child's initial, the only letter on the suit)") if L[0] else t
    if any(L):
        return ("each wearing their own super suit with gold trim, a short gold cape, a big gold star on the chest with the child's own bold capital "
                'initial in its center, gold star wristbands and boots in the suit color, NO masks, faces fully visible; ' + '; '.join(
                    f'the {ORD[i]} child: {x} suit' + (f', letter {L[i]} on the chest star' if L[i] else ', plain gold star') for i, x in enumerate(c)))
    if len(set(c)) == 1:
        return ST.SUIT.replace('wearing a purple super suit', f'each wearing a {c[0]} super suit').replace(
            'plain purple boots, NO mask, face fully visible', f'plain {c[0]} boots, NO masks, faces fully visible')
    return ('each wearing their own super suit with gold trim, a short gold cape, a big gold star on the chest, gold star wristbands and boots '
            'in the suit color, NO masks, faces fully visible; suit colors: ' + ', '.join(f'the {ORD[i]} child {x}' for i, x in enumerate(c)))


# The Big Race with 2-3 children (Joseph, 2026-12-31: "If it's more the one kid they each drive a lap and the other kids gets in to
# drive a lap then the checkered flag as the winner"): one shared car, each child drives a lap, they swap at a pit stop, and the
# last driver takes the checkered flag for the team. Scene index -> driver number (1-based); SWAPS are pit-stop scenes.
RACE_DRIVERS = {2: {9: 1, 12: 1, 13: 1, 14: 1, 16: 2, 18: 2, 21: 2, 23: 2},
                3: {9: 1, 12: 1, 13: 1, 14: 1, 16: 2, 18: 2, 21: 3, 23: 3}}
RACE_SWAPS = {2: {15: (1, 2)}, 3: {15: (1, 2), 20: (2, 3)}}


def scene(st, idx):
    """The scene (who, picture text, motion), with the Big Race laps rewritten for 2-3 children."""
    w, text, motion = ST.S[st['adventure']]['scenes'][idx]
    n = nkids(st)
    if st['adventure'] != 'race' or n < 2:
        return w, text, motion
    kid = lambda d: f'the {ORD[d - 1]} child'
    pit = lambda d: 'Emma, Bailey' + ''.join((' and ' if k == n - 2 else ', ') + kid(i + 1) for k, i in enumerate(x for x in range(n) if x != d - 1))
    suits = f'; all the hero children {ST.RACESUIT}; Emma wears her own navy racing suit (no letter), not the children\'s colors.'
    if idx in RACE_SWAPS[n]:
        a, b = RACE_SWAPS[n][idx]
        rest = [i + 1 for i in range(n) if i + 1 not in (a, b)]
        return ('HEB', f'Pit stop beside the race track: {kid(a)} climbs out of the driver seat of {ST.CAR} and high-fives {kid(b)}, who climbs in to '
                f'drive the next lap, while Emma' + (f', {kid(rest[0])}' if rest else '') + ' and Bailey cheer beside them in the pit' + suits,
                f'A quick high five, {kid(a)} hops out and {kid(b)} jumps in, Emma and Bailey cheer.')
    if idx in RACE_DRIVERS[n]:
        d = RACE_DRIVERS[n][idx]
        t = text.replace(f'HERO, {ST.RACESUIT}, ', f'{kid(d)} ', 1).replace(' with Emma in the passenger seat holding Bailey on her lap', ', driving alone')
        t = t.replace(", Bailey\'s ears flapping", '').replace(', Bailey in tiny goggles', '').replace(', everyone smiling', '')
        t = t.rstrip('.') + f', while {pit(d)} cheer from the pit beside the track' + suits
        mo = (motion.replace('HERO and Emma throw their fists up', f'{kid(d)} throws a fist up').replace('HERO and Emma wave', f'{kid(d)} waves')
              .replace(', Emma bounces in her seat, Bailey barks happily', '').replace(', Emma cheers, Bailey\'s ears flap in the wind', '')
              .replace(', Bailey tilts his head', '').replace('HERO', kid(d)))
        return 'HEB' + w[3:] if w.startswith('HEB') else w, t, mo
    if idx == 24:
        return ('HEB', f'{kid(n).capitalize()} climbs out of {ST.CAR} as Emma, Bailey and the other children run up for a big group hug' + suits,
                'Everyone hugs and jumps for joy, Bailey hops around them.')
    return w, text, motion


def race_text(st, base):
    """The Big Race racing suit (ST.RACESUIT) or car (ST.CAR) in each child's color, with their initial (same wording as
    mvk_race in studio/movie-kids.php)."""
    c = [re.sub('[^a-z]', '', x or '') or 'purple' for x in (st.get('suits') or [''])]
    c = (c + ['purple'] * 3)[:nkids(st)]
    L = (initials(st) + [''] * 3)[:nkids(st)]
    if len(c) == 1:
        t = base.replace('purple', c[0])
        if L[0]:
            t = t.replace('a white chest patch', f'a white chest patch with a bold capital letter {L[0]} on it').replace(
                'a big white circle on the hood', f'a big white circle on the hood with a bold capital letter {L[0]} in it')
        return t
    each = '; '.join(f'the {ORD[i]} child: {x}' + (f', letter {L[i]}' if L[i] else '') for i, x in enumerate(c))
    if base == ST.CAR:   # 2-3 children share one car and take turns (RACE_DRIVERS)
        return (f'one shared small shiny {c[0]} kid-size race car with white racing stripes and a plain white circle on the hood, '
                'one open cockpit for a single driver, chunky black tires, no writing or logos on the car')
    return ('each wearing their own racing suit with white racing stripes and a white chest patch with their initial, matching gloves and '
            'a matching racing helmet with the visor up, faces fully visible (' + each + ')')


def uniform_sub(st, text):
    return text.replace(ST.SUIT, suit_text(st)).replace(ST.RACESUIT, race_text(st, ST.RACESUIT)).replace(ST.CAR, race_text(st, ST.CAR))


def hero_sub(st, text, generic=False):
    """Puts the hero child (or children) in place of HERO in scene text, with plural verbs for 2-3 children."""
    text = uniform_sub(st, text)
    n = nkids(st)
    if n == 1:
        return text.replace('HERO', 'the hero child' if generic else 'the ' + st['hero_kid'])
    who = 'the hero children' if generic else 'the children'

    def verb(w):
        if w == 'is': return 'are'
        if w == 'does': return 'do'
        if w == 'has': return 'have'
        if w.endswith('ies') and len(w) > 4: return w[:-3] + 'y'
        if re.search(r'(ch|sh|ss|x)es$', w): return w[:-2]
        return w[:-1] if w.endswith('s') and not w.endswith('ss') else w
    text = text.replace('a shiny gold medal', 'shiny gold medals')
    text = re.sub(r"HERO's (outstretched )?(hand|ear|eye|face|neck)\b", lambda m: f"{who}'s {m.group(1) or ''}{m.group(2)}s", text)
    text = re.sub(r"HERO((?: gently| slowly)?) ([a-z]+s)\b", lambda m: who + m.group(1) + ' ' + verb(m.group(2)), text)
    text = text.replace("HERO's", who + "'s").replace('HERO', who)
    return re.sub(r"(children's \w+s) (looks|is|glows|shines)\b", lambda m: m.group(1) + ' ' + {'looks': 'look', 'is': 'are', 'glows': 'glow', 'shines': 'shine'}[m.group(2)], text)


def hero_text(st):
    if nkids(st) > 1:
        each = 'as a REAL child' if st['style'] == 'real' else 'as a 3D animated child'
        n = nkids(st); ks = st['kids']
        return (f'EXACTLY {n} hero children from the "{vault(st)}" photo, which shows them side by side, each {each} with the same face, hair '
                f'and skin tone as their own part of that photo: ' + '; '.join(
                    f'the {ORD[i]} ({"left" if i == 0 else "right" if i == n - 1 else "middle"} of the photo), a {k["kid"]}: {k["look"]}' for i, k in enumerate(ks)))
    k = st['hero_kid']
    if st['style'] == 'real':
        return f'the {k} from the "{vault(st)}" photo as a REAL child: {st["hero_look"]}'
    return f'the {k} from the "{vault(st)}" photo as a 3D animated child with the same face, hair and skin tone: {st["hero_look"]}'


def vault(st):
    return 'Movie hero ' + st['key'][:5]


def who(tags):
    t = tags.split()
    letters = list(t[0]) if t and t[0].isupper() else []
    return letters + [x for x in t if not x.isupper()]


def pic_spec(st, idx):
    s = ST.S[st['adventure']]; style = st['style']; w, text, _ = scene(st, idx)
    tags = who(w)
    cast = []
    for t in tags:
        if t in ('H', 'E', 'B'):
            c = ST.CAST[style][t].format(hero=hero_text(st))
            if t == 'E' and s.get('outfit') and idx >= s.get('outfit_from', 99):   # costume adventures: no cardigan in her description
                c = c.replace('navy cardigan, white top, green plaid skirt, white knee socks, black shoes, ', 'in the costume described below, ')
                c = c.replace('only shows her outfit and hairstyle', 'shows her face and hairstyle')
            cast.append(c)
        else:
            cast.append(s['friend_cast'][t][style])
    p = ST.LOOK[style] + (('Only these characters are in the picture: ' + '; '.join(cast) + '. Nobody else: no other people, '
                           'children or dogs. ') if cast else 'No people and no dogs in this picture. ')
    tail = ST.TAIL
    if any(u in text for u in (ST.SUIT, ST.RACESUIT, ST.CAR)) and any(initials(st)):   # the child's initial is the one letter allowed
        tail = tail.replace('No text, no letters, no logos anywhere.', 'No text, no words, no logos anywhere; the ONLY letter in the picture is the hero initial on the suit' + (' and car' if ST.CAR in text and nkids(st) == 1 else '') + '.').replace('no text on clothes.', 'no other text on clothes.')
    p += 'Scene: ' + hero_sub(st, text) + s.get('setting', '') + (s.get('outfit', '') if idx >= s.get('outfit_from', 99) and ('E' in tags or 'B' in tags) else '') + (' Everyone is photographed for real, nothing animated.' if style == 'real' else '') + tail
    if 'H' in tags and nkids(st) > 1:
        if style != 'real':   # same as studio/movie-kids.php: with 2-3 photos the photo realism wins unless spelled out
            p += (' STYLE: every character, the hero children included, is a stylized 3D animated cartoon character like a family animated '
                  'feature film: big expressive eyes, smooth soft-shaded skin, rounded simplified features. NOT a photo, NOT realistic '
                  'people: turn the photos into cartoon versions of those children.')
        p += (' Both' if nkids(st) == 2 else f' All {nkids(st)}') + ' hero children are clearly in the picture, each looks different, exactly like their own photo; never merge or swap their faces.'
    chars = ([vault(st)] if 'H' in tags else []) + (['Emma and Bailey'] if ('E' in tags or 'B' in tags) else [])
    chars += sorted({s['refs'][t] for t in tags if t in s['refs']})
    return {'label': f's{idx + 1:02d}', 'tool': 'image', 'model': 'gptimg', 'shape': 'tall', 'prompt': p[:3000], 'chars': chars[:3]}


def expect(st, idx):
    s = ST.S[st['adventure']]; w, text, _ = scene(st, idx)
    names = {'H': (f'one {st["hero_kid"]} (the hero child)' if nkids(st) == 1 else
                   f'exactly {nkids(st)} hero children: ' + ', '.join(f'a {k["kid"]}' for k in st['kids'])), 'E': 'Emma, a girl with black braids in a navy cardigan and plaid skirt',
             'B': 'Bailey, a white and chestnut puppy', 'pip': 'Pip, a baby long-necked dinosaur', 'mom': "Pip's big mother dinosaur",
             'santa': 'Santa Claus', 'deer': "Santa's reindeer",
             'kit': 'Mittens, a tiny orange tabby kitten', 'turt': 'Shelly, a small green turtle'}
    if s.get('outfit') and idx >= s.get('outfit_from', 99):   # costume adventures: Emma and Bailey are in costume, not her cardigan (fix 2026-12-31)
        names['E'] = 'Emma, a girl with black braids in the costume this scene describes (NOT her navy cardigan and plaid skirt)'
        names['B'] = 'Bailey, a white and chestnut puppy in the little costume this scene describes'
    tags = who(w)
    return ('Exactly these and nobody else: ' + '; '.join(names[t] for t in tags) + '.') if tags else 'No people and no dogs at all.'


PIC_RULES = ('You check one picture for a family movie before it is animated. Reply with JSON only: {"pass":true or false,'
             '"problems":["..."]}. Fail it (pass false) for: any person, child, adult or dog that is not in the list, even small or in '
             'the background; a listed character that is missing; two copies of the same character; any visible text, letters, '
             'numbers or logos (on clothes, signs or anywhere); a broken body (extra or missing arms, legs or fingers, merged bodies, '
             'a warped face); the hero child looking like an adult. Animals the scene text names are fine. Small style differences are fine.')


def clip_spec(st, idx, file):
    s = ST.S[st['adventure']]; _, _, motion = scene(st, idx)
    m = hero_sub(st, motion)
    return {'label': f'c{idx + 1:02d}', 'tool': 'video', 'model': 'kling3pro', 'shape': 'tall', 'secs': 5,
            'prompt': ST.CLIP[st['style']].format(m=m) + ST.NOBODY_ELSE, 'photo': 'https://sparkstudiosai.com/m/' + file}


def lines(st):
    s = ST.S[st['adventure']]; nm = st['name']
    out = [l.format(name=nm) for l in s['lines']]
    if nkids(st) > 1:   # 2-3 children: plural wording (names joined with commas next to Emma's name)
        lst = ', '.join(k['name'] for k in st['kids'])
        fix = [(f'{nm}, Emma and Bailey', f'{lst}, Emma and Bailey'), (f'{nm} and Emma held hands', f'{lst} and Emma held hands'),
               (f'{nm} was the hero of the day', f'{nm} were the heroes of the day'), (f'{nm} was the guest of honor', f'{nm} were the guests of honor'),
               ('the best helper of all', 'the best helpers of all'), ('chooses a hero with a kind heart', 'chooses heroes with kind hearts'),
               ('A golden super suit, and a cape', 'Golden super suits, and a cape'), (f'{nm} held up both hands', f'{nm} held up their hands'),
               ('a cupcake and a wish', 'cupcakes and wishes'), ('Being a super hero means', 'Being super heroes means'),
               (f'{nm} and the ', f'{nm}, and the '),
               (f"{nm}'s very own race car", 'their very own race car'), (f'{nm} got a shiny gold medal', f'{nm} each got a shiny gold medal'),
               ('A racing suit, a helmet, and their very own race car', 'Racing suits, helmets, and their very own race car')]
        for a, b in fix:
            out = [l.replace(a, b) for l in out]
        if st['adventure'] == 'race':   # they take turns, one lap each (RACE_DRIVERS)
            k = [x['name'] for x in st['kids']]
            lap = {'Emma and Bailey hopped into the passenger seat. Engines on! Ready, set, go! ': f'They would take turns, one lap each, while Emma and Bailey cheered from the pit! {k[0]} drove first. Ready, set, go! ',
                   f'{nm} zoomed off down the twisty track.': f'{k[0]} zoomed off down the twisty track.',
                   'The crowd cheered and cheered.': f'Then {k[0]} pulled into the pit stop, and {k[1]} hopped in for the next lap!',
                   f'{nm} slowed right down and waited': f'{k[1]} slowed right down and waited',
                   f'Then {nm} sped up again,': (f'Then {k[2]} took the wheel for the last lap,' if len(k) > 2 else f'Then {k[1]} sped up again,'),
                   f'{nm} crossed the finish line first!': f'{k[-1]} crossed the finish line first! The whole team won!'}
            for a, b in lap.items():
                out = [l.replace(a, b) for l in out]
    cs = [x for x in (st.get('suits') or []) if x][:nkids(st)]
    if cs:   # a chosen suit color: the narration names it instead of "golden"
        say = f'A {cs[0]} super suit' if len(set(cs)) == 1 and nkids(st) == 1 else (f'{cs[0].capitalize()} super suits' if len(set(cs)) == 1 else 'Super suits')
        out = [l.replace('Golden super suits', say).replace('A golden super suit', say) for l in out]
        if len(set(cs)) == 1:
            out = [l.replace('A racing suit, a helmet', f'A {cs[0]} racing suit, a helmet').replace('Racing suits, helmets', f'{cs[0].capitalize()} racing suits, helmets') for l in out]
    out.append(f'A message for {nm}. {st["message"]}' + (f' {st["sign"]}.' if st['sign'] else ''))
    return out


# ---------- clip tools ----------
def normalize(src, out):
    ff(['-i', src, '-an', '-map_metadata', '-1', '-vf', f'{V},tpad=stop_mode=clone:stop_duration=2,trim=0:5,setpts=PTS-STARTPTS',
        '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', out])


def push(pic, out):
    """Slow push on a checked picture: used when a clip keeps adding strangers."""
    ff(['-loop', '1', '-i', pic, '-vf', "scale=1440:2560:force_original_aspect_ratio=increase,crop=1440:2560,"
        "zoompan=z='1+0.06*on/120':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=120:s=720x1280:fps=24,format=yuv420p",
        '-frames:v', '120', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', out])


def cast_check(st, labels, which):
    lf = st.p('labels.json'); json.dump(labels, open(lf, 'w'))
    r = subprocess.run([sys.executable, H + '/cast_check.py', st.dir, lf] + which, cwd=R, capture_output=True, text=True)
    say(r.stdout.strip()[-1500:])
    return {m.group(1) for m in re.finditer(r'^c(\w+) (?:FAIL|NOT CHECKED)', r.stdout, re.M)}


# ---------- narration ----------
_whisper = None


def heard(wav):
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel('base.en', device='cpu', compute_type='int8')
    import numpy as np
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                                     capture_output=True).stdout, np.int16).astype('float32') / 32768
    segs, _ = _whisper.transcribe(a, language='en')
    return ' '.join(s.text for s in segs)


def words(t, skip):
    return [w for w in re.findall(r"[a-z']+", t.lower()) if w not in skip]


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout or 0)


# ---------- build ----------
def build(st):
    from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance
    s = ST.S[st['adventure']]; NAME = st['name']; d0 = os.getcwd(); os.chdir(st.dir); os.makedirs('seg', exist_ok=True)
    try:
        def loop(music):
            out = f'music_{music}.wav'
            if not os.path.exists(out):
                tr = "silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse"
                ff(["-i", MU + music, "-filter_complex", f"[0:a]aresample=48000,aformat=channel_layouts=stereo,{tr},asplit=4[a][b][c][d];"
                    "[a][b]acrossfade=d=1.2[ab];[ab][c]acrossfade=d=1.2[abc];[abc][d]acrossfade=d=1.2[o]", "-map", "[o]", out])
            return out

        def section(out, clips, music, lns):
            n = len(clips); ins = []; fc = ""
            for i, c in enumerate(clips):
                ins += ["-i", c]; fc += f"[{i}:v]trim=0:5,setpts=PTS-STARTPTS,{V}[v{i}];"
            fc += "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v];"
            ins += ["-i", loop(music)]; fc += f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.24,afade=t=in:d=0.8[m];"
            mix = "[m]"
            for k, (w, t) in enumerate(lns):
                ins += ["-i", w]; ms = int(t * 1000)
                fc += f"[{n + 1 + k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.6[n{k}];"; mix += f"[n{k}]"
            D = 5 * n
            fc += f"{mix}amix=inputs={1 + len(lns)}:duration=first:normalize=0,atrim=0:{D},afade=t=out:st={D - 0.6}:d=0.6[au]"
            ff(ins + ["-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-t", str(D)] + ENC + [out])

        def bg(src):
            im = Image.open(src).convert('RGB'); w, h = im.size; k = max(720 / w, 1280 / h)
            im = im.resize((round(w * k), round(h * k))); W, Hh = im.size
            im = im.crop(((W - 720) // 2, (Hh - 1280) // 2, (W - 720) // 2 + 720, (Hh - 1280) // 2 + 1280))
            return ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(14))).enhance(0.55)

        def ctext(d, y, t, size, fill):
            f = ImageFont.truetype(FONT, size)
            while d.textlength(t, font=f) > 660 and size > 24:
                size -= 2; f = ImageFont.truetype(FONT, size)
            d.text(((720 - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill, stroke_width=3, stroke_fill=(30, 20, 10))
            return y + size * 1.25

        gold, white = (255, 210, 80), (255, 255, 255)
        card = [c.replace('{NAME}', NAME) for c in s['card']]
        im = bg('pics/s01.jpg'); d = ImageDraw.Draw(im); y = 470
        for i, c in enumerate(card):
            y = ctext(d, y + (10 if i else 0), c, 96 if NAME in c else (44 if len(c) < 8 else 72), gold if NAME in c else white)
        im.save('poster.png')
        im = bg('pics/s29.jpg'); d = ImageDraw.Draw(im); y = ctext(d, 380, f'A message for {NAME}', 40, gold) + 50
        ml = textwrap.wrap(st['message'], 18) or ['']
        for i, l in enumerate(ml):
            y = ctext(d, y, ('\u201c' if i == 0 else '') + l + ('\u201d' if i == len(ml) - 1 else ''), 60, white)
        if st['sign']:
            y = ctext(d, y + 30, st['sign'], 48, gold)
        hf = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 64)
        d.text(((720 - d.textlength('\u2665', font=hf)) / 2, y + 40), '\u2665', font=hf, fill=(255, 110, 120)); im.save('endmsg.png')
        bg('pics/s30.jpg').save('creditsbg.png')
        roll = [(c, 64 if NAME in c else 46, gold if NAME in c else white) for c in card] + [None, ('Starring', 34, gold), (NAME, 50, white), None,
                ('With', 34, gold)] + [(f, 46, white) for f in s['friends']] + [None, ('Narrated by', 34, gold), ('Evie', 46, white), None,
                ('Made with love for', 34, gold), (NAME, 50, white), None, None, ('Emma and Bailey', 40, white), ('doglovers.space', 34, gold)]
        Hh = 1280 + sum((l[1] * 1.35 if l else 70) for l in roll) + 700
        im = Image.new('RGBA', (720, int(Hh)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 1280
        for l in roll:
            if l is None:
                y += 70; continue
            y = ctext(d, y, l[0], l[1], l[2]) + l[1] * 0.1
        im.save('roll.png')

        C = lambda a, b: [f'cut/c{i:02d}.mp4' for i in range(a + 1, b + 1)]
        ins = []; fc = ""
        for i, c in enumerate(C(0, 6)):
            ins += ["-i", c]; fc += f"[{i}:v]trim=0:5,setpts=PTS-STARTPTS,{V}[v{i}];"
        fc += "".join(f"[v{i}]" for i in range(6)) + "concat=n=6:v=1:a=0,fade=t=in:d=0.8[v];[6:a]atrim=0:30,asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st=29.2:d=0.8[au]"
        ff(ins + ["-i", THEME, "-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-t", "30"] + ENC + ["seg/01.mp4"])
        ff(["-loop", "1", "-t", "5.5", "-i", "poster.png", "-i", "vo/v0.wav", "-i", MU + "1-berry-woods-theme.mp3", "-filter_complex",
            "[0:v]scale=720:1280,fps=24,setsar=1,format=yuv420p[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=300|300,volume=1.6[n];"
            "[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22[m];[n][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:5.5,afade=t=out:st=5:d=0.5[au]",
            "-map", "[v]", "-map", "[au]", "-t", "5.5"] + ENC + ["seg/02.mp4"])
        for p, (a, b) in enumerate(ST.LAYOUT[1:]):
            section(f"seg/{p + 3:02d}.mp4", C(a, b), s['music'][p], [(f"vo/v{2 * p + 1}.wav", 0.4), (f"vo/v{2 * p + 2}.wav", 15.4)])
        ff(["-loop", "1", "-t", "9", "-i", "endmsg.png", "-i", "vo/v9.wav", "-i", MU + "2-sleepy-berries.mp3", "-filter_complex",
            "[0:v]fps=24,setsar=1,format=yuv420p[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=600|600,volume=1.6[n];"
            "[2:a]atrim=10:19,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=0.22,afade=t=in:d=1[m];"
            "[n][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:9,afade=t=out:st=8.2:d=0.8[au]",
            "-map", "[v]", "-map", "[au]", "-t", "9"] + ENC + ["seg/07.mp4"])
        RH = Image.open('roll.png').height; D = 15
        ff(["-loop", "1", "-t", str(D), "-i", "creditsbg.png", "-loop", "1", "-t", str(D), "-i", "roll.png", "-i", THEME, "-filter_complex",
            f"[0:v]setsar=1[b];[1:v]format=rgba[r];[b][r]overlay=x=0:y='-(t/{D})*({RH}-1280)':shortest=1,fps=24,format=yuv420p,fade=t=out:st={D - 1}:d=1[v];"
            f"[2:a]atrim=15:30,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.5,afade=t=out:st={D - 1.5}:d=1.5[au]",
            "-map", "[v]", "-map", "[au]", "-t", str(D)] + ENC + ["seg/08.mp4"])
        open('list.txt', 'w').write("".join(f"file 'seg/{i:02d}.mp4'\n" for i in range(1, 9)))
        ff(["-f", "concat", "-safe", "0", "-i", "list.txt", "-map_metadata", "-1", "-c:v", "libx264", "-crf", "23", "-maxrate", "1800k",
            "-bufsize", "3600k", "-preset", "medium", "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
            "-movflags", "+faststart", "movie.mp4"])
    finally:
        os.chdir(d0)


# ---------- the run ----------
def run(key, cap, accept=()):
    st = State(key)
    for a in accept:
        if a not in st.get('pic_ok', []):
            st.setdefault('pic_ok', []).append(a); st.setdefault('pic_accepted_by_eye', []).append(a)
    st.save()
    if 'hero_look' not in st:
        stop('run "make_movie.py plan KEY" first and check the message card')
    s = ST.S[st['adventure']]
    for d in ('pics', 'cut', 'raw', 'vo', 'gifts'):
        os.makedirs(st.p(d), exist_ok=True)

    # 1. pictures, each checked
    pics = run_jobs(st, 'pics', [pic_spec(st, i) for i in range(30)], cap)
    for redo in (1, 2):
        bad = [l for l, j in pics.items() if j['status'] != 'done']
        todo = [l for l, j in pics.items() if j['status'] == 'done' and l not in st.get('pic_ok', [])]
        if todo:
            items = [{'n': l, 'images': ['https://sparkstudiosai.com/m/' + pics[l]['file']],
                      'prompt': expect(st, int(l[1:]) - 1) + ' Scene text: ' + hero_sub(st, s['scenes'][int(l[1:]) - 1][1], True)} for l in todo]
            res = vision(items, PIC_RULES)
            for l in todo:
                v = res.get(l)
                if v and v['pass']:
                    st.setdefault('pic_ok', []).append(l)
                else:
                    bad.append(l); say(f'picture {l} failed check: {v["problems"] if v else "not checked"}')
            st.save()
        if not bad:
            break
        if redo == 2:
            for l in bad:
                if pics[l]['status'] == 'done':
                    dl('https://sparkstudiosai.com/m/' + pics[l]['file'], st.p('pics', l + '.jpg'))
            stop('pictures still failing after one remake: ' + ', '.join(sorted(set(bad))) + f'. Look at them in {st.p("pics")}: '
                 'if one is really fine, run again with --accept sNN; if not, tell Joseph (a remake needs his OK past the cap).')
        pics.update(run_jobs(st, f'pics_redo{redo}', [pic_spec(st, int(l[1:]) - 1) for l in sorted(set(bad))], cap))
    for l, j in pics.items():
        if not os.path.exists(st.p('pics', l + '.jpg')):
            dl('https://sparkstudiosai.com/m/' + j['file'], st.p('pics', l + '.jpg'))
    say('PICTURES OK: 30 checked')

    # 2. clips
    clips = run_jobs(st, 'clips', [clip_spec(st, i, pics[f's{i + 1:02d}']['file']) for i in range(30)], cap)
    failed = [l for l, j in clips.items() if j['status'] != 'done']
    if failed:
        clips.update(run_jobs(st, 'clips_retry', [clip_spec(st, int(l[1:]) - 1, pics['s' + l[1:]]['file']) for l in failed], cap))
    for l, j in clips.items():
        out = st.p('cut', l + '.mp4')
        if j['status'] != 'done':
            push(st.p('pics', 's' + l[1:] + '.jpg'), out); continue
        if not os.path.exists(out):
            dl('https://sparkstudiosai.com/m/' + j['file'], st.p('raw', l + '.mp4')); normalize(st.p('raw', l + '.mp4'), out)

    # 3. cast check, remake once, then a slow push on the checked picture
    key_s, refs = share([st.p('pics', f's{i:02d}.jpg') for i in range(1, 31)])
    try:
        refs = {u.rsplit('/', 1)[1][:3]: u for u in refs}
        labels = [{'n': f'{i:02d}', 'ref': refs[f's{i:02d}'], 'action': hero_sub(st, s['scenes'][i - 1][1], True)} for i in range(1, 31)]
        if 'cast_done' not in st:
            bad = cast_check(st, labels, [])
            if bad and 'clips_fix' not in st:
                fix = run_jobs(st, 'clips_fix', [clip_spec(st, int(n) - 1, pics[f's{n}']['file']) for n in sorted(bad)], cap)
                for n in sorted(bad):
                    j = fix[f'c{n}']
                    if j['status'] == 'done':
                        dl('https://sparkstudiosai.com/m/' + j['file'], st.p('raw', f'c{n}.mp4')); normalize(st.p('raw', f'c{n}.mp4'), st.p('cut', f'c{n}.mp4'))
                st['clips_fix'] = sorted(bad); st.save()
                bad = cast_check(st, labels, sorted(bad))
            for n in sorted(bad):
                push(st.p('pics', f's{n}.jpg'), st.p('cut', f'c{n}.mp4')); say(f'c{n}: slow push on its picture')
            if bad and cast_check(st, labels, sorted(bad)):
                stop('cast check still failing after the picture push; look at those clips')
            st['cast_done'] = True; st['pushed'] = sorted(bad); st.save()
    finally:
        unshare(key_s)
    say('CLIPS OK: cast check passed on all 30')

    # 4. narration: one creation per line, heard back and timed
    L = lines(st); limit = [5.0] + [14.2] * 8 + [8.2]
    spec = [{'label': f'v{i}', 'tool': 'voice', 'model': 'speech', 'voice': 'evie', 'prompt': t} for i, t in enumerate(L)]
    vo = run_jobs(st, 'voice', spec, cap)
    skip = set(re.findall(r"[a-z']+", (st['name'] + ' ' + st['sign']).lower()))
    for attempt in (1, 2):
        bad = []
        for i, t in enumerate(L):
            j = vo[f'v{i}']; w = st.p('vo', f'v{i}.wav')
            if j['status'] != 'done':
                bad.append(i); continue
            if attempt == 2 or not os.path.exists(w):
                dl('https://sparkstudiosai.com/m/' + j['file'], st.p('raw', f'v{i}.mp3'))
                ff(['-i', st.p('raw', f'v{i}.mp3'), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB', '-ar', '48000', w])
            a, b = words(t, skip), words(heard(w), skip)
            ratio = difflib.SequenceMatcher(None, a, b).ratio()
            if ratio < 0.85 or dur(w) > limit[i]:
                bad.append(i); say(f'line {i}: match {ratio:.2f}, {dur(w):.1f}s (limit {limit[i]})')
        if not bad:
            break
        if attempt == 2:
            stop('narration lines still wrong after one remake: ' + str(bad) + ' (shorten the line in stories.py or the message)')
        vo.update(run_jobs(st, 'voice_redo', [spec[i] for i in bad], cap))
    say('NARRATION OK: 10 lines heard back and timed')

    # 5. gifts: posters starring the child, in both styles (Joseph, 2026-12-31: "Add both version posters cartoon and real free"):
    # the two poster scenes from the movie plus the same two scenes created in the other style, then the coloring book
    a, b = POSTERS[st['adventure']]
    other = 'real' if st['style'] == 'cartoon' else 'cartoon'
    alt_st = dict(st, style=other)
    alt = run_jobs(st, 'posters_alt', [dict(pic_spec(alt_st, i), label=f'a{i}') for i in (a, b)], cap)
    files = {f'u{i}': pics[f's{i + 1:02d}']['file'] for i in (a, b)}
    files.update({f'x{i}': alt[f'a{i}']['file'] for i in (a, b) if alt[f'a{i}']['status'] == 'done'})
    up = run_jobs(st, 'posters', [{'label': l, 'tool': 'upscale', 'model': 'crisp', 'prompt': 'Upscale',
                                   'photo': 'https://sparkstudiosai.com/m/' + fl} for l, fl in files.items()], cap)
    src = []
    for l, fl in files.items():
        j = up.get(l, {}); f = st.p('gifts', f'{l}.img')
        dl('https://sparkstudiosai.com/m/' + (j['file'] if j.get('status') == 'done' else fl), f)
        src.append(f)
    if len(src) < 4:
        say(f'POSTERS: only {len(src)} of 4 (an other-style picture failed); remake it before delivery if you can')
    wl = lambda i: 'with ' + (', '.join(['Emma', 'Bailey']) + ' and ' + s['friends'][-1].split()[-1] if [t for t in who(s['scenes'][i][0]) if t in s['refs']] else 'Emma and Bailey')
    subprocess.run([sys.executable, H + '/poster_scene.py', st['name'], '|'.join(wl(int(l[1:])) for l in files), st.p('gifts', 'posters.pdf')] + src, check=True)
    cb = importlib.util.spec_from_file_location('cb', H + '/coloring-book.py'); cbm = importlib.util.module_from_spec(cb); cb.loader.exec_module(cbm)
    scenes = ['HERO, Emma and Bailey waving happily under a berry tree'] + cbm.PAGES[st['adventure']]
    extra = ['Pip'] if st['adventure'] == 'dinosaur' else []
    pg = run_jobs(st, 'coloring', [{'label': f'p{i:02d}', 'tool': 'image', 'model': 'gptimg', 'shape': 'tall', 'chars': [vault(st), 'Emma and Bailey'] + extra,
                                    'prompt': cbm.PAGE_PROMPT.format(scene=(lambda x: x[0].upper() + x[1:])(hero_sub(st, sc)) + '. ' + (DRESS[st['hero_kid']] if nkids(st) == 1 else DRESS['many']) + s.get('outfit', ''))} for i, sc in enumerate(scenes)], cap)
    pages = []
    for i in range(len(scenes)):
        j = pg[f'p{i:02d}']
        if j['status'] == 'done':
            f = st.p('gifts', f'p{i:02d}.img'); dl('https://sparkstudiosai.com/m/' + j['file'], f); pages.append(f)
    if len(pages) < 18:
        stop(f'only {len(pages)} coloring pages came back')
    subprocess.run([sys.executable, H + '/coloring-book.py', st['name'], st.p('gifts', 'coloring.pdf')] + pages +
                   ['--font', H + '/fonts/LuckiestGuy.ttf'], check=True)
    say(f'GIFTS OK: {len(src)} posters (Cartoon and Real), {len(pages)}-page coloring book')

    # 6. the movie, qa.py and contact sheets
    build(st)
    q = subprocess.run([sys.executable, R + '/tools/video-qa/qa.py', st.p('movie.mp4'), '--expect-motion'], cwd=st.dir,
                       capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=2400).stdout
    open(st.p('qa.txt'), 'w').write(q); say(q[-1200:])
    if 'QA PASS' not in q:
        stop('qa.py did not pass (see qa.txt)')
    os.makedirs(st.p('fr'), exist_ok=True)
    ff(['-i', st.p('movie.mp4'), '-vf', 'fps=1/2.5,scale=150:-1', st.p('fr', 'f%03d.jpg')])
    fr = sorted(os.listdir(st.p('fr')))
    for g in range(0, len(fr), 40):
        lab = []
        for f in fr[g:g + 40]:
            lab += ['-label', f'{(int(f[1:4]) - 1) * 2.5:.0f}s', st.p('fr', f)]
        subprocess.run(['montage'] + lab + ['-tile', '10x4', '-geometry', '+2+2', '-pointsize', '11', st.p(f'sheet{g // 40 + 1}.jpg')], check=True)
    st['built'] = True; st.save()
    say(f'Spent {st["spent"]} credits (${st["spent"] / 100:.2f}). Slow pushes used for: {", ".join(st.get("pushed", [])) or "none"}.')
    say(f'LOOK: open {st.p("sheet1.jpg")} (and sheet2) frame by frame, the posters ({st.p("gifts", "posters-1.jpg")}, -2.jpg) '
        f'and the coloring book. Then: make_movie.py deliver {key}')


def deliver(key):
    st = State(key)
    if not st.get('built'):
        stop('the movie is not built yet')
    W = tempfile.mkdtemp()
    names = {'coloring': 'gifts/coloring.pdf', 'poster': 'gifts/posters.pdf', 'movie': 'movie.mp4'}
    files = []
    for kind, f in names.items():
        t = os.path.join(W, f'mv_{key}_{kind}{os.path.splitext(f)[1]}'); subprocess.run(['cp', st.p(f), t], check=True); files.append(t)
    env = dict(os.environ, UPDIR=TMP, NODE_USE_ENV_PROXY='1', NODE_EXTRA_CA_CERTS='/root/.ccr/ca-bundle.crt')
    subprocess.run(['node', R + '/tools/cpanel/upload.mjs'] + files, env=env, capture_output=True, check=True)
    subprocess.run(['rm', '-r', W])
    body = r'''$k = '%s'; $tmp = '%s'; $api = 'https://doglovers.space/movie/admin/api.php';
$admin = trim((string)@file_get_contents('/home1/thrypjmy/movie-orders/admin.key')); $out = [];
foreach ([['coloring', "$tmp/mv_{$k}_coloring.pdf", 'application/pdf'], ['poster', "$tmp/mv_{$k}_poster.pdf", 'application/pdf'], ['movie', "$tmp/mv_{$k}_movie.mp4", 'video/mp4']] as [$kind, $f, $mime]) {
  if (!is_file($f)) { $out[] = "$kind missing"; break; }
  $ch = curl_init($api); curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 600,
    CURLOPT_HTTPHEADER => ['X-Admin-Key: ' . $admin], CURLOPT_COOKIE => 'humans_21909=1',
    CURLOPT_POSTFIELDS => ['a' => 'upload', 'k' => $k, 'kind' => $kind, 'notify' => '0', 'file' => new CURLFile($f, $mime)]]);
  $r = json_decode((string)curl_exec($ch), true) ?: []; $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  $out[] = "$kind: HTTP $code, status " . ($r['status'] ?? '?') . ', emailed ' . (!empty($r['emailed']) ? 'yes' : 'no');
  if ($code !== 200) break; @unlink($f);
}
echo 'JSON:', json_encode($out), "\n";''' % (key, TMP)
    for line in server(body):
        say(line)
    r = subprocess.run(['bash', H + '/auto.sh', 'unhero', key], cwd=R, capture_output=True, text=True).stdout.strip()
    say(r)
    st['delivered'] = True; st.save()
    say('Sent for Joseph\'s approval (Review / Approve / Redo email). The customer gets it only after he presses Approve.')


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('plan', 'run', 'deliver'):
        sys.exit(__doc__)
    cmd, key = sys.argv[1], sys.argv[2]
    if not re.fullmatch(r'[A-Za-z0-9]{10,40}', key):
        sys.exit('bad order key')
    opts = {}
    a = sys.argv[3:]
    for i in range(0, len(a) - 1, 2):
        opts[a[i].lstrip('-')] = a[i + 1]
    if cmd == 'plan':
        plan(key, opts)
    elif cmd == 'run':
        run(key, int(opts.get('cap', 3000)), [x for x in opts.get('accept', '').split(',') if re.fullmatch(r's\d\d', x)])
    else:
        deliver(key)
