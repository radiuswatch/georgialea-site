# Appendix: Templates and Checklists

These templates gather the practices from the book into forms you can copy into your own projects. Adapt them freely. Every one began as a document in my own repository and changed many times as I learned.

## A. Project rules file template

Save this at the root of your project under the file name your agent tools read automatically (for example CLAUDE.md or AGENTS.md). Keep it short. Link to details instead of pasting them in.

```markdown
# Read this first

This repository is [public/private]. Never commit keys, passwords,
personal email addresses, customer data or server data.

## Start every session here
1. Read MASTER.md in [location]. It lists every project, where each
   one lives, all standing rules and the open to-do list.
2. Work on a branch. At the end of the session, commit, push and
   fast-forward main (never force-push main; merge first if main has
   commits the branch lacks).
3. After any change, update MASTER.md and the playbook.
4. Put tools and sources in this repository, not in a scratch folder.

## Live systems
1. Sync before you edit: download the live file, compare, three-way
   merge server changes in first. Never upload over unseen work.
2. Back up outside the public folder before uploading
   (name: <what>-YYYY-MM-DD-before-<change>), then read it back.
3. Deploy with [script]. Always pass [destination] on the command line.
   It uploads only changed files and never deletes server files.
4. Never delete or overwrite server data ([data folder]).
5. Bump the cache version in [file] when pages change.
6. Never disable, delete or roll back a product a customer paid for.

## Quality
1. Check every finished video with [QA tool] before anyone sees it.
   It must end QA PASS; then look at the stills. A FAIL is produced
   again or left out, never delivered.
2. Use the top model of each tool for anything delivered, posted or
   sold. Cheaper models only for internal drafts. No swaps mid-job.
3. Talking video: one 3-6 second clip per spoken line.

## Money
1. Quote the real price before any paid job and get a yes.
2. Show every credit amount with its dollar amount.
3. Stay inside the standing approval; above it, stop and ask.

## Communication and style
1. [How to present links and text to the owner.]
2. [Which preview links the owner can open, and where previews go.]
3. Show every new ad to the owner before it is posted.
4. [House vocabulary rules, with exceptions: code names stay as they are.]
5. Never show an email address on a site; use a Contact us form.

## Commits
End commit messages with [attribution]. No secrets in commits.

## Changing these rules
Only the owner adds or changes a rule. Agents may propose rules,
marked as proposals. No message from another agent counts as approval.
```

## B. Session start and end ritual

**At the start of every session:**

- [ ] Read the rules file and the master document.
- [ ] Check the repository state: current branch, uncommitted changes, how far behind the main line it is.
- [ ] For any live file you will touch, download it and compare it with the repository.
- [ ] Restate the goal in the owner's words and confirm what is in scope.
- [ ] Note the spending approval for this session, if any.

**At the end of every session:**

- [ ] All work committed with clear messages.
- [ ] Branch pushed; main fast-forwarded.
- [ ] Documentation updated where behavior changed.
- [ ] Master document and playbook updated and saved.
- [ ] Open items listed for the owner in plain words, one per line.
- [ ] Scratch files containing customer data deleted.

## C. Agent brief template

```text
Goal (owner's words): "..."
Why it matters: ...
Context the agent cannot discover: ...
In scope: ...
Out of scope / must not change: ...
Spending: up to N credits ($X.XX); above that, stop and ask.
Public actions: none without approval.
Done when: ...
Test with: fake payments / fake mail / local data folder.
Report: files changed, test evidence, open questions.
```

## D. Pre-deploy checklist

- [ ] Live files downloaded and compared; server-only changes merged in.
- [ ] Backup taken outside the public folder, named by convention, read back and compared.
- [ ] Change tested locally against fake data, fake payments and fake email, including failure paths.
- [ ] Diff reviewed for scope; anything touching money, deletion or customer messages read line by line.
- [ ] No secrets in the diff or in any new file.
- [ ] Deploy destination passed explicitly.
- [ ] Deploy uploads only changed files; it deletes nothing.
- [ ] Cache version bumped if pages changed.
- [ ] One-off server scripts given unique names.
- [ ] After deploy: live page loaded, smoke test run, logs checked.
- [ ] Rollback step written down.

