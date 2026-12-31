#!/usr/bin/env bash
# Download Taste Skill into the scratchpad (not the repo) and strip its Stop hook. Prints the skill folder.
set -e
D="${TASTE_DIR:-${TMPDIR:-/tmp}/taste-skill}"
[ -d "$D/src/.git" ] || git clone -q --depth 1 https://github.com/Leonxlnx/taste-skill "$D/src"
S="$D/src/skills/taste-skill"
python3 - "$S/SKILL.md" <<'PY'
import re,sys
p=sys.argv[1]; s=open(p).read()
s=re.sub(r'\nhooks:\n(?:  .*\n|    .*\n|      .*\n|        .*\n|          .*\n)+', '\n', s, count=1)
open(p,'w').write(s)
PY
grep -q '^hooks:' "$S/SKILL.md" && { echo "hook still present" >&2; exit 1; }
echo "$S"
