# Send as a gift (all creator stores), live 2026-12-06

Joseph, 2026-12-06: "I would like the buyers to any store to have an option to select and purchase a book as a gift for a friend
and the link goes directly to that person." Decisions: regular PDF books first (personalized books later), with an optional
delivery date.

## How it works
- Every sellable PDF book card on every creator store (`st_card` → `st_gift_form` in portal `creator-store.php`) has a
  "🎁 Send as a gift" panel: friend's name + email, from, message (300 chars), optional delivery day (up to 1 year ahead).
- `creator-buy.php` checks the fields (bad/missing → `/<creator>/store/?gift=missing#<item>`) and passes them to
  `cs_checkout_url(..., $gift)` in `creator-shop.php`: Stripe metadata `gift, g_to, g_name, g_from, g_msg, g_on`; the line item
  reads "Gift for <name>: <book> (PDF)". Price and tax unchanged.
- `cs_deliver()`: a gift sale is stored under the FRIEND's email (`email`), so the PDF stamp, My orders and the one-time link
  are theirs; the payer is kept in `payer`, plus `gift {name, from, msg, on}`, `payer_emailed`, `gift_sent`.
- `cs_gift_mails()`: payer receipt once (no download link); the friend's "<from> sent you a gift" email with their link once
  `cs_gift_due()` (no date = now; dated = 8 AM Eastern that day; link window starts that day). Failure → PORTAL_NOTIFY.
- `cs_sweep()` (cron every 22 min) sends dated gifts when due.
- `creator-download.php?s=` for a gift shows "Your gift is on its way" and never redirects the payer to the friend's link.
- `my-orders.php`: the friend sees the gift only once delivered; the payer sees "🎁 Gifts you sent" (Scheduled / Delivered).
- Not for personalized books or link-only items.

## Tests (2026-12-06)
- Local copy with fake data + fake mail: instant gift (receipt + friend email), dated gift (receipt only, then sent when due),
  normal sale unchanged, payer thank-you page shows no token.
- Live: both stores render (Dog Lovers 12 gift panels, Cat Lovers 5), no PHP errors; gift, dated gift and normal buy all reach
  Stripe Checkout (unpaid test sessions, they expire); missing fields bounce back.
- Backups: `site-backups/{creator-store,creator-buy,creator-shop,creator-download,my-orders}-2026-12-06-before-gifts.php`.

## YouTube one-tap subscribe link (2026-12-06)

Joseph said yes to adding `https://www.youtube.com/@Coloryourdog?sub_confirmation=1` (free). The link opens the channel with
YouTube's "Subscribe?" box already showing, and the viewer taps once to confirm. YouTube never subscribes anyone automatically.

- `creator-shop.php`: `CS_YT` maps a creator id to `[channel URL, show name]`. Only `doglovers` is in it for now.
  - `cs_sub_url($cid)` and `cs_sub_line($cid)` return '' for every other store.
  - The subscribe line goes after the My orders link in four emails: the download email, the gift friend email, and both
    personalized-book emails.
  - The HTML email turns the link into a "🔔 Subscribe on YouTube" button.
- `creator-store.php`: a red "🔔 Subscribe on YouTube" button (`a.b3`) sits under "Watch the trailer" in the Emma & Bailey countdown.
- `creator-download.php`: a "🔔 Subscribe to Emma & Bailey on YouTube" button on the thank-you and gift pages.
- **To add another channel:** add one line to `CS_YT`.
- **Backups:** `site-backups/creator-{store,shop,download}-2026-12-06-before-subscribe.php` (read back and compared).
- **Tests:**
  - Local: the email shows the button, the countdown shows the button, the gift page shows the button, and catlovers gets no line.
  - Live: doglovers has 1 subscribe button and 12 gift forms; catlovers has 0 subscribe buttons and 5 gift forms.
  - No PHP errors on the store, download or My orders pages.
