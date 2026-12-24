#!/bin/bash
# Add one Spark Studios ad as DRAFT posts on the creators' accounts (Joseph approves each in Admin -> Creators).
#   draft.sh <video.mp4> <caption.txt> <YYYY-MM-DD> <slug>
# Same spread as "The Fine Print" (2026-12-22), 15 minutes apart from 18:00 ET. Never the Emma & Bailey YouTube (kids).
# Put {link} in the caption: each account gets its own tracked link (sparkstudiosai.com/?a=<account>-<slug>), shown in
# Admin -> Studio -> Site visitors. Refuses a caption with a price ($) or an AI tool name. Notes start with "spark-daily:<slug>" (aptube.sh looks for them).
set -e
D=$(cd "$(dirname "$0")" && pwd); R=$(cd "$D/../.." && pwd); V=$1; CAP=$2; DAY=$3; SLUG=$4
[ -f "$V" ] && [ -f "$CAP" ] && [[ $DAY =~ ^20[0-9]{2}-[0-9]{2}-[0-9]{2}$ ]] && [[ $SLUG =~ ^[a-z0-9-]+$ ]] || { echo "usage: draft.sh video.mp4 caption.txt YYYY-MM-DD slug"; exit 1; }
grep -q '{link}' "$CAP" || { echo "Caption needs {link} (the tracked link)."; exit 1; }
grep -q '\$' "$CAP" && { echo "Caption has a price; ads never show prices."; exit 1; }
grep -qiE 'higgsfield|seedance|kling|seedream|veo|sora|nano banana|gpt[- ]?image|midjourney|runway|elevenlabs|openai|claude' "$CAP" && { echo "Caption names an AI tool; never show tool names."; exit 1; }
ST=$(python3 -c "import secrets;print(secrets.token_hex(5))"); W=$(mktemp -d); cp "$V" "$W/$ST.mp4"
(cd "$W" && UPDIR=/home1/thrypjmy/portal-data/creators NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt node "$R/tools/cpanel/upload.mjs" "$ST.mp4" | tail -1)
CAPB=$(base64 -w0 < "$CAP"); B=$(mktemp)
cat > "$B" <<PHP
require_once __DIR__ . '/creator-poster.php';
\$src = pd_dir() . '/creators/$ST.mp4'; if (!is_file(\$src)) { echo "upload missing\n"; exit; }
\$cap = base64_decode('$CAPB'); if (stripos(ltrim(\$cap), '#ad') !== 0) \$cap = '#ad ' . ltrim(\$cap);   // promotions must start with #ad (portal rules check) \$day = '$DAY'; \$slug = '$SLUG'; \$size = filesize(\$src);
\$plan = [['zuri', ['tt','ig','fb']], ['darius', ['tt','ig']], ['elena', ['tt','ig']], ['solomon', ['tt','ig']], ['doglovers', ['tt','ig','fb']], ['catlovers', ['tt','ig']]];
store_update('creators', function (&\$d) use (\$plan, \$src, \$cap, \$day, \$slug, \$size) {
  \$no = max(array_map(fn(\$m) => (int)(\$m['no'] ?? 0), \$d['media'] ?: [['no' => 0]])); \$min = 18 * 60; \$now = date('c');
  foreach (\$plan as [\$cid, \$pl]) {
    foreach (\$d['posts'] as \$q) if ((\$q['creator'] ?? '') === \$cid && str_starts_with(\$q['note'] ?? '', "spark-daily:\$slug ")) { echo "\$cid already has \$slug\n"; continue 2; }
    \$mid = bin2hex(random_bytes(5)); \$stored = bin2hex(random_bytes(5)) . '.mp4'; copy(\$src, pd_dir() . '/creators/' . \$stored);
    \$d['media'][\$mid] = ['id' => \$mid, 'creator' => \$cid, 'name' => "spark-\$slug.mp4", 'stored' => \$stored, 'kind' => 'video', 'tags' => 'ad, spark studios', 'size' => \$size, 'added' => \$now, 'no' => ++\$no];
    \$pid = bin2hex(random_bytes(5));
    \$d['posts'][\$pid] = ['id' => \$pid, 'creator' => \$cid, 'date' => \$day, 'time' => sprintf('%02d:%02d', intdiv(\$min, 60), \$min % 60), 'platforms' => \$pl, 'type' => 'ad',
      'caption' => str_replace('{link}', "sparkstudiosai.com/?a=\$cid-\$slug", \$cap), 'media' => [\$mid], 'ai_label' => true, 'note' => "spark-daily:\$slug Spark Studios daily ad (marketing team; waiting for Joseph's approval)",
      'status' => 'draft', 'created' => \$now, 'log' => [['at' => \$now, 'what' => 'created as a draft by the Spark Studios marketing team']]];
    \$min += 15; echo "draft \$pid \$cid " . implode(',', \$pl) . "\n";
  }
});
@unlink(\$src);
PHP
bash "$D/ck.sh" /home1/thrypjmy/public_html/appplanetusa/portal "$B"; rm -rf "$B" "$W"
