# Scrolling each platform

Read-only, one tab, a pause of a couple of seconds after each page loads. Never click Like, Follow, Reply, Share, Save, Message or anything that sends, and never type in a comment box. Clicking a "comments" count or a "Comments" tab to open the comments is fine.

The scripts below just read the page (run them with the browser's JavaScript tool). Sites change their layouts, so if a script returns nothing, take a screenshot and read the page text instead (`get_page_text`, or scroll and read). Some browser tools hide links that contain `?` and show `[BLOCKED: ...]` instead; that's why the scripts return ids, so you can build the link yourself.

## TikTok

- **Search:** `https://www.tiktok.com/search?q=chatgpt%20for%20beginners`
- **List the videos:**
  ```js
  [...new Set([...document.querySelectorAll('a[href*="/video/"]')].map(a => a.href))].slice(0, 15)
  ```
- **Open one** (its URL), then click the **Comments** tab in the right-hand panel if it's showing "You may like". Scroll inside the comment list 2 or 3 times to load more.
- **Read the comments:**
  ```js
  [...document.querySelectorAll('[data-e2e="comment-level-1"]')].map(t => {
    let c = t; for (let i = 0; i < 8 && c && !c.querySelector('[data-e2e="comment-username-1"]'); i++) c = c.parentElement;
    const u = c && c.querySelector('[data-e2e="comment-username-1"]');
    const a = u && (u.closest('a') || u.querySelector('a'));
    return {name: u ? u.innerText : '', profile: a ? a.href : '', text: t.innerText};
  })
  ```
- **Link for the list:** the video URL. Profile: `https://www.tiktok.com/@handle`.

## YouTube

- **Search:** `https://www.youtube.com/results?search_query=chatgpt+for+beginners`
- **List the videos:**
  ```js
  [...document.querySelectorAll('a#video-title')].slice(0, 12).map(a => ({id: new URL(a.href).searchParams.get('v'), title: a.title}))
  ```
- **Open one** at `https://www.youtube.com/watch?v=ID`, pause it, and scroll down about 10 times so the comments load (scroll again for more).
- **Read the comments:**
  ```js
  document.querySelector('video')?.pause();
  [...document.querySelectorAll('ytd-comment-thread-renderer')].map(t => {
    const a = t.querySelector('#author-text'), c = t.querySelector('#content-text'), p = t.querySelector('#published-time-text a');
    let lc = ''; try { lc = new URL(p.href).searchParams.get('lc') || ''; } catch (e) {}
    return {name: a ? a.innerText.trim() : '', channel: a ? a.getAttribute('href') : '', comment_id: lc, when: p ? p.innerText : '', text: c ? c.innerText : ''};
  })
  ```
- **Link for the list:** `https://www.youtube.com/watch?v=ID&lc=COMMENT_ID` goes straight to their comment. Profile: `https://www.youtube.com` + the `channel` path (like `/@name`).

## Instagram

- **Search:** `https://www.instagram.com/explore/search/keyword/?q=chatgpt%20for%20beginners` (needs the user to be logged in to Instagram in that browser).
- **List the posts:**
  ```js
  [...new Set([...document.querySelectorAll('a[href*="/p/"], a[href*="/reel/"]')].map(a => a.href))].slice(0, 15)
  ```
- **Open one** (its URL) and read the page text: the caption comes first, then each comment as the username, how long ago, the comment, and "Reply". Scroll the comments to load more.
- **Link for the list:** the post URL. Profile: `https://www.instagram.com/username/`.

## Facebook

- **Search:** `https://www.facebook.com/search/posts?q=how%20do%20I%20use%20chatgpt` (posts) or `https://www.facebook.com/search/videos?q=...` (videos). Needs the user to be logged in to Facebook in that browser. Only use posts that are public or in public groups; skip private groups.
- **Public groups are the best place on Facebook:** people there ask for help in their own words. Search `https://www.facebook.com/search/groups?q=chatgpt%20for%20beginners`, open a group marked **Public**, scroll its feed, and open posts that are questions or complaints. Each post's own address (`/groups/.../posts/NUMBER/`) is the link for the list.
- **Open the comments:** find the post's comment count button (for example "Comment on [name]'s post, 153 comments") and click it. A box opens with the comments. They start on "Most relevant", which can hide most of them: click that and choose "All comments".
- **Read the comments:**
  ```js
  const box = document.querySelector('[role="dialog"]') || document;
  [...box.querySelectorAll('[role="article"]')].map(a => {
    const link = a.querySelector('a[href*="facebook.com/"]');
    return {text: a.innerText.replace(/\s+/g, ' ').trim(), profile: link ? link.href.split('?')[0] : ''};
  })
  ```
  Each one reads like "Name · 3w · comment text Reply": the name is before the first "·", the comment is after the time, and "Reply" is the button, not part of what they wrote.
- **Link for the list:** the post's address from the browser's address bar once the post is open (or its "time ago" link). Close the box with Escape when you're done.

## Reddit

Reddit blocks Claude's tools (web search, page reading and Claude in Chrome), so skip it and don't try other ways in.
