// ClipNow video import relay (Cloudflare Pages Function).
// Campaign videos are usually shared as Google Drive or Dropbox links. Browsers can't download those directly from a
// web page (the sites don't allow it), so the Studio asks this relay instead. It only fetches Google Drive and Dropbox
// files, only for the ClipNow website, and streams the bytes straight through: nothing is stored here.
//
// GET /fetch?url=<Drive or Dropbox file link>   → the video file (Content-Length, X-File-Name)
// GET /fetch?list=<Drive folder link>           → {files:[{id,name,url}]} for a publicly shared folder
const ORIGINS = [/^https:\/\/(www\.)?clipnow\.vip$/, /^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/];
const FILE_HOSTS = /^(drive\.google\.com|docs\.google\.com|drive\.usercontent\.google\.com|(www\.)?dropbox\.com|dl\.dropbox\.com|dl\.dropboxusercontent\.com|[\w-]+\.dl\.dropboxusercontent\.com)$/;
const UA = 'Mozilla/5.0 (compatible; ClipNowImport/1.0; +https://clipnow.vip)';

function cors(origin, extra = {}) {
  return { 'Access-Control-Allow-Origin': origin, 'Access-Control-Expose-Headers': 'Content-Length, X-File-Name, Content-Type', 'Vary': 'Origin', 'Cache-Control': 'no-store', ...extra };
}
function err(origin, status, msg) {
  return new Response(JSON.stringify({ ok: false, error: msg }), { status, headers: cors(origin, { 'Content-Type': 'application/json' }) });
}
function driveId(u) {
  const m = u.pathname.match(/\/(?:file\/d|folders|document\/d|uc)\/([\w-]{10,})/) || [null, u.searchParams.get('id')];
  return m[1] && /^[\w-]{10,}$/.test(m[1]) ? m[1] : null;
}
/** Turns a share link into a direct download link, or null if it isn't one we handle. */
function direct(raw) {
  let u; try { u = new URL(raw); } catch { return null; }
  if (u.protocol !== 'https:' || !FILE_HOSTS.test(u.hostname)) return null;
  if (/google\.com$/.test(u.hostname)) {
    if (/\/folders\//.test(u.pathname)) return { folder: driveId(u) };
    const id = driveId(u); if (!id) return null;
    return { url: `https://drive.usercontent.google.com/download?id=${id}&export=download&confirm=t`, drive: id };
  }
  if (/\/(scl\/fo|sh)\//.test(u.pathname)) return { dropboxFolder: true };
  u.searchParams.delete('raw'); u.searchParams.set('dl', '1');
  return { url: u.toString() };
}
function fileName(res, fallback) {
  const cd = res.headers.get('content-disposition') || '';
  let m = cd.match(/filename\*=UTF-8''([^;]+)/i);
  if (m) { try { return decodeURIComponent(m[1]); } catch {} }
  m = cd.match(/filename="?([^";]+)"?/i);
  return (m ? m[1] : fallback).replace(/[\r\n"]/g, '').slice(0, 200);
}
async function listFolder(origin, id) {
  if (!id) return err(origin, 400, 'That folder link is missing its ID.');
  const r = await fetch(`https://drive.google.com/embeddedfolderview?id=${id}#list`, { headers: { 'User-Agent': UA } });
  const html = await r.text();
  if (!r.ok || !/flip-entry/.test(html)) return err(origin, 403, 'That folder isn’t shared publicly. Ask for a link that “Anyone with the link” can view, or open the folder and copy the link to one video.');
  const files = [];
  for (const m of html.matchAll(/<div class="flip-entry" id="entry-([\w-]+)"[\s\S]*?<div class="flip-entry-title">([^<]*)<\/div>/g)) {
    const name = m[2].replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
    files.push({ id: m[1], name, url: `https://drive.google.com/file/d/${m[1]}/view`, video: /\.(mp4|mov|m4v|webm|mkv|avi)$/i.test(name) });
    if (files.length >= 200) break;
  }
  return new Response(JSON.stringify({ ok: true, files }), { headers: cors(origin, { 'Content-Type': 'application/json' }) });
}

export async function onRequest({ request }) {
  const origin = request.headers.get('Origin') || '';
  if (!ORIGINS.some(rx => rx.test(origin))) return new Response('Not allowed', { status: 403 });
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(origin, { 'Access-Control-Allow-Methods': 'GET', 'Access-Control-Max-Age': '86400' }) });
  if (request.method !== 'GET') return err(origin, 405, 'GET only');
  const q = new URL(request.url).searchParams;
  const d = direct(q.get('list') || q.get('url') || '');
  if (!d) return err(origin, 400, 'Paste a Google Drive or Dropbox link to a video.');
  if (d.folder !== undefined) return listFolder(origin, d.folder);
  if (d.dropboxFolder) return err(origin, 400, 'That’s a Dropbox folder. Open it, click the video, and copy that video’s link instead.');
  const r = await fetch(d.url, { headers: { 'User-Agent': UA }, redirect: 'follow' });
  const end = new URL(r.url);
  if (!FILE_HOSTS.test(end.hostname)) return err(origin, 502, 'That link went somewhere unexpected.');
  const type = (r.headers.get('content-type') || '').toLowerCase();
  if (!r.ok || type.startsWith('text/html') || type.startsWith('application/json')) {
    const why = r.status === 404 ? 'That file wasn’t found. Check the link.'
      : d.drive ? 'Google Drive won’t share that file. Ask for a link that “Anyone with the link” can view, or try again later (Drive limits very popular files).'
      : 'Dropbox won’t share that file. Check the link is a shared link to one video.';
    return err(origin, r.ok ? 403 : r.status === 404 ? 404 : 502, why);
  }
  const h = cors(origin, { 'Content-Type': type || 'application/octet-stream', 'X-File-Name': encodeURIComponent(fileName(r, 'campaign-video.mp4')) });
  const len = r.headers.get('content-length'); if (len) h['Content-Length'] = len;
  return new Response(r.body, { status: 200, headers: h });
}
