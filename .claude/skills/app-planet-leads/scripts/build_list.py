#!/usr/bin/env python3
"""Lead Finder: turn leads.json into the lead list (lead-list.html + lead-list.csv).

  python3 build_list.py FOLDER

Each lead carries a "source": {platform, kind, author, author_url, url, posted, text, on},
copied from the page. Every quote is checked against that text; if one doesn't match,
nothing is written and the problems are listed.
"""

import csv
import datetime as dt
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

NAMES = {"tiktok": "TikTok", "instagram": "Instagram", "facebook": "Facebook", "youtube": "YouTube"}
ORDER = ["instagram", "tiktok", "facebook", "youtube"]
LABELS = [("problem", "Biggest problem"), ("wish", "What they wish they had"), ("objection", "What's stopping them")]


def die(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(2)


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except json.JSONDecodeError as e:
        die("%s is not valid JSON: %s" % (path, e))


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("…", "...").replace("—", "-").replace("–", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def clean_quote(q):
    q = (q or "").strip()
    q = re.sub(r'^["\'“‘]+|["\'”’]+$', "", q).strip()
    q = re.sub(r"^(\.\.\.|…)\s*|\s*(\.\.\.|…)$", "", q).strip()
    return q


def as_list(v):
    if v is None:
        return []
    if isinstance(v, str):
        return [v] if v.strip() else []
    return [x for x in v if isinstance(x, str) and x.strip()]


def main():
    if len(sys.argv) != 2:
        die("usage: python3 build_list.py FOLDER")
    folder = Path(sys.argv[1])
    data = load(folder / "leads.json")
    if not data:
        die("Can't find %s" % (folder / "leads.json"))
    cands = {c["id"]: c for c in (load(folder / "candidates.json", []) or [])}
    state = load(folder / "state.json", {}) or {}
    biz = data.get("business") or {}

    problems, rows, seen = [], [], {}
    for i, lead in enumerate(data.get("leads") or [], 1):
        tag = lead.get("candidate") or "lead %d" % i
        src = cands.get(lead.get("candidate")) if lead.get("candidate") else None
        if lead.get("candidate") and not src:
            problems.append("%s: no candidate with that id in candidates.json" % tag)
            continue
        if not src:
            src = lead.get("source") or {}
            if not src.get("text") or not src.get("url"):
                problems.append("%s: needs a candidate id (or a source with text and url)" % tag)
                continue
        platform = (src.get("platform") or "").lower()
        if platform not in NAMES:
            problems.append("%s: unknown platform %r" % (tag, platform))
            continue
        who = (platform, (src.get("author") or "").lower())
        if who[1] and who in seen:
            print("note: %s %s appears twice (%s and %s); keeping the first" % (NAMES[platform], src.get("author"), seen[who], tag))
            continue
        seen[who] = tag
        ntext = norm(src.get("text"))
        quotes = {}
        for key, _ in LABELS:
            quotes[key] = []
            for q in as_list(lead.get(key)):
                cq = clean_quote(q)
                if not cq:
                    continue
                if norm(cq) not in ntext:
                    problems.append('%s: this %s quote isn\'t word for word in their post: "%s"' % (tag, key, cq[:120]))
                else:
                    quotes[key].append(cq)
        if not any(quotes.values()):
            problems.append("%s: needs at least one quote in problem, wish or objection" % tag)
        on = src.get("on") or {}
        rows.append({
            "platform": platform, "kind": src.get("kind") or "post", "author": src.get("author") or "(name hidden)",
            "author_url": src.get("author_url") or "", "url": src.get("url"), "posted": src.get("posted") or "",
            "text": src.get("text") or "", "on_author": on.get("author", ""), "on_text": on.get("text", ""),
            "why": (lead.get("why") or "").strip(), "message": (lead.get("message") or "").strip(),
            "send_how": (lead.get("send_how") or "").strip(), **quotes,
        })

    if problems:
        print("Fix these and run again (nothing was written):", file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        sys.exit(2)
    if not rows:
        die("No people in leads.json, so there is no list to build. Tell the user nobody fit this time and what to try next.")

    rows.sort(key=lambda r: (ORDER.index(r["platform"]), r["posted"] == "", ""))
    today = dt.date.today().isoformat()
    write_csv(folder / "lead-list.csv", rows)
    write_html(folder / "lead-list.html", rows, biz, state, today, data.get("mode"))

    per = {p: sum(1 for r in rows if r["platform"] == p) for p in ORDER}
    with_msg = sum(1 for r in rows if r["message"])
    print("Lead list: %d people (%s)" % (len(rows), ", ".join("%s %d" % (NAMES[p], per[p]) for p in ORDER)))
    print("Messages written: %d of %d" % (with_msg, len(rows)))
    print("Open: %s" % (folder / "lead-list.html"))
    print("Spreadsheet: %s" % (folder / "lead-list.csv"))


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Name", "Platform", "Post link", "Profile link", "Posted", "Biggest problem",
                    "What they wish they had", "What's stopping them", "Message", "How to send", "Their full post"])
        for r in rows:
            w.writerow([r["author"], NAMES[r["platform"]], r["url"], r["author_url"], r["posted"],
                        " | ".join(r["problem"]), " | ".join(r["wish"]), " | ".join(r["objection"]),
                        r["message"], r["send_how"], r["text"]])


CSS = """
:root{--bg:#f6f7fb;--card:#fff;--ink:#14161f;--muted:#5b6070;--line:#e3e6ee;--accent:#1f5eff;--good:#11845b}
@media (prefers-color-scheme:dark){:root{--bg:#0f1117;--card:#181b24;--ink:#eef0f6;--muted:#a3a9b8;--line:#2a2f3c;--accent:#7aa2ff;--good:#4fd39c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:860px;margin:0 auto;padding:28px 16px 60px}
h1{font-size:30px;line-height:1.2;margin:0 0 6px}.sub{color:var(--muted);margin:0 0 18px}
.stats{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.stat{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:6px 14px;font-size:16px}
.note{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:12px;padding:12px 16px;margin:0 0 18px;font-size:16px}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}.filters button{font:inherit;font-size:15px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:6px 14px;cursor:pointer}
.filters button.on{background:var(--ink);color:var(--bg)}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 18px 16px;margin:0 0 16px}
.card.sent{opacity:.55}.top{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin-bottom:8px}
.badge{font-size:13px;font-weight:700;letter-spacing:.02em;color:#fff;border-radius:6px;padding:3px 8px}
.instagram{background:#c13584}.tiktok{background:#111}.facebook{background:#1877f2}.youtube{background:#e00}.reddit{background:#ff4500}
@media (prefers-color-scheme:dark){.tiktok{background:#444}}
.who{font-weight:700;font-size:19px}.who a{color:inherit}.when{color:var(--muted);font-size:15px}
.ctx{color:var(--muted);font-size:15px;margin:0 0 10px}
.q{margin:10px 0 0}.q h3{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:0 0 4px}
.q blockquote{margin:0 0 6px;padding:2px 0 2px 12px;border-left:3px solid var(--line);font-size:17px}
.why{font-size:15px;color:var(--muted);margin:10px 0 0}
.msg{margin:14px 0 0;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:12px 14px;white-space:pre-wrap}
.how{font-size:15px;color:var(--muted);margin:6px 0 0}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0;align-items:center}
.btn{font:inherit;font-size:16px;font-weight:600;border-radius:10px;padding:9px 16px;cursor:pointer;text-decoration:none;border:1px solid var(--accent);background:var(--accent);color:#fff}
.btn.ghost{background:transparent;color:var(--accent)}label.sentbox{font-size:15px;color:var(--muted);display:flex;gap:6px;align-items:center;cursor:pointer}
details{margin:10px 0 0;font-size:15px;color:var(--muted)}details p{white-space:pre-wrap;margin:6px 0 0}
footer{color:var(--muted);font-size:14px;margin-top:28px}
"""

JS = """
const KEY='lead-finder-sent:'+location.pathname;let sent={};try{sent=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(sent))}catch(e){}}
document.querySelectorAll('.card').forEach(c=>{const id=c.dataset.id,box=c.querySelector('input.sent');if(sent[id]){box.checked=true;c.classList.add('sent')}
box&&box.addEventListener('change',()=>{sent[id]=box.checked;c.classList.toggle('sent',box.checked);save()})});
document.querySelectorAll('button.copy').forEach(b=>b.addEventListener('click',async()=>{const t=b.closest('.card').querySelector('.msg').innerText;
try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()}
const o=b.textContent;b.textContent='Copied';setTimeout(()=>b.textContent=o,1400)}));
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.filters button').forEach(x=>x.classList.remove('on'));b.classList.add('on');
const p=b.dataset.p;document.querySelectorAll('.card').forEach(c=>c.style.display=(p==='all'||c.dataset.p===p)?'':'none')}));
"""


def e(s):
    return html.escape(s or "", quote=True)


def write_html(path, rows, biz, state, today, mode):
    per = {p: sum(1 for r in rows if r["platform"] == p) for p in ORDER}
    name = biz.get("name") or biz.get("website") or "your business"
    out = ["<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
           "<title>Lead list: %s</title><style>%s</style></head><body><main>" % (e(name), CSS),
           "<h1>%d people who need what you sell</h1>" % len(rows),
           "<p class='sub'>%s%s &middot; found %s</p>" % (e(name), (" &middot; " + e(biz.get("sells"))) if biz.get("sells") else "", e(today)),
           "<div class='stats'>" + "".join("<span class='stat'>%s: <b>%d</b></span>" % (NAMES[p], per[p]) for p in ORDER) + "</div>",
           "<div class='note'><b>Nothing has been sent.</b> Open each post, check the person is still a fit, adjust the message if you like, then send it yourself. "
           "Reply where they posted when you can, and in groups check the rules about promotion first.</div>"]
    out.append("<div class='filters'><button class='on' data-p='all'>Everyone (%d)</button>%s</div>" % (
        len(rows), "".join("<button data-p='%s'>%s (%d)</button>" % (p, NAMES[p], per[p]) for p in ORDER if per[p])))
    for i, r in enumerate(rows, 1):
        who = "<a href='%s' target='_blank' rel='noopener'>%s</a>" % (e(r["author_url"]), e(r["author"])) if r["author_url"] else e(r["author"])
        kind = "comment" if r["kind"] == "comment" else "post"
        ctx = ""
        if r["kind"] == "comment" and (r["on_author"] or r["on_text"]):
            ctx = "<p class='ctx'>Commented on %s%s</p>" % (e(r["on_author"]) + "'s post" if r["on_author"] else "a post",
                                                          (": &ldquo;" + e(r["on_text"]) + "&rdquo;") if r["on_text"] else "")
        out.append("<article class='card' data-id='%s' data-p='%s'><div class='top'><span class='badge %s'>%s</span>"
                   "<span class='who'>%s</span><span class='when'>%s %s</span></div>%s" % (
                       e(r["url"]), r["platform"], r["platform"], NAMES[r["platform"]].upper(), who, kind,
                       ("&middot; " + e(r["posted"])) if r["posted"] else "", ctx))
        for key, label in LABELS:
            if r[key]:
                out.append("<div class='q'><h3>%s</h3>%s</div>" % (label, "".join("<blockquote>&ldquo;%s&rdquo;</blockquote>" % e(q) for q in r[key])))
        if r["why"]:
            out.append("<p class='why'>Why they fit: %s</p>" % e(r["why"]))
        if r["message"]:
            out.append("<div class='msg'>%s</div>" % e(r["message"]))
            if r["send_how"]:
                out.append("<p class='how'>How to send: %s</p>" % e(r["send_how"]))
        out.append("<details><summary>Their full %s</summary><p>%s</p></details>" % (kind, e(r["text"])))
        out.append("<div class='btns'><a class='btn' href='%s' target='_blank' rel='noopener'>Open their %s</a>%s"
                   "<label class='sentbox'><input type='checkbox' class='sent'> I sent it</label></div></article>" % (
                       e(r["url"]), kind, "<button class='btn ghost copy'>Copy message</button>" if r["message"] else ""))
    out.append("<footer>Made with the free /lead-finder skill for Claude. Read from public posts in your own browser; nothing was liked, followed or sent.</footer>")
    out.append("<script>%s</script></main></body></html>" % JS)
    Path(path).write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
