# Step 7: Free live cricket stream (YouTube first)

## Quickest way: automatic, from GitHub (no server needed)
1. Do [guide 6](6-youtube.md) once (3 YT_ secrets). The bot then makes a new YouTube live video for every match
   by itself, with the match in the title. No stream key to copy, ever.
   (Old way, still works as a fallback: a fixed stream key in the secret `YOUTUBE_STREAM_KEY`, part A below.)
2. Live streaming must be on for the channel (part A, step 2: the first time YouTube waits 24 hours).
3. That's all. Every 10 minutes GitHub checks for a Pakistan match. It goes on air **10 minutes before the
   start** with a "Starting soon" screen and countdown, then streams the whole match in Urdu and stops at the end.
   - Pause it: **Settings → Secrets and variables → Actions → Variables** → `LIVE_ENABLED` = `false`.
   - Other teams: variable `LIVE_TEAM` (e.g. `Pakistan,Lahore Qalandars`). Quality: `LIVE_HEIGHT` = `720` or `1080`.
   - Test matches are skipped (a 5-day stream would sit on frozen screens at breaks).
   - Start by hand any time: **Actions → Go live (YouTube) → Run workflow**.

The server way below is for later, if you want it to run on your own free server instead.


The stream waits for Pakistan's next live match and goes live by itself. Every ball comes from ESPN's free
score feed. The bot writes its own commentary line with Gemini (free), reads it out with two free voices,
and shows the live screen with photos, the score, the partnership, the bowler's figures and pop-ups for
SIX, FOUR, WICKET, 50 and 100. When the match ends it says goodbye and goes off air.

Everything here is free. Start on **YouTube**. Add **Facebook** once the page has 100 followers and is
60 days old (Facebook does not allow live videos before that).

You need the free Oracle server from [step 5](5-oracle-server.md) first.

## A. Get your YouTube stream key (5 minutes, one time)
1. On a computer, open **https://studio.youtube.com** with the channel you want to stream on.
2. Click **Create** (top right) → **Go live**. The first time, YouTube asks you to verify your phone number
   and then waits **24 hours** before live streaming is switched on. Do this today.
3. When it's ready, click **Stream** on the left. Under **Stream settings**, find **Stream key**.
4. Next to **Select stream key**, choose **Create new stream key** → name it `Alfha live` → type
   **Variable**. Copy the key. Keep it secret: anyone with it can stream on your channel.
5. In the same page, turn **Auto-start** ON and **Auto-stop** ON. Then the stream starts and ends by itself.
6. Under **Settings → Advanced**, tick **Altered or synthetic content** (the commentary is AI).

## B. Turn on the stream on your server (5 minutes)
1. Log in to your server (step 5, part C).
2. Paste this and press Enter:
   ```
   bash ~/fb-bot/server/install-live.sh
   ```
3. Open the settings file: `nano ~/bot-data/.env`
4. Fill in:
   - `YOUTUBE_STREAM_KEY=` your key from part A
   - `GEMINI_API_KEY=` should already be there from the bot. If not, see [step 2](2-ai-key.md).
   - `LIVE_TEAM=Pakistan` (any words from the match name, comma separated, e.g. `Pakistan,Lahore Qalandars`)
5. Save: **Ctrl+O**, **Enter**, **Ctrl+X**. Start it:
   ```
   sudo systemctl restart alfha-live
   ```
6. Watch what it does: `journalctl -u alfha-live -f` (Ctrl+C stops watching, the stream keeps running).
   Between matches it says nothing and checks every 5 minutes.

## C. Later: Facebook too (after 100 followers)
1. Facebook page → **Live video** → **Streaming software** → copy the **Stream key**.
   Pick **Use a persistent stream key** so the same key works every match.
2. `nano ~/bot-data/.env` → `FACEBOOK_STREAM_KEY=` your key → save → `sudo systemctl restart alfha-live`.
   It now goes live on YouTube and Facebook at the same time.

## Settings you can change (in ~/bot-data/.env)
| Setting | What it does |
|---|---|
| `LIVE_TEAM` | Which matches to stream (words from the match name) |
| `LIVE_HEIGHT` | `720` (default on the server, smooth on the free server) or `1080` (needs 4 OCPU) |
| `LIVE_VOICE_1` / `LIVE_VOICE_2` | The two commentators' voices (default `en-GB-RyanNeural`, `en-IN-NeerjaNeural`) |
| `LIVE_AI_GAP` | Seconds between AI lines on ordinary balls (default 7, keeps inside Gemini's free limit) |

## Good to know
- The free Oracle server should be the **Ampere 4 OCPU, 24 GB** shape for 1080p. With 1 OCPU, keep 720p.
- Breaks, rain and stumps: if no ball is bowled for 25 minutes the stream ends, and starts again when play resumes.
- The last stream is also saved on the server as `~/bot-data/last-stream.mp4` (good for highlight Reels).
- Test without going live: on GitHub, **Actions → Live stream test (replay) → Run workflow**. It replays the
  end of a finished match and gives you the video to download.
- Photos come from the free photo library. To use your own photo for a player, add it to `assets/players/`.
