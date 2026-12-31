# 3D UI (Three.js) for our pages

Joseph, 2026-12-31: "Then ThreeUI Skill" / "3UI".

No public skill is named exactly "ThreeUI"/"3UI". Used instead:
- **3D UI** (`sickn33/agentic-awesome-skills`, `skills/design-it/3d-ui`, prose CC-BY-4.0, code MIT): real depth (things move
  toward the viewer), perspective, and gentle rotation that follows the finger or mouse.
- **threejs** (`MengTo/Skills`, `agent-skills/web-design/threejs`, MIT): scene/camera/renderer, pixel-ratio cap, resize, cleanup.
(`nirholas/three-ui` is not public and is a platform workflow, not a design guide; not used.)
Install when needed (not stored here): `git clone --depth 1 https://github.com/MengTo/Skills` and the sparse path above.

## Our rules for 3D
- 3D is extra, never the only way: the normal list/buttons stay below it, and without WebGL the 3D part hides (`.no3d`).
- Calm: slow easing, auto-turn every few seconds only while nobody touches it, stops when off screen, still for
  "reduce motion". Tilt at most about 10 degrees. Pixel ratio capped at 2.
- Images used as 3D textures must come from the same site (copy them next to the page) or WebGL refuses them.
- Pictures always face the viewer (cover-flow ring); never show a poster from behind.
- Test with headless Chrome using SwiftShader (`--use-gl=angle --use-angle=swiftshader`), phone and desktop, no console errors.

## Previews
- `appplanetusa.com/concepts/movie-3d/`: movie page (Taste + GSAP) with a 3D poster ring for "Pick their adventure", pointer
  tilt on the front poster and 3D hover cards (source `previews/movie-3d/`).
- `appplanetusa.com/concepts/movie-compare-3d/`: current, new with motion, new with 3D side by side (`previews/compare.html`).
