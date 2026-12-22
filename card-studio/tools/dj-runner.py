#!/usr/bin/env python3
"""Card Designer runner (Design Agents Plan, Phase 1): one Managed Agents session per card job.

  python3 -I tools/dj-runner.py run <job folder> [--exclude <example card>] [--cap 10]
      Design one card from a local job folder (job.json + uploads/ [+ notes.md, previous/]).
      Results land in <job folder>/agent-v<n>/ (card.zip, screenshots, summary.md, checker.jsonl, result.json).
      Used for the Phase 1 gate (gate/<card>/) and by `live` below.

  python3 -I tools/dj-runner.py live [--dry-run]
      For every queued job whose service is switched on (DJ_AGENTS_ON in portal/design-jobs.php): claim it
      (status -> working), pull it, run the designer, and send the draft to Admin -> Designs (status -> review).
      Joseph approves every draft; nothing is published or emailed to the customer.

Needs ANTHROPIC_API_KEY (environment variable of the clipnow.vip cloud environment, never in a file) and, for
`live`, CPANEL_USER / CPANEL_TOKEN. Agent + environment ids come from agents/managed-agents.json (setup.py).
Budget: a hard Managed Agents session budget = DJ_CAP ($10 card) — the session pauses at the cap.
"""
import argparse, io, json, os, re, subprocess, sys, tarfile, time, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDS = os.path.join(ROOT, "agents", "managed-agents.json")
RUBRIC = os.path.join(ROOT, "agents", "rules-checker", "card-rubric.md")
# Customer example cards, the PLAYBOOK and art templates are private (this repo is public): tools/fetch-private.py
# downloads them from the server into PLAYBOOK.md, art-templates/, cards/pages-dev/ and private.json (all git-ignored).
PRIVATE = json.load(open(os.path.join(ROOT, "private.json"))) if os.path.exists(os.path.join(ROOT, "private.json")) else {}
EXAMPLES = PRIVATE.get("examples", [])
KIT_EXAMPLES = 5                       # examples per session (was 3; Joseph 2026-11-24: more of our finished cards to learn from)
CAP = {"card": 10.0}                   # mirrors DJ_CAP in portal/design-jobs.php
PLAYBOOK_SECTIONS = ("1", "7", "10", "11", "12", "13", "14", "15", "32", "33", "40", "41", "50", "57")  # card rules + layouts
OWN_SECTION = PRIVATE.get("own_section", {})  # never hand a gate card its own build notes
MODELS = os.path.join(ROOT, "agents", "card-designer", "models")   # photo-fix.py models (not in the Drive bundle: re-downloaded)
MODEL_URLS = {"FSRCNN_x2.pb": "https://raw.githubusercontent.com/Saafke/FSRCNN_Tensorflow/master/models/FSRCNN_x2.pb",
              "FSRCNN_x4.pb": "https://raw.githubusercontent.com/Saafke/FSRCNN_Tensorflow/master/models/FSRCNN_x4.pb",
              "u2netp.onnx": "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx"}
SKIP_EXT = {".vcf"}                    # never hand another customer's contact file to the agent


def client():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set in this session.")
    import anthropic
    return anthropic.Anthropic()


def ids():
    if not os.path.exists(IDS):
        sys.exit("Run agents/card-designer/setup.py first.")
    return json.load(open(IDS))


def playbook_excerpt(exclude=()):
    text = open(os.path.join(ROOT, "PLAYBOOK.md")).read()
    parts = re.split(r"(?m)^(?=## \d+\.)", text)
    keep = [p for p in parts if re.match(r"## (\d+)\.", p) and re.match(r"## (\d+)\.", p).group(1) in PLAYBOOK_SECTIONS
            and re.match(r"## (\d+)\.", p).group(1) not in {OWN_SECTION.get(e) for e in exclude}]
    return ("# Card rules (from the App Planet PLAYBOOK)\n\n" + "\n".join(keep)).encode()


