---
name: app-planet-leads
description: App Planet USA lead finder. Finds real people on Instagram, TikTok, Facebook and YouTube who publicly posted that they need what App Planet USA sells (listing video tours for real estate agents, iPhone apps, AI agents, church websites, business websites, digital cards and banners), pulls their words with a link to each post, and writes a personal message from Joseph for each one that Joseph sends himself. Never sends, posts, likes or messages anything. Use for /app-planet-leads (optionally followed by a service such as "tours" or "church"), or when Joseph asks to find customers or leads for App Planet USA.
---

## App Planet USA setup (read this first)

This is a copy of the free MIT-licensed lead-finder skill by Maverick Maltin (LICENSE in this folder), set up for
App Planet USA. Everything after the line below follows the original, with these App Planet settings:

- **Website:** `https://appplanetusa.com` (don't ask for it). Tours also live at `https://appplanetusa.com/listing-video/`
  and `mlslisting.store`. Read the live pages for current prices and offers: never quote a price, free offer or deadline
  the live site doesn't show today.
- **Owner:** sign messages "Joseph".
- **Which service:** the word after `/app-planet-leads` picks one: `tours`, `apps`, `agents`, `church`, `restaurants`, `websites`, `cards` or `ads`.
  With nothing after it, do **tours**. One service per run keeps the list focused.
- **Who buys and what to search** (2 phrases per platform, as in Step 3; add a city if Joseph names one):

| Service | Buyer | Example searches |
|---|---|---|
| tours | Real estate agents with listings | "listing video for realtors", "real estate reels tips", "how to market my listing", "new realtor marketing" |
| apps | Small business owners who want their own iPhone app | "how much does an app cost", "I want to build an app", "app idea no coding" |
| agents | Owners swamped by calls, bookings and follow-ups | "missed calls small business", "need help answering customers", "receptionist for my business" |
| church | Pastors, church admins, ministry volunteers (Church Website $999.99, Church Complete website + app $2,999.99 at `https://appplanetusa.com/church-websites.html`; monthly ads for services and events at `https://sparkstudiosai.com/business.html`) | "church website help", "online giving for church", "church tech volunteer", "how to grow church attendance", "church social media ideas", "church announcement video" |
| restaurants | Restaurant, cafe, food truck and bakery owners and managers (monthly food ads and posting at `https://sparkstudiosai.com/business.html`; restaurant website $499.99 at `https://appplanetusa.com/webdesign.html`) | "restaurant marketing ideas", "how to get more customers restaurant", "restaurant social media help", "slow nights restaurant", "food truck marketing", "need a website for my restaurant" |
| websites | Local businesses with no site or an old one | "need a website for my business", "small business website cost" |
| cards | Professionals and small businesses | "digital business card", "business card ideas", "QR business card" |
| ads | Small and mid-size business owners and marketing managers who need ads every month (Spark Studios done-for-you ad packages, `https://sparkstudiosai.com/business.html`) | "need ads for my business", "facebook ads not working", "who makes ads for small business", "content creator for my brand", "UGC ads cost" |

- **Skip:** other agencies, web designers, app developers, marketers and anyone selling the same thing (competitors, not
  buyers), App Planet's own accounts, and the Dog Lovers / Emma & Bailey accounts.
- **Brand rule (Joseph, 2026-12-17):** messages never name any AI tool or vendor. Say "we", "App Planet USA", "our team".
- **Save the list outside this repo** (it holds strangers' names and posts, and this repo is public: never commit it).
- **Nothing is ever sent by Claude.** Joseph opens each post and sends each message himself.

---

# Lead Finder

`/app-planet-leads` does the whole job in one go: work out what the business sells, scroll Instagram, TikTok, Facebook and YouTube in the user's browser for real people who've said they need it, pull their words, write a message to every one of them, and hand over the list. The website is appplanetusa.com (see App Planet USA setup above).

Don't stop between steps to ask permission. The person using this is usually not technical: talk in plain, friendly words, say what you're doing as you go ("Reading your website...", "Scrolling TikTok..."), and never show them code or JSON unless they ask.

The folder this file is in is the skill folder (below, `SKILL_DIR`).

## The rules that never bend

1. **Read only. Never send anything.** Never post, comment, reply, DM, like, follow, save, share or message anyone, on any platform, even if the user asks. Never type into a comment box or message box. If they ask you to send the messages, say kindly that this skill only writes them: they send each one themselves, because automatic messages to strangers can break spam laws and get accounts banned.
2. **Public posts, normal pace.** Read only posts and comments anyone can see. Skip private groups and anything that looks private. Browse like a person would: one page at a time, a short pause between pages, and no more pages than this file says. Never type a password, never get around a login wall or a CAPTCHA, and if a site asks the user to log in, ask them to do it themselves in that browser (or skip that site).
3. **Their words, exactly.** Every quote must be copied exactly from the person's own post or comment, and every person must come with a link to the post. Never invent, merge or "clean up" a quote. If a person didn't say anything for a category, leave it empty.
4. **Real people who need it.** Skip creators, businesses, sellers ("DM me", "link in bio", "grab my free guide"), bots, competitors, the business's own accounts and posts, and anyone who isn't asking for or complaining about the problem the business solves. Leave out anyone who seems to be under 18.

## Step 1: Get a browser

You need a browser you can drive: the **Claude in Chrome** extension (tools named like `claude-in-chrome`), or the browser built into the Claude desktop app. Use whichever this session has; prefer Chrome, where the user is usually already logged in to these sites.

- If you have neither, tell them in plain words: "To scroll social media for you, I need Claude in Chrome. Install the free Claude extension from the Chrome Web Store, sign in with your Claude account, then ask me again." Then stop.
- Open a new tab of your own for this job and close it when you're done.

## Step 2: Understand the business

Read the website (the home page, plus an About, Services, Pricing or Shop page if there is one). Note, briefly:

- **What they sell** and **who buys it** (age, situation, location if it's a local business). If what they offer is free (a newsletter, guides, a free class), that's what they "sell": look for people who want it.
- **The problems it solves**, the way a customer would complain about them, not in marketing words.
- **What buyers wish they had**, and **what usually stops them buying** (price, trust, time, "is it for me").
- **The owner's first name**, if the site shows it (for signing messages), any free option or offer the site really has, and the business's own social accounts (so you skip them).

Tell the user your one-line read of their business and their buyer ("You teach people over 50 to use AI without the jargon, so I'm looking for people who feel left behind by it"), and keep going.

## Step 3: Scroll the four platforms

Read `references/browsing.md` first: it has the search address for each site, how to open the comments, and a quick way to read them.

For **each** platform, in this order: TikTok, YouTube, Instagram, Facebook.

1. Search 2 short phrases (2 to 5 words) a buyer would type, or a creator would title a video that buyers watch: "ChatGPT for beginners", "AI for seniors", "how to use AI for my small business". For a local business, add the town.
2. From the results, open the **3 posts or videos** most squarely about the problem, with plenty of comments. Skip the business's own posts, giant celebrity videos, and "comment WORD and I'll send you..." posts (their comments are mostly just the word).
3. On each one, read the comments (scroll the comment list 2 or 3 times to load more). Buyers are mostly in the comments: people asking for help, saying what they're stuck on, what they wish existed, or why they haven't bought.
4. Every time someone fits, write them down right away (see Step 4) with their name, profile link, the post link and their **exact** words, copied from the page.

Say what you're doing as you go ("Found 4 people on TikTok so far, moving to YouTube..."). If a site won't load or wants a login the user doesn't do, say so and move on. Stop after the 4 platforms; about 12 posts in total is plenty.

## Step 4: Write it all down, with a message for every person

Make a working folder **outside this repo**: `~/app-planet-leads/<service>-<YYYY-MM-DD>/`. Keep one entry per person (if someone shows up twice, keep their strongest comment).

For each person, copy quotes **exactly** from their text into three lists (an empty list is fine):

- `problem`: their biggest problem or frustration.
- `wish`: what they wish they had or are looking for.
- `objection`: what's stopping them from buying or acting (price, trust, time, fear, "too old", "no time").

Then read `references/messages.md` and write one message for **every** person, built on their own words, plus where to send it. Save `<folder>/leads.json`:

```json
{
  "business": {"name": "...", "website": "https://...", "sells": "...", "buyers": "..."},
  "leads": [
    {
      "source": {"platform": "tiktok", "kind": "comment", "author": "@name", "author_url": "https://www.tiktok.com/@name",
                 "url": "link to the post or comment", "posted": "",
                 "text": "their full comment, copied exactly",
                 "on": {"author": "@creator", "text": "short title of the post they commented on"}},
      "problem": ["..."], "wish": ["..."], "objection": ["..."],
      "why": "One line on why they fit",
      "message": "...", "send_how": "Reply to their comment on the TikTok video"
    }
  ]
}
```

`platform` is one of `instagram`, `tiktok`, `facebook`, `youtube`. `posted` can be left empty if the page only shows "3w" or similar.

## Step 5: Build the list and hand it over

Run `python3 SKILL_DIR/scripts/build_list.py <folder>` (on Windows, `python` or `py`). It checks that every quote really appears in that person's text and builds `<folder>/lead-list.html` (with "Open their post" and "Copy message" buttons) and `lead-list.csv` (for a spreadsheet). If it reports a quote that doesn't match, copy the quote again exactly and rerun. If Python isn't installed (a Mac may offer to install Apple's free developer tools: tell them to click Install), write the same list as a clear table in `<folder>/lead-list.md` instead.

Open `lead-list.html` for them, then give a short summary in chat:

- How many people you found on each platform.
- The three or four biggest problems people kept mentioning, in their words.
- Two or three example people, each with a quote and the start of their message.
- Then: "Nothing has been sent. Open each post, check the person's still a fit, tweak the message if you like, and hit send yourself."

If nobody fits, don't build a list: say so honestly, say what you searched, and suggest a different angle to try. Never pad the list. Reddit isn't included because it blocks Claude's tools; if they ask, say so plainly.
