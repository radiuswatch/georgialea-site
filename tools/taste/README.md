# Taste Skill (website design helper)

Joseph, 2026-12-31: "Take a look a the taste skill and see if it's a skill that would boost our website designs" → "Yes".

[Taste Skill](https://github.com/Leonxlnx/taste-skill) (MIT, by Leonxlnx) is a set of design instructions plus small
Node scripts that pick an art direction and check a page on phone and desktop. It works with plain HTML/CSS/PHP.
It is NOT copied into this repo (about 120 MB); `install.sh` downloads it into the scratchpad when needed.

## Use
```bash
bash tools/taste/install.sh            # prints the folder it installed to (SKILL dir)
node "$SKILL/scripts/style.mjs" site "<what the business sells, who buys, the action>" --media film
node "$SKILL/scripts/style.mjs" site "<same words>" --from id,id,id --start --type --story
node "$SKILL/scripts/look.mjs" page/index.html --kind site     # phone + desktop check
```
`install.sh` removes the skill's automatic Stop hook (it would run at the end of every session and slow the hourly
order checks). Only the instructions and scripts are used.

## Our rules come first (override the skill)
- Bright, warm pages for our buyers (parents, grandparents, churches, restaurants, agents). Not the dark minimal look.
- Body text at least 18-19 px, buttons at least 18 px, headings plain and short.
- Say "Create", never "Make" (rule 13). No email addresses, only "Contact us" (rule 8). No AI tool names.
- Keep the skill's bans: no card trios, badges, glow, tiny uppercase labels, 01/02 numbering, purple/neon presets.
- Calm motion only; respect "reduce motion". Never change a live page without Joseph's OK (rule 18): build a preview on
  `appplanetusa.com/concepts/<name>/` first.

## Previews made with it
- Movie site home page: `appplanetusa.com/concepts/movie-redesign/` (2026-12-31, "cinema" direction: the film first,
  one title, one button; adventures as wide scenes; Familjen Grotesk font, OFL licence kept beside font.css).
  Source: `tools/taste/previews/movie-redesign/`.