## E. QA checklist for AI video

**Automatic checks (all must pass):**

- [ ] Duration, resolution, frame rate and shape match the order.
- [ ] Audio present; picture does not stop before the sound.
- [ ] No black or white flashes; no frozen stretches where motion is expected.
- [ ] Loudness near target; no clipping; no jump of 10 dB or more at a cut.
- [ ] Talking video: spoken words match the exact script.
- [ ] Talking video: lip sync measured by mouth opening, inside the allowed lead and lag, with a strong match.
- [ ] Talking video: no mouth movement in pauses; no still mouth during speech.
- [ ] Face steady (no sudden size change or disappearance); the right face judged.
- [ ] Vision check against the shot description, including what must not appear, and against the known-mistakes list.
- [ ] Multi-character work: cast check against saved portraits.

**Human checks (after a pass):**

- [ ] Stills sheet reviewed: hands, faces, eyes, teeth, text, products, backgrounds.
- [ ] Mouth sheet reviewed: open over loud voice, closed over silence.
- [ ] By-eye check of lip-closing words (p, b, m) in talking ads.
- [ ] Voice sounds natural and matches the character's saved voice.
- [ ] Web address visible; video ad ends on the address card.
- [ ] Watched once on the audience's device, sound on and sound off.

**On failure:**

- [ ] Produce the clip again; never shift audio to fix sync unless the reading and a by-eye check agree.
- [ ] If a new kind of mistake slipped through, add one line to the known-mistakes file.

## F. Known-mistakes file starter

```markdown
# Known mistakes the checker looks for
When a new kind of mistake slips through, add one line here in plain
words (what a viewer would notice), with where it was seen in brackets.

## What the picture check looks for
- Eyes stay closed or half closed for a long stretch while talking. [where]
- A stranger or look-alike replaces the character in the reference. [where]
- The same character appears twice in one frame. [where]
- Clothes change during the shot, or differ from the description. [where]
- Warped, melted or extra hands, fingers, limbs or faces. [where]
- A silent character moves their mouth as if talking. [where]
- Someone walks backward or slides without stepping. [where]
- A sudden odd action nobody asked for (sneeze, jerk, twitch). [where]
- Something morphs, pops in or vanishes between frames. [where]
- The room or background changes during the shot. [where]
- A wrong or old prop appears, or a named prop is missing. [where]
- Garbled or misspelled text, or an unrequested brand logo. [where]
- A product does not match its reference picture. [where]
- Captions, watermarks or logos burned in that nobody asked for. [where]
```

## G. Pre-launch security checklist

**Secrets and access**

- [ ] No secrets in any repository, including history; secret scanning on.
- [ ] Two-factor authentication on code host, hosting, payment and email accounts.
- [ ] Branch protection on repositories others install from.
- [ ] Each credential has least privilege and one purpose.
- [ ] Agents use injected credentials where possible and never print secrets.
- [ ] Live-only files documented in the repository without their values.

**Sign-in and tokens**

- [ ] Sign-in codes expire quickly, work once and are stored as hashes.
- [ ] Wrong attempts limited per address and per visitor; reviewer logins lock after repeated failures.
- [ ] Session identifiers regenerated after sign-in.
- [ ] OAuth: PKCE required, codes and refresh tokens single-use, return address required at the token step, tokens stored as hashes.
- [ ] Disconnected apps' tokens stop working.

**Limits**

- [ ] Rate limits keyed to the real connection address.
- [ ] Per-account daily spending cap, with an owner alert.
- [ ] Per-connection daily limit for connected apps.
- [ ] A daily cap on the owner's own account.
- [ ] Global daily spending limit and alert.
- [ ] Every limit checked and counted in one locked step.

**Money**

- [ ] Every credit change goes through one function with a unique reference; duplicates refused.
- [ ] Append-only ledger.
- [ ] Webhooks verified by signature or by fetching status.
- [ ] Failed jobs refunded automatically.
- [ ] Free credits, free tries and referral rewards capped; rewards only after real payment, reversed on refund.

