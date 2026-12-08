<?php
/**
 * Near-live view tally: run every 5 minutes by a cPanel cron job
 *   php /home1/thrypjmy/public_html/website_05f463c5/admin/views-cron.php
 * Re-checks the views of members' clips that are due (new clips every 5–10 minutes, older ones
 * less often) using the shared Upload-Post analytics budget, so My stats stays close to live
 * even when nobody has it open.
 */
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require __DIR__ . '/lib.php';
// Housekeeping (load, 2026-12-01), before the views work: add up affiliate link clicks, and clear
// out old rate-limit, sign-in and session files so a big crowd can't fill the hosting file quota.
try { cn_aff_fold_clicks(); } catch (Throwable $e) {}
try { cn_aff_sync_if_stale(); } catch (Throwable $e) {}   // affiliate sales reach every dashboard within ~10 minutes (2026-12-08)
try { cn_cleanup_files(); } catch (Throwable $e) {}
if ((string)(cn_config()['uploadpost_key'] ?? '') === '') exit(0);
// Never let two runs overlap (a slow run could otherwise collide with the next one).
$lock = fopen(CN_DATA . '/views-cron.lock', 'c');
if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) exit(0);
$t = microtime(true);
$r = cn_stats_background(70);   // leave ~10 of the 80-per-5-minutes budget for the Stats page itself
$camps = cn_camp_sync_all();     // copy the new view counts into campaign posts
if ($r['checked'] > 0 || $r['due'] > 0 || $camps > 0) {
  printf("%s members=%d due=%d checked=%d campaigns=%d in %.1fs\n", date('c'), $r['members'], $r['due'], $r['checked'], $camps, microtime(true) - $t);
}