def ensure_models():
    import urllib.request
    os.makedirs(MODELS, exist_ok=True)
    for name, url in MODEL_URLS.items():
        p = os.path.join(MODELS, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve(url, p)
    return sorted(MODEL_URLS)


def brandfetch(job, log=print):
    """Customer's real logo / colors / fonts from their website (Brandfetch Brand API).
    The API key is a network secret on the clipnow.vip environment: the proxy injects it, so it is never in a file."""
    import urllib.request, urllib.parse
    site = (job.get("inputs") or {}).get("Website", "") or ""
    m = re.search(r"([a-z0-9-]+(\.[a-z0-9-]+)+)", site.lower().replace("https://", "").replace("http://", ""))
    if not m or site.strip().startswith("("):
        return []
    domain = re.sub(r"^www\.", "", m.group(1))
    try:
        req = urllib.request.Request(f"https://api.brandfetch.io/v2/brands/{urllib.parse.quote(domain)}",
                                     headers={"Authorization": "Bearer proxy-injected", "User-Agent": "card-runner"})
        d = json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        log(f"  brandfetch: no data for {domain} ({e})"); return []
    brand = {"domain": domain, "name": d.get("name"),
             "colors": [{"hex": c.get("hex"), "type": c.get("type")} for c in d.get("colors") or []],
             "fonts": [{"name": f.get("name"), "type": f.get("type"), "origin": f.get("origin")} for f in d.get("fonts") or []],
             "logos": []}
    files = []
    for i, lg in enumerate(d.get("logos") or []):
        for fm in lg.get("formats") or []:
            if fm.get("format") not in ("png", "svg", "jpeg", "webp") or not fm.get("src"):
                continue
            name = f"{lg.get('type', 'logo')}-{lg.get('theme') or 'any'}-{i}.{fm['format'].replace('jpeg', 'jpg')}"
            try:
                data = urllib.request.urlopen(urllib.request.Request(fm["src"], headers={"User-Agent": "card-runner"}), timeout=30).read()
            except Exception:
                continue
            files.append((name, data)); brand["logos"].append({"file": f"brand/{name}", "type": lg.get("type"), "theme": lg.get("theme")})
            break
    files.append(("brand.json", json.dumps(brand, indent=1).encode()))
    log(f"  brandfetch: {domain}: {len(brand['colors'])} colors, {len(brand['fonts'])} fonts, {len(brand['logos'])} logos")
    return files


def _http(url, headers=None, data=None, timeout=30):
    import urllib.request
    h = {"User-Agent": "card-runner"}; h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout).read()


def _city(job):
    addr = (job.get("inputs") or {}).get("Address", "") or ""
    m = re.search(r",\s*([A-Za-z .'-]+),\s*[A-Z]{2}\b", addr)
    return m.group(1).strip() if m else ""


def places(job, log=print):
    """Google Places (New): the business's own Google listing -> photos, hours, rating, address, Maps link.
    Key = network secret for places.googleapis.com (X-Goog-Api-Key, injected by the proxy; never in a file)."""
    inp = job.get("inputs") or {}
    biz = (inp.get("Business") or "").strip()
    if not biz or biz.startswith("("):
        return []
    q = " ".join(x for x in (biz, inp.get("Address", "") or _city(job) or "Georgia") if x)
    fields = ("places.displayName,places.formattedAddress,places.regularOpeningHours.weekdayDescriptions,places.rating,"
              "places.userRatingCount,places.websiteUri,places.nationalPhoneNumber,places.googleMapsUri,places.photos")
    try:
        d = json.loads(_http("https://places.googleapis.com/v1/places:searchText",
                             {"X-Goog-Api-Key": "proxy-injected", "X-Goog-FieldMask": fields, "Content-Type": "application/json"},
                             json.dumps({"textQuery": q, "pageSize": 1}).encode()))
    except Exception as e:
        log(f"  places: lookup failed ({e})"); return []
    pl = (d.get("places") or [None])[0]
    if not pl:
        log("  places: no Google listing found"); return []
    name = (pl.get("displayName") or {}).get("text", "")
    words = lambda t: set(re.findall(r"[a-z0-9]{3,}", t.lower())) - {"llc", "inc", "the", "and", "company"}
    if not words(biz) & words(name):
        log(f"  places: best match '{name}' is not '{biz}', skipped"); return []
    out = {"name": name, "address": pl.get("formattedAddress"), "phone": pl.get("nationalPhoneNumber"),
           "website": pl.get("websiteUri"), "maps_link": pl.get("googleMapsUri"), "rating": pl.get("rating"),
           "reviews": pl.get("userRatingCount"), "hours": (pl.get("regularOpeningHours") or {}).get("weekdayDescriptions"),
           "photos": []}
    files = []
    for i, ph in enumerate((pl.get("photos") or [])[:4]):
        try:
            uri = json.loads(_http(f"https://places.googleapis.com/v1/{ph['name']}/media?maxWidthPx=1600&skipHttpRedirect=true",
                                   {"X-Goog-Api-Key": "proxy-injected"}))["photoUri"]
            fn = f"place-{i + 1}.jpg"; files.append((fn, _http(uri)))
            out["photos"].append({"file": f"places/{fn}", "credit": ", ".join(a.get("displayName", "") for a in ph.get("authorAttributions") or [])})
        except Exception:
            continue
    files.append(("places.json", json.dumps(out, indent=1, ensure_ascii=False).encode()))
    log(f"  places: {name}: {len(out['photos'])} photos, rating {out['rating']}, hours {'yes' if out['hours'] else 'no'}")
    return files