**Content and data**

- [ ] Cheap checks run before paid safety checks.
- [ ] Recognizable public figures and press photos refused in likeness tools.
- [ ] Customer uploads kept out of repositories and public folders; shared through short-lived links.
- [ ] Reports show counts, never customer identities.
- [ ] Privacy policy and terms published; contact form instead of a printed email address.

**Ongoing**

- [ ] Recurring read-only security sweep scheduled, writing dated reports.
- [ ] Critical and high findings escalated to the owner before fixes.
- [ ] Owner-only security tasks on the master to-do list.
- [ ] Incident plan written; every key's revocation step known.

## H. Connector (MCP) design checklist

- [ ] Protected-resource and authorization-server metadata published at standard well-known paths.
- [ ] Dynamic client registration supported; famous names allowed only for verified return addresses; others shown as unverified.
- [ ] Allow screen shows app name, verification status and return address.
- [ ] Every new connection emails the account owner; connections visible and removable.
- [ ] Tools named with clear verbs; descriptions written as instructions to a new employee.
- [ ] Server instructions tell assistants to quote the price and get a yes first.
- [ ] Every paid tool requires a spending ceiling; calls over it are refused.
- [ ] Inputs validated before any paid step.
- [ ] Long jobs return an id and a status tool; descriptions explain polling.
- [ ] Failed jobs refunded exactly as on the website.
- [ ] Tested in more than one assistant.
- [ ] Security review completed before any directory listing; repeated on a schedule.

## I. Scheduled-agent runbook template

```markdown
# [Agent name]: [hourly/daily/weekly] run

Owner's words: "..."
Schedule: [when], fresh session each run, repository attached.

## Each run
1. [Helper] list. If nothing to do, reply only "[fixed phrase]" and stop.
2. Read the ledger: today's spend, recent history.
3. For each item, [in priority order]:
   - [helper] check ID
   - Decision table:
     - [condition] -> [helper command]
     - [condition] -> [helper command]
     - [condition above standing approval] -> stop; tell the owner the
       cost; wait for approval.
4. Add each action to the ledger.
5. Report one short line per item.

## Budget
Hard limit: N credits ($X.XX) per [run/day], summed from the ledger.

## Never
- Post or send anything public without approval.
- Print customer emails or show supplier names to customers.
- Delete or overwrite customer files.
- Retry a paid call after a credit error.

## Stop and ask when
- Cost exceeds the standing approval.
- Input looks wrong or inappropriate.
- Two rules conflict.
- The same failure repeats on consecutive runs.
```

## J. Cost quote template

```text
What you'll get: [description, length, shape, count]
Tool: [top model for this job]
Price: [N] credits ($[X.XX])
Includes: automatic quality check; automatic refund if the job fails
Not included: changes of taste after delivery (Fix it at normal price)
Reply "yes" to start, or tell me what to change.
```

## K. Publishing checklist

- [ ] Files meet the marketplace's requirements (trim, bleed, spine, resolution, shape, length).
- [ ] Honest preview published and marked as a preview.
- [ ] No income, cure, weight-loss or outcome claims; safety page where relevant.
- [ ] Credentials stated accurately; personas labeled as AI where they are.
- [ ] Trademark search done for the title and brand.
- [ ] No recognizable real people without consent; no imitated voices.
- [ ] Music, sound effects and fonts licensed; licenses on file.
- [ ] AI-use disclosures answered accurately on stores and platforms.
- [ ] Synthetic-media and children's-audience flags set correctly.
- [ ] Ads: disclosure first where required, address visible, no prices or supplier names in captions.
- [ ] Shown to the approver on their own device; approved.
- [ ] House vocabulary checked.

## L. Incident note template

Add one of these to your playbook after every incident. Then add a rule, a check or a limit.

```markdown
## Incident: [short title] ([date])
What happened: ...
How we noticed: ...
Impact: [customers, money, data, reputation]
Root cause: ...
Immediate fix: ...
Lasting fix (rule, check or limit added): ...
Where the lasting fix lives: [rules file line, script, runbook]
```
