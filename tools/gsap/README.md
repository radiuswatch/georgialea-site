# GSAP Skills (page motion)

Joseph, 2026-12-31: "Do the same with GSAP Skill" (after the Taste Skill preview).

[GSAP Skills](https://github.com/greensock/gsap-skills) (MIT, official, by GreenSock) teach the agent to use the GSAP
animation library correctly: core tweens, timelines, ScrollTrigger (scroll animations), performance, matchMedia.
Install when needed (not stored here):
```bash
git clone --depth 1 https://github.com/greensock/gsap-skills "${TMPDIR:-/tmp}/gsap-skills"   # read skills/*/SKILL.md
```
GSAP itself loads from jsdelivr (`gsap@3.13.0` gsap.min.js + ScrollTrigger.min.js), free for commercial use.

## Our rules for motion
- Calm only: things fade and rise 20-30 px or glide in from the side, about 0.7-1 s, `power2.out`. Once per item
  (`once: true`). No spinning, bouncing, pinning or scroll-jacking; the page scrolls normally.
- Wrap everything in `gsap.matchMedia()` with `(prefers-reduced-motion: no-preference)`; people who turn motion off
  see a still page. Without the script the page must still show everything.
- Animate only transform and opacity (`x`, `y`, `scale`, `autoAlpha`). For lists use `ScrollTrigger.batch` with a
  `gsap.set` first so nothing flickers.
- Test: phone run that scrolls to the bottom and confirms no element is left hidden and no console errors.

## Previews
- `appplanetusa.com/concepts/movie-motion/`: the Taste redesign of the movie page plus GSAP motion (source `previews/movie-motion/`).
- `appplanetusa.com/concepts/movie-compare-motion/`: current, new, new + motion side by side, live (`previews/compare.html`).
