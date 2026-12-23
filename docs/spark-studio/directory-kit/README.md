# Spark Studios: Claude and ChatGPT directory submission kit

Prepared 2026-12-22 for Joseph. Submit after the studio is open to the public (reviewers who visit sparkstudiosai.com must
see the real studio, not "Coming soon"). Joseph submits from his own accounts; the forms ask for business details only he has.
Preview for Joseph: https://appplanetusa.com/concepts/spark-directory-kit/

## Ready
- Connector address: `https://sparkstudiosai.com/mcp` (remote MCP, Streamable HTTP).
- Sign-in: OAuth 2.1 with PKCE and app self-registration. Discovery at
  `https://sparkstudiosai.com/.well-known/oauth-protected-resource` and `/.well-known/oauth-authorization-server`.
- 13 tools, each with a title and safety labels (readOnlyHint / destructiveHint), live 2026-12-22. Read tools and spending
  tools are separate; nothing deletes or changes what the person already has.
- Privacy policy has a section on what AI apps can see and send (live 2026-12-22): https://sparkstudiosai.com/privacy.html
- Terms: https://sparkstudiosai.com/terms.html · Support (contact form, no email shown): https://sparkstudiosai.com/help.html#contact
- Icons: `spark-icon-512.png`, `spark-icon-64.png` (1.2 KB, for ChatGPT's 64 × 64, under 5 KB rule).

## Not ready yet
1. ~~Studio open to the public~~ **Done 2026-12-23:** the coming-soon rule was removed from the live .htaccess (backup `site-backups/studio-htaccess-before-open`).
2. ~~Reviewer test login~~ **Done 2026-12-22:** reviewer@sparkstudiosai.com signs in with a fixed 6-digit code (hash only in
   `studio-data/review.json`; the code itself is given to Joseph in chat, never written here). 500 test credits (+10 sign-up).
   Delete review.json to switch it off after the listings are approved.
3. **Screenshots** of Spark Studios working inside Claude and ChatGPT (take after Joseph connects it in each app).

## Listing text
- **Name:** Spark Studios
- **Short description (under 80 characters):** Make pictures, videos, voiceovers and talking avatars right from your chat.
- **Long description:**
  Spark Studios turns your ideas into pictures, short videos, voiceovers, songs and talking avatars without leaving the chat.
  Describe what you want; Claude (or ChatGPT) tells you the price in credits, and creates it only after you agree. Change a
  photo's background, bring a photo to life, upscale an image or remove its background, and keep your own characters looking
  the same from picture to picture. Everything you make is saved in your Spark Studios account. Built for beginners who are
  new to AI tools, and fast for people who already use them. Pay as you go: 1 credit = 1 US cent, failed creations are
  refunded automatically, and each connected app can spend at most 2,000 credits a day.
- **Category:** Design / creative tools (pick the closest one the form offers).
- **Developer / company:** App Planet USA (Spark Studios), Austell, Georgia.
- **Pricing:** Free to connect; creations use prepaid credits bought on sparkstudiosai.com. (ChatGPT asks whether users leave
  the chat to buy: yes, the top_up tool gives a link to the studio's checkout.)

## Tools
| Tool | What it does | Type |
|---|---|---|
| get_balance | Credit balance and what the app may still spend today | read |
| list_prices | Every tool, model, style and shape with its price | read |
| my_characters | The person's saved characters, places and things | read |
| check_creation | Status of a creation, with its link when done | read |
| my_creations | The person's latest creations | read |
| top_up | A link to buy more credits | read |
| create_image | Make a picture from a description | spends credits |
| edit_photo | Change a photo as described | spends credits |
| create_video | Make a short video, or bring a photo to life | spends credits |
| create_audio | Make a voiceover, song or sound effect | spends credits |
| talking_avatar | A face photo says the given words | spends credits |
| fix_photo | Upscale a photo or remove its background | spends credits |
| approve_picture | Approve or remake a video's opening picture | spends credits |

Every spending tool takes `max_credits`, the most the person agreed to; a creation that would cost more is refused.

## Example prompts (for the use-cases step and reviewer testing)
1. "What can Spark Studios make, and how much does a picture cost?"
2. "Make a picture of a golden retriever puppy in a field of sunflowers, square."
3. "Turn that picture into a 5-second video of the puppy running toward the camera."
4. "Make a 10-second upbeat song for a bakery ad."
5. "Show me my last three creations."

## How to submit
Steps come from published guides (Dec 2026); the forms may differ slightly.

**Claude:** claude.ai → Settings → Directory, or go to claude.ai/directory/manage → Submit new → MCP connector. Enter the
connector address, sign-in type (OAuth), the listing text and tools above, privacy/terms/support links, the reviewer login,
and the example prompts. New connectors are scanned and may also get a human review; there is no fixed review time.

**ChatGPT:** platform.openai.com → Settings → verify the organization (business verification; sets the developer name shown).
Then Apps → submit an app: connector address, name, short and long description, 64 × 64 icon, privacy and terms links,
screenshots, website (sparkstudiosai.com), reviewer login and test prompts. ChatGPT also asks whether purchases happen outside
the chat (yes: credit top-ups on the studio site).

## Submitted
- **2026-12-23:** Joseph submitted the listing (the form was already filled from the connector; it had no box for a
  reviewer login, so none was sent). Reviewer sign-in stays on in case reviewers ask. ChatGPT not yet submitted.
- **2026-12-23, ChatGPT:** OpenAI now takes a plugin package (zip) instead of a form. Built `openai-plugin/`
  (plugin.json + mcp.json + assets, Agent Plugins format, OAuth with dynamic client registration) and
  `spark-studios-plugin.zip`, also downloadable from the kit page. Still needed in the OpenAI dashboard: domain check
  (token served at `/.well-known/openai-apps-challenge`), a demo video URL (`review.demo_recording_url` is required for
  MCP review), reviewer login (entered in the dashboard only, never in the zip).

### 2026-12-23: ChatGPT plugin submitted (version 1.0.1, In review)
- Domain verified: token file at studio/.well-known/openai-apps-challenge on the server (not in git). Keep it there.
- Scan fixes: every MCP tool states all four hints. Creation tools: openWorldHint true. approve_picture: destructiveHint true (it can cancel a video). top_up: read-only, open-world. No prices, promos or comparison words in the listing or tool text (OpenAI flags them).
- Reviewer login: reviewer@sparkstudiosai.com, fixed code (hash in studio-data/review.json); it skips the human check. Delete review.json after approval.
- Demo video: YouTube Short NKKYoCRXuy0 (App Planet USA, unlisted). Reviewers may ask for a take that shows a picture being made.
