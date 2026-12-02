# Step 4: Change settings

All settings are in **`config.yaml`**. On GitHub, open the file, click the ✏️ pencil, change it, then click **Commit changes**.
The next run uses the new settings.

| I want to... | Change this |
|---|---|
| Change the page name on pictures | `page_name` |
| Use my own logo | Upload a square `logo.png` into the `assets` folder |
| Change colours | `colors` under your niche (background, accent) |
| Post at night too | `active_hours: [0, 24]` |
| Limit posts per day | `max_posts_per_day: 25` (0 = no limit) |
| More or fewer reels | `reel_every` and `reel_every_peak` (0 = no reels) |
| Every breaking result as a reel | `breaking_reels: true` |
| Change the reel voice | `voice` (e.g. `en-GB-RyanNeural`, `en-IN-PrabhatNeural`) |
| Turn off the 9 pm fan debate | `debate_post_hour: -1` |
| Add or remove a news website | add or remove its RSS link under `feeds` |
| Block a topic | add a word to `banned_words` |
| Switch to Claude | `ai_provider: claude` (needs `ANTHROPIC_API_KEY`) |

## Another niche (news, showbiz...)
`config.yaml` already has `news` and `showbiz` niches. For a second page, make a copy of the repo,
set `niche: showbiz` in the copy, and add that page's own `FB_PAGE_ID` and `FB_PAGE_TOKEN` secrets.

## Growth tips (things the bot can't do for you)
- Reply to comments in the first hour. Facebook shows posts with active chats to more people.
- Pin your best reel to the top of the page.
- Invite people who liked a post to follow the page (click the likes → "Invite").
- Watch out: posting a lot can make Facebook show each post to fewer people. If reach drops,
  set `max_posts_per_day` to about 20-30 and keep the best stories only.
