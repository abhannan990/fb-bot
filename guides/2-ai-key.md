# Step 2: AI key for captions

## Option 1: Gemini (FREE, recommended)
1. Go to **https://aistudio.google.com** and sign in with a Google account.
2. Click **Get API key** → **Create API key**.
3. Copy the key (it starts with `AIza...`). This is your **GEMINI_API_KEY**.

The free plan has a daily limit. If you post a lot (80+ times a day), it can run out for the day.
If that happens, the bot uses Claude as a backup, but only if you also add a Claude key (option 2).

## Option 2: Claude (paid, about 1-5 USD per month)
1. Go to **https://console.anthropic.com** and sign up.
2. **Billing** → add 5 USD credit.
3. **API Keys** → **Create Key** → copy it. This is your **ANTHROPIC_API_KEY**.
4. To use Claude as the main writer, set `ai_provider: claude` in `config.yaml`.

## Photos (free)
The bot uses **real photos that are free to use**, and edits them (crop, colours, text, logo):
- **Wikimedia Commons**: photos of the actual players and teams in the story. No key needed.
- **Openverse**: millions of Creative Commons photos. No key needed.
- **Pexels** and **Pixabay** (optional, more sports photos). Both are free:
  - Pexels: **https://www.pexels.com/api** → sign up → copy your key → GitHub secret `PEXELS_API_KEY`
  - Pixabay: sign up at **https://pixabay.com**, then open **https://pixabay.com/api/docs** → your key is shown
    in green → GitHub secret `PIXABAY_API_KEY`

Every post shows the photographer and licence (for example "Photo: John Smith / CC BY-SA 4.0 / Wikimedia Commons"),
as these licences require. Press photos (Getty, AP, Reuters, club photos) are **never** used, because they would
get your page copyright strikes. An AI image is used only when no real photo is found.

## Voice and music cost nothing
- AI background images (only a backup) come from Pollinations.ai (free, no key).
- The voice in reels is a free Microsoft neural voice (no key).
- Music: if `assets/music/` is empty, a simple beat is generated. For better music, download free tracks from the
  **YouTube Audio Library** or **Pixabay Music** (choose "no attribution required") and put the mp3 files in `assets/music/`.