STOCK_ON = False   # Pexels is not issuing new API keys (Joseph, 2026-11-24); turn on once a key is saved for api.pexels.com
STOCK_TOPICS = [(r"realt|real estate|broker|home|propert", "luxury home exterior twilight"),
                (r"security|protect|surveil|guard|police|sheriff|law enforcement", "city skyline at night"),
                (r"law|attorney|legal", "modern office interior"), (r"beauty|salon|hair|nail|lash|spa", "luxury salon interior"),
                (r"food|restaurant|cater|chef|bakery", "elegant restaurant interior"), (r"fitness|gym|trainer", "modern gym interior"),
                (r"tax|account|financ|insur|bank", "modern office skyline"), (r"church|ministry|pastor", "church interior light"),
                (r"car|auto|truck|transport|logistic", "highway at night city lights")]


def stock(job, log=print):
    """Pexels stock photos (free licence) as backup backgrounds, for orders without good photos of their own.
    Key = network secret for api.pexels.com (injected by the proxy; never in a file)."""
    import urllib.parse
    inp = job.get("inputs") or {}
    text = " ".join(str(inp.get(k, "")) for k in ("Business", "Title", "Services", "Notes"))
    topic = next((t for rx, t in STOCK_TOPICS if re.search(rx, text, re.I)), "elegant abstract dark gold background")
    city = _city(job)
    queries = [f"{city} skyline" if city else "Atlanta skyline", topic]
    files, meta = [], []
    for qi, q in enumerate(queries):
        try:
            d = json.loads(_http(f"https://api.pexels.com/v1/search?query={urllib.parse.quote(q)}&per_page=3&orientation=portrait",
                                 {"Authorization": "proxy-injected"}))
        except Exception as e:
            log(f"  pexels: '{q}' failed ({e})"); continue
        for i, ph in enumerate(d.get("photos") or []):
            try:
                fn = f"stock-{qi + 1}{'abc'[i]}.jpg"; files.append((fn, _http(ph["src"]["large2x"])))
                meta.append({"file": f"stock/{fn}", "query": q, "alt": ph.get("alt"), "photographer": ph.get("photographer"),
                             "source": ph.get("url")})
            except Exception:
                continue
    if meta:
        files.append(("stock.json", json.dumps(meta, indent=1, ensure_ascii=False).encode()))
    log(f"  pexels: {len(meta)} stock photos ({', '.join(queries)})")
    return files


