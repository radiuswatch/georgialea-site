# Shorts Factory (Emma & Bailey)

Joseph 2026-12-10: "Can we build a system … that speeds up this process" → "Yes build it".
One spec per Short → generation requests → automatic take picking, mumble trimming and word timing → template video →
self-check → portal posts. Joseph only answers three times: words, credits, schedule. Workflow: `/short` skill.

| File | Where it runs | What it does |
|---|---|---|
| `factory.py` | Higgsfield sandbox | `plan` `fetch` `check` `build` `qa` (see the top of the file) |
| `autocolor.py` | Higgsfield sandbox | colors a line drawing in 4 stages (copy of `docs/emma-bailey/shorts/autocolor.py`) |
| `post.py` | here | adds finished Shorts to `creators.json` as approved, made-for-kids YouTube posts |
| `specs/*.json` | both | one per Short |

## Spec fields
- All: `slug`, `kind` (`song` / `story` / `coloring`), `title`, `yt_title`, `description`, `hashtags`, `playlist`,
  `date` (YYYY-MM-DD), `time` (ET, default 18:30), optional `top` (pill text), `end_card`, `seed` (footage offset).
- `song`: `sung` = every line in the order it is sung, choruses repeated. `"# Verse"` lines only label the music prompt.
  `(woof)` inside a line = a bark there. An answer line is `{"say": "Safe paws!", "card": "SAFE PAWS!", "color": "green"}`.
  `evie` = the narrator's last line. Optional `duration` (default 38), `takes` (default 2), `music_style`.
- `story`: `pictures` = [{`prompt`, `line`, optional `card` (on-screen text when it differs from the line)}].
- `coloring`: `picture` (line-art prompt), `subtitle`.

## Sandbox inputs
`~/ytad/trailer.mp4` (our footage, used only before 100 s), `~/ytad/bed.mp3` (our own music bed). If the sandbox was
reset, restore both from Higgsfield media before building. Bark: Epidemic "Animals, Dog, Bark, Small 01",
`epidemic_sound:952d0276-b09d-41ae-8ffc-8d9acc52560f`, one licensed download per video.

## How the automatic parts work
- **Word timing:** whisper word times; each approved line is found in order by letter-level matching, so a slurred
  word ("paws" heard as "pods") still lines up and a repeated chorus lands on the next repeat.
- **Take picking:** the take whose words match the approved lines best (and finds the most lines) wins.
- **Mumble trimming:** voice lines are cut to start just before the first approved word and end after the last.
- **Self-check:** length ≤ 3 min, 1080x1920, loudness about -16 LUFS, no missing song lines, contact sheet.
