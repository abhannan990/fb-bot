# Step 8: Let Facebook go live without pressing the button

Today Facebook needs a person to press **Go live** because the bot's app is not approved for Facebook's
**Live Video API**. Once it is approved, the bot creates the live video itself before each match
(the code is ready: it uses your existing `FB_PAGE_ID` and `FB_PAGE_TOKEN`) and it goes live by itself.

Facebook asks for two things: **business verification** and **App Review** for the Live Video API.
Both are free. Review usually takes a few days to a few weeks.

## A. Business verification (one time)
1. Go to **https://business.facebook.com/settings** → **Security Center** → **Start verification**.
2. Enter your business details exactly as on an official document (a utility bill, bank statement,
   tax/NTN certificate or business registration in your name or your business name).
3. Upload the document and confirm by phone or email. Wait for the "Verified" message.
4. In **https://developers.facebook.com/apps** → your app → **App settings → Basic**, connect the app to this
   business (Business Manager / Business portfolio field).

## B. Ask for the Live Video API
1. **developers.facebook.com/apps** → your app → **App Review → Permissions and features**.
2. Find **Live Video API** → **Request advanced access**. Also make sure `publish_video`,
   `pages_manage_posts` and `pages_read_engagement` have advanced access (request them in the same submission
   if they don't).
3. Fill the form with the text below, and attach the screen recording (part C).

### Text to paste: "How will your app use this feature?"
> Our app runs the automated live streams of our cricket Facebook Page ("Alfha"). Before each match it uses the
> Live Video API to create a live video on our own Page (POST /{page-id}/live_videos with status LIVE_NOW),
> sends the stream from our streaming server to the returned stream URL, and ends the live video when the match
> finishes (POST /{live-video-id} with end_live_video=true). The stream shows the live score, ball-by-ball
> graphics and commentary. The app only manages live videos on Pages we own and administer; it does not
> access other users' data. Without this feature an admin must start every stream by hand in Live Producer.

### Text to paste: "Step-by-step instructions for the reviewer"
> 1. The app is a server-side tool with no login screen for other users; it acts only on our own Page.
> 2. The screen recording shows: the streaming server starting before a match, the live video created on the
>    Page through the API, the live broadcast running on the Page, and the API call that ends it.
> 3. Page: https://www.facebook.com/profile.php?id=100094335510420

## C. The screen recording (2-3 minutes)
Record your screen (phone or computer) showing:
1. GitHub → **Actions → Go live (YouTube / Facebook) → Run workflow** (or the automatic start).
2. Your Facebook Page with the live video appearing and playing.
3. The live video ending at the end, and the finished video on the Page.

## D. After approval
Make a new Page token (guide 1, part B and C) so it carries the approved permissions, and update the GitHub
secret `FB_PAGE_TOKEN`. Then **remove** the secret `FACEBOOK_STREAM_KEY`: without it the bot uses the API and
goes live by itself.

## Until then
- Facebook: someone presses **Go live** in Live Producer (keep the same persistent stream key).
- YouTube needs no approval: with **Auto-start** on, it goes live by itself. Add `YOUTUBE_STREAM_KEY` once your
  24-hour wait is over.