def build_kit(exclude):
    """kit.tar.gz: tools, art templates, a few finished example cards (never the one being rebuilt)."""
    buf = io.BytesIO()
    picks = [e for e in EXAMPLES if e not in exclude and os.path.isdir(os.path.join(ROOT, "cards", "pages-dev", e))]
    # always one luxury-layout and one live-luxury example when available
    order = [e for e in PRIVATE.get("luxury_first", []) if e in picks] + picks
    chosen = list(dict.fromkeys(order))[:KIT_EXAMPLES]
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        t.add(os.path.join(ROOT, "tools", "add-day-night.py"), "tools/add-day-night.py")
        t.add(os.path.join(ROOT, "tools", "add-home-sheet.py"), "tools/add-home-sheet.py")
        t.add(os.path.join(ROOT, "tools", "photo-fix.py"), "tools/photo-fix.py")
        for m in ensure_models():
            t.add(os.path.join(MODELS, m), f"models/{m}")
        t.add(os.path.join(ROOT, "cards", "pages-dev", "app-planet-card", "ap-card.js"), "ap-card.js")
        for f in sorted(os.listdir(os.path.join(ROOT, "art-templates"))):
            if not any(f.startswith(x.split("-")[0]) for x in exclude):
                t.add(os.path.join(ROOT, "art-templates", f), f"art-templates/{f}")
        for ex in chosen:
            d = os.path.join(ROOT, "cards", "pages-dev", ex)
            for f in sorted(os.listdir(d)):
                if os.path.splitext(f)[1].lower() not in SKIP_EXT:
                    t.add(os.path.join(d, f), f"examples/{ex}/{f}")
        info = tarfile.TarInfo("PLAYBOOK-cards.md"); data = playbook_excerpt(exclude); info.size = len(data)
        t.addfile(info, io.BytesIO(data))
    return buf.getvalue(), chosen


def upload(c, name, data):
    return c.files.upload(file=(name, data)).id


def next_version(job_dir):
    n = [int(m.group(1)) for f in os.listdir(job_dir) if (m := re.fullmatch(r"agent-v(\d+)", f))]
    return max(n, default=0) + 1


def run(job_dir, exclude=(), cap=None, log=print):
    c, cfg = client(), ids()
    job = json.load(open(os.path.join(job_dir, "job.json")))
    cap = cap or CAP.get(job.get("service", "card"), 10.0)
    kit, chosen = build_kit(set(exclude))
    resources = [{"type": "file", "file_id": upload(c, "kit.tar.gz", kit), "mount_path": "/kit.tar.gz"}]
    for sub in ("", "uploads", "previous"):
        d = os.path.join(job_dir, sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p) and (sub or f in ("job.json", "notes.md")):
                resources.append({"type": "file", "file_id": upload(c, f, open(p, "rb").read()),
                                  "mount_path": f"/job/{sub + '/' if sub else ''}{f}"})
    for name, data in brandfetch(job, log):
        resources.append({"type": "file", "file_id": upload(c, name, data), "mount_path": f"/job/brand/{name}"})
    if not os.path.exists(os.path.join(job_dir, "notes.md")):   # first design only; a revision keeps what it had
        for folder, fn in (("places", places),) + ((("stock", stock),) if STOCK_ON else ()):
            for name, data in fn(job, log):
                resources.append({"type": "file", "file_id": upload(c, name, data), "mount_path": f"/job/{folder}/{name}"})
    rubric = open(RUBRIC).read()
    desc = (f"Design the digital business card for this order: {job.get('title') or job.get('inputs', {}).get('Business', '')}. "
            "The order is in /mnt/session/uploads/job/ and our kit in /mnt/session/uploads/kit.tar.gz. "
            "Follow your instructions and hand in the files listed under 'What you deliver' in /mnt/session/outputs/.")
    if os.path.exists(os.path.join(job_dir, "notes.md")):
        desc += " This is a revision: do exactly what job/notes.md asks, starting from job/previous/."
    session = c.beta.sessions.create(
        agent=cfg["card_designer_agent_id"],   # latest version
        environment_id=cfg["environment_id"],
        title=f"Card: {job.get('title') or job.get('id', 'job')}"[:120],
        resources=resources,
        budget={"type": "limit", "max_list_cost": {"amount": str(int(round(cap * 100))), "currency": "USD"}},
        metadata={"job": str(job.get("id", ""))[:64], "service": "card"},
    )
    log(f"session {session.id} (cap ${cap:.2f}, examples: {', '.join(chosen)})")
    c.beta.sessions.events.send(session_id=session.id, events=[{
        "type": "user.define_outcome", "description": desc,
        "rubric": {"type": "text", "content": rubric}, "max_iterations": 3}])
    return fetch(job_dir, session.id, cap, log, chosen)


