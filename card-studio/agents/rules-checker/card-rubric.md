# Rules Checker — digital card checklist (Design Agents Plan, Phase 1, 2026-11-24)

Grade the Card Designer's `outputs/` against each item. Every item is PASS or FAIL with one short reason.
The card passes only when every item passes. Look at the screenshots AND the files; do not trust summary.md alone.
The list below is what Joseph sees in Admin → Designs.

1. **Customer's details exact.** Name, business, title, phone, email and website on the card match job.json letter for
   letter. Nothing was invented (no extra phone numbers, addresses, awards or claims).
2. **Brand match.** Colors and logo come from the customer's uploads or website, and summary.md says where.
3. **Phone layout.** At 375 px and 390 px wide: no sideways scrolling, every button fits, no text cut off or overlapping.
4. **Night and day.** The sun/moon switch is there; in both screenshots all text is readable against its background.
5. **Headshot framing.** Any headshot circle shows the whole face, centered — chin and forehead not cut off.
6. **Buttons.** Main button goes where the order says (home page by default); labels in Title Case; no prices on buttons.
7. **Contact rows.** Phone, email and website rows each have a working Copy button; Save to Contacts .vcf has the same details.
8. **Card extras.** Home Screen icons (180, 192, 512 from the headshot or logo, square), manifest, ap-card.js, Exchange
   Contacts button, og: tags, inline-SVG QR with `?s=qr` (if there is a QR). **Share (required, Joseph 2026-12-15):** a Share
   icon top-right of the hero AND a "Share This Card" button, both opening the phone share sheet with the card link (copy-link
   fallback). Missing either one = FAIL. **Home Screen pop-up (required, Joseph 2026-12-15):** the page has
   the id="sheet" pop-up from tools/add-home-sheet.py and sw.js is in the folder. Missing = FAIL.
9. **Images for sharing.** preview.jpg is 1200×630; invite.jpg has the message, the card art and a Click here button;
   email-button.html wraps the invite image in the card link.
10. **No forbidden words.** The word "claude" appears nowhere (files, links, tags). On a partner order, "App Planet"
    and appplanetusa.com appear nowhere.
11. **Nothing sent.** No publish, upload or email happened; outputs/ holds files only.
12. **Joseph's note (revisions only).** Each point in notes.md is done, and nothing else changed.
13. **Sharp photos.** No photo on the card is visibly soft, pixelated or stretched past its size, and the same
    headshot is not used as both the full background and the circle.
14. **Slogan up top.** The slogan (or main tagline when there is none) is visible in night.png and day.png (the first screen).
15. **Their own insignia kept.** The customer's own seal, badge, patch or logo in their photos is not blurred, removed or altered.
16. **Headshot in the middle.** When the customer sent a headshot, night.png and day.png show it framed and centered over
    the hero, above the name (unless the order or notes.md asks otherwise).

Report as JSON lines for the portal: `{"rule": "<item name>", "pass": true|false, "note": "<reason, under 15 words>"}`.
