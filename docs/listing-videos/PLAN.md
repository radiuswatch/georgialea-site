# Listing Video Tours (App Planet USA) — plan

Joseph 2026-12-17, after an AI real-estate reel on Instagram: "How can I automate this process to generate passive income",
then "Yes make the plan and sample but in the automated process I don't want higgsfiled to be shown at no time or any other
AI tools that are being used in the background".

## What we sell
A realtor uploads 8-12 listing photos and gets a 30-45 s video tour of the home: smooth camera moves through each room,
music, address, price, beds/baths and the realtor's name and phone. Two files: phone (9:16) for Reels/TikTok/Shorts and
wide (16:9) for YouTube, MLS and Zillow-style sites.

Packages (prices are Joseph's call; numbers below are only a starting point to compare against cost):
- Single listing: one tour, both sizes.
- Monthly plan: up to N listings a month, for agents who list often (recurring income).
- Add-on: we post it for them (same posting system as the Dog Lovers videos).

## Brand rule: our name only (Joseph, 2026-12-17)
Customers never see Higgsfield or any AI tool or model name, anywhere:
- Order page, checkout, emails, receipts, FAQ and admin messages say "App Planet USA" / "our video studio" only.
- Video files are named `<street>-tour-phone.mp4` / `-wide.mp4`, with all file metadata stripped
  (`ffmpeg -map_metadata -1 -metadata title=... -metadata comment="App Planet USA"`), so no encoder, tool or model tags.
- Delivery links point to our own server (appplanetusa.com), never to Higgsfield or CDN links. Files are downloaded,
  rebuilt and re-uploaded by us before the customer gets them.
- No tool watermarks or logos in the frames; our end card only (App Planet USA + the realtor's details).
- Tool names stay only in our private notes and code (this repo), never in anything a customer can open.
- What we DO say (required, but generic): "Video created from your photos; motion is computer-generated". Many MLS rules
  require virtually changed media to be marked, so the order form and the video description carry that generic line.

## Automated flow (same pattern as personalized coloring-book orders)
1. **Order page** `appplanetusa.com/listing-video/`: package, photo upload (8-12 JPG/PNG), address, price, beds/baths, agent
   name/phone/logo, music mood. Checkbox: "I own these photos or have permission to use them". Stripe checkout.
2. **Order record** saved on our server (portal-data, never in git). Status: paid -> building -> ready -> delivered.
3. **Scheduled task** (hourly, like the personalized-orders task) picks up paid orders:
   - checks photos (count, size, not blurry, no people's faces close up);
   - makes one 5 s clip per photo (gentle push-in / pan, nothing invented: no added furniture or changed rooms);
   - checks every clip frame by frame for warped walls, melting objects or changed rooms; redoes or falls back to a
     plain Ken Burns move on the original photo (free) if a clip fails;
   - joins the clips with music, address/price titles and the agent end card; makes phone + wide versions;
   - strips metadata, uploads to our server, emails the agent a branded link.
4. **Admin tile** on the portal: today's orders, status, cost per order, a "redo" button.
5. **Monthly plan**: Stripe subscription; the page shows listings left this month.

## Cost per order (from the sample)
- One 5 s clip at 720p: 5 credits (quoted today). 10 photos = about 50 credits per tour, plus redos.
- Ken Burns fallback and assembly: free (done on our side).
- The sample will give the real number including redos; set prices so each order clears cost with margin.
- **Sample result (2026-12-17):** 8 photos, 8 clips, no redos needed = 40 credits for the clips. Assembly (titles, music, both sizes) is free. 40.3 s tour, wide 50 MB + phone 23 MB. Files checked: no tool names or encoder tags.

## Getting realtors (the part that is not passive)
- The sample tour as an ad (no prices, no income claims, #ad).
- ClipNow clippers post sample tours; App Planet USA digital cards for agents include a "Get a video tour" link.
- Offer one free tour to the first few local agents in exchange for permission to show it as an example.

## Risks and rules
- Photo rights: agent confirms ownership/permission at checkout.
- Honest media: no fake rooms, furniture or views; the clip must match the real photo. Generic "computer-generated motion" line.
- Fair housing wording in titles (no "perfect for families" etc.); titles use only facts the agent gives.
- Refund/redo policy: one free redo per order.

## Sample (Joseph approved making one)
Demo home (fictional, made for the sample, not a real listing), 8 rooms, phone + wide versions, built exactly the way
orders will be built, branded App Planet USA only.