def wait(c, sid, log=print):
    """Follow the session until the agent AND the grader are done. The event stream can close
    between grader rounds, so poll the event list instead of trusting one stream."""
    seen, outcome, after = set(), [], None
    while True:
        evs = list(c.beta.sessions.events.list(session_id=sid, limit=1000))
        done = False
        for ev in evs:
            if ev.id in seen:
                continue
            seen.add(ev.id)
            t = ev.type
            if t == "span.outcome_evaluation_end":
                outcome.append({"iteration": ev.iteration, "result": ev.result, "explanation": ev.explanation})
                log(f"  grader round {ev.iteration + 1}: {ev.result}")
            elif t in ("agent.tool_use", "agent.mcp_tool_use") and getattr(ev, "evaluated_permission", None) == "ask":
                c.beta.sessions.events.send(session_id=sid, events=[   # unattended: refuse anything not auto-cleared
                    {"type": "user.tool_confirmation", "tool_use_id": ev.id, "result": "deny"}])
            elif t == "session.error":
                log(f"  error: {getattr(ev, 'error', ev)}")
        s = c.beta.sessions.retrieve(sid)
        last = outcome[-1]["result"] if outcome else None
        if s.status == "terminated" or (s.status == "idle" and (last not in (None, "needs_revision") or len(outcome) >= 3)):
            return s, outcome
        if s.status == "idle" and not outcome and any(e.type == "session.status_idle" for e in evs[-3:]):
            # idle with no grade at all: give it one more look, then stop
            time.sleep(20)
            if c.beta.sessions.retrieve(sid).status == "idle" and not any(
                    e.type.startswith("span.outcome") for e in c.beta.sessions.events.list(session_id=sid, limit=1000)):
                return s, outcome
        time.sleep(20)


def fetch(job_dir, sid, cap=10.0, log=print, chosen=()):
    c = client()
    s, outcome = wait(c, sid, log)
    lc = getattr(getattr(s, "usage", None), "list_cost", None)
    cost = round(float(lc.amount) / 100, 2) if lc is not None else None
    out = os.path.join(job_dir, f"agent-v{next_version(job_dir)}")
    os.makedirs(out, exist_ok=True)
    files = []
    for _ in range(5):
        files = [f for f in c.beta.files.list(scope_id=sid, betas=["managed-agents-2026-04-01"])
                 if getattr(f, "downloadable", True)]   # our own uploads are listed too but can't be downloaded
        if files:
            break
        time.sleep(3)
    for f in files:
        name = os.path.basename(f.filename)
        c.files.download(f.id).write_to_file(os.path.join(out, name))
    if os.path.exists(os.path.join(out, "card.zip")):
        with zipfile.ZipFile(os.path.join(out, "card.zip")) as z:
            for m in z.namelist():   # refuse paths that leave the folder
                if m.startswith("/") or ".." in m.split("/"):
                    sys.exit(f"bad path in card.zip: {m}")
            z.extractall(os.path.join(out, "card"))
    result = {"session": sid, "cost_usd": cost, "cap_usd": cap, "outcome": outcome,
              "files": sorted(os.listdir(out)), "examples": list(chosen)}
    json.dump(result, open(os.path.join(out, "result.json"), "w"), indent=1)
    log(f"  {len(files)} files -> {out}  cost ${cost}")
    return out, result


