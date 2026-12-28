#!/usr/bin/env python3
"""Check 1 for talking shots (Joseph, 2026-12-28): find words an AI presenter tends to say wrong, BEFORE paying for the clip.

  python3 tools/video-qa/words.py "the exact line" [--allow "Product Name"]

Flags other brand or app names (ChatGPT, TikTok), web addresses, hyphenated words (voice-overs), abbreviations (UGC, GPT),
digits and symbols. Ends "WORDS OK" or "WORDS FIX: ..." with each word. Fix by rewording ("your chat", "voiceovers",
"thirty"), or move that line to a voiceover over a picture. Same rules as st_rk_hard_words in studio/rocket.php.
"""
import argparse, re, sys

PAT = re.compile(r"\b[\w.]+\.(?:com|net|org|ai|io|co|app|vip|shop|store)\b|\b\w+(?:-\w+)+\b|\b[a-z]*[A-Z][a-z]+[A-Z]\w*\b"
                 r"|\b[a-z]+[A-Z]\w*\b|\b[A-Z]{2,}s?\b|\S*\d\S*|[&%$/+@]")

def hard_words(line, allow=""):
    ok = {w.lower() for w in re.split(r"[^\w.\-]+", allow) if w}
    seen = []
    for w in PAT.findall(line):
        if w.lower() not in ok and w not in seen:
            seen.append(w)
    return seen

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("line")
    ap.add_argument("--allow", default="", help="the product name (its words are fine)")
    a = ap.parse_args()
    bad = hard_words(a.line, a.allow)
    print("WORDS OK" if not bad else "WORDS FIX: " + ", ".join(bad))
    sys.exit(1 if bad else 0)
