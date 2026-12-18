# YouTube API quota increase request (prepared 2026-12-18)

Form (Joseph fills it in, signed in with the Google account that owns the Cloud project):
**https://support.google.com/youtube/contact/yt_api_form** → "I would like to request additional quota".
Google usually first runs a compliance audit, then answers by email (often 1–3 weeks).

Before submitting (done 2026-12-18): privacy.html section 7 "YouTube" (YouTube API Services, YouTube Terms, Google Privacy
Policy, how to revoke access, deletion within 30 days) and terms.html section 14 (YouTube Terms of Service).

## Answers to paste

- **Organization / company name:** App Planet USA (a Georgia Lea company)
- **Website:** https://appplanetusa.com
- **Privacy policy:** https://appplanetusa.com/privacy.html#youtube
- **Terms of service:** https://appplanetusa.com/terms.html
- **Google Cloud project number:** the first number in the OAuth client ID (Google Cloud → Clients), or Cloud console home → Project info.
- **API client name:** App Planet YouTube (internal admin portal at appplanetusa.com/portal, used only by our own staff)
- **Who uses it:** only App Planet USA staff (1–2 people). It is not offered to the public. It manages only the channels we own
  (currently "Emma and Bailey", a children's animated series channel, marked Made for Kids).
- **What the app does:** our admin portal schedules our own videos. Each approved video is uploaded with videos.insert
  (scheduled with publishAt), added to one of our playlists with playlistItems.insert, sometimes given a custom thumbnail
  (thumbnails.set), and checked with videos.list after its publish time. Channel name and counts are shown on our admin page.
  No data about other users or viewers is collected, stored or shared.
- **Current usage:** about 4–6 uploads a day plus playlist adds and status checks (about 7,000–10,000 units/day), which reaches
  the default 10,000-unit limit.
- **Requested quota:** 50,000 units per day.
- **Why:** to post our daily schedule of kids' safety tips, coloring videos and episode Shorts (up to about 25 uploads a day
  in busy weeks, such as holidays) without uploads waiting until the next day.
- **Methods used:** videos.insert, videos.list, videos.delete (only our own not-yet-public uploads), playlists.list,
  playlists.insert, playlistItems.list, playlistItems.insert, thumbnails.set, channels.list.
- **Data storage:** OAuth refresh token and channel name/counts are stored on our own server only; tokens are never shown or
  shared. Removed when we disconnect or when access is revoked.
- **Screenshots / demo (if asked):** screenshots of Admin → YouTube (Status, Connected) and of a scheduled post in
  Admin → Creators showing "Direct: scheduled on YouTube". Hide the keys section in screenshots.