# ---------- live mode: Admin -> Designs <-> Managed Agents ----------
def live(dry):
    if not PRIVATE:
        sys.exit("Private card files are missing: run  python3 -I tools/fetch-private.py  first.")
    import importlib.util   # dj-pull.py has a hyphen in its name: load it by path
    spec = importlib.util.spec_from_file_location("djpull", os.path.join(ROOT, "tools", "dj-pull.py"))
    djpull = importlib.util.module_from_spec(spec); spec.loader.exec_module(djpull)
    tok = djpull.token()
    queued = json.loads(djpull.get(tok, {"list": "queued"}) or b"[]")
    print(f"{len(queued)} queued job(s) for switched-on agents")
    for item in queued:
        jid = item["id"]
        if item.get("service") != "card":
            print(f"  {jid}: {item.get('service')} has no runner yet, skipped"); continue
        if dry:
            print(f"  would design {jid}: {item.get('title')}"); continue
        if json.loads(djpull.get(tok, {"claim": jid}) or b"{}").get("ok") is not True:
            print(f"  {jid}: already claimed or no longer queued"); continue
        sys.argv = ["dj-pull.py", jid]; djpull.main()
        job_dir = os.path.join(ROOT, "jobs", jid)
        if item.get("status") == "sent_back":   # Joseph's Send Back note: revise the last draft (2026-11-24)
            import shutil
            pj = json.load(open(os.path.join(job_dir, "job.json")))
            note = (pj.get("notes") or [{}])[-1].get("note", "")
            with open(os.path.join(job_dir, "notes.md"), "w") as f:
                f.write("# Joseph's Send Back note\n\n" + note + "\n\nDo exactly this, starting from job/previous/. Change nothing else.\n")
            prev = os.path.join(job_dir, "previous"); shutil.rmtree(prev, ignore_errors=True); os.makedirs(prev)
            drafts = sorted((d for d in os.listdir(job_dir) if re.fullmatch(r"draft-v\d+", d)), key=lambda d: int(d[7:]))
            if drafts:
                for f in os.listdir(os.path.join(job_dir, drafts[-1])):
                    shutil.copy(os.path.join(job_dir, drafts[-1], f), prev)
            print(f"  {jid}: revision with note: {note[:120]}")
        try:
            out, res = run(job_dir)
        except Exception as e:   # hand it back to the queue's owner, never leave it stuck in "working"
            djpull.get(tok, {"fail": jid, "why": str(e)[:200]}); print(f"  {jid}: failed: {e}"); continue
        send = [os.path.join(out, f) for f in ("night.png", "day.png", "se-night.png", "preview.jpg", "invite.jpg", "card.zip")
                if os.path.exists(os.path.join(out, f)) and os.path.getsize(os.path.join(out, f)) <= 2_000_000]
        summary = open(os.path.join(out, "summary.md")).read() if os.path.exists(os.path.join(out, "summary.md")) else ""
        if os.path.exists(os.path.join(out, "missing.md")):
            summary = "NEEDS INFO FROM THE CUSTOMER:\n" + open(os.path.join(out, "missing.md")).read()
        checks = []
        if os.path.exists(os.path.join(out, "checker.jsonl")):
            for line in open(os.path.join(out, "checker.jsonl")):
                try:
                    r = json.loads(line); checks.append(f"{r['rule']}:{'pass' if r.get('pass') else 'fail'}")
                except Exception:
                    pass
        last = res["outcome"][-1]["result"] if res["outcome"] else "no grade"
        checks.append(f"Rules Checker (grader): {last}:{'pass' if last == 'satisfied' else 'fail'}")
        cmd = [sys.executable, "-I", os.path.join(ROOT, "tools", "dj-push.py"), jid, "--by", "agent",
               "--cost", str(res["cost_usd"] or 0), "--summary", summary[:1900] or "Card designed by the Card Designer."]
        for ch in checks:
            cmd += ["--check", ch]
        subprocess.run(cmd + send, check=False)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run"); r.add_argument("job_dir"); r.add_argument("--exclude", action="append", default=[])
    r.add_argument("--cap", type=float)
    fe = sp.add_parser("fetch"); fe.add_argument("job_dir"); fe.add_argument("session_id")
    lv = sp.add_parser("live"); lv.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.job_dir, a.exclude, a.cap)
    elif a.cmd == "fetch":
        fetch(a.job_dir, a.session_id)
    else:
        live(a.dry_run)


if __name__ == "__main__":
    main()
