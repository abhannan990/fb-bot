# Automatic Sports Facebook Page Bot

This bot runs on GitHub for free, so your laptop can stay off.
Every 10 minutes it:

1. Reads the latest news from about 30 sports websites plus Google News (cricket, football, tennis, F1...).
2. Picks the newest story it has not posted yet. Breaking results go first. The same story from 5 sites is posted only once.
3. Asks AI (Gemini, free) to write an exciting caption in its own words: key stats, an opinion, a question for fans, and hashtags.
4. Finds **real, free-to-use photos** of the players and teams (Wikimedia Commons, Openverse, Pexels, Pixabay) and edits them
   into a **1080x1080 post** (full photo, big headline with a coloured key word, stat badge, logo, credits) or a **reel**
   (a different photo in every scene with zoom and pan, boxed news-style text, a big counting stat, AI voice and music).
5. Posts it to your Facebook Page and puts the source link in the first comment.

Extra growth features:
- During peak hours (1-3 pm and 7 pm to midnight, Pakistan time) every 2nd post is a reel. Reels reach the most new people.
- Every day at 9 pm it posts a **fan debate** question ("Who is the best captain right now?"). Lots of comments means more reach.
- Captions never use "Like if / Share if / Tag friends". Facebook punishes that.
- Only free-licence photos are used, with the photographer credited. Press photos and match videos are never used, so there are no copyright strikes. AI voice or AI images are labelled.

## Setup (about 30-45 minutes, one time)

Follow these guides in order:

1. [guides/1-facebook.md](guides/1-facebook.md): get your Facebook Page ID and token
2. [guides/2-ai-key.md](guides/2-ai-key.md): get a free Gemini key
3. [guides/3-github.md](guides/3-github.md): put the bot on GitHub and switch it on
4. [guides/4-change-settings.md](guides/4-change-settings.md): change page name, logo, music, schedule, niche

## Files

| File | What it is |
|---|---|
| `config.yaml` | All settings. Edit this one. |
| `assets/logo.png` | Put your page logo here (square PNG). If it is missing, a round badge with your initials is used. |
| `assets/music/` | Put royalty-free mp3 files here for reels. If it is empty, a simple beat is generated. |
| `data/state.json` | What has already been posted (the bot updates it itself). |
| `data/history.jsonl` | A log of every post. |
| `bot/` | The program code. You don't need to touch it. |
