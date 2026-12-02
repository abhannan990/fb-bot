# Automatic Sports Facebook Page Bot

A global sports page that runs by itself, with your laptop off.

**Live results.** It checks live scores (football, NBA, NFL, UFC, F1) every 45 seconds. When a match ends,
it posts a **FULL TIME** card with the score, the scorers and team colours, about 1 minute later (server mode).

**News.** It reads about 40 sports sites plus Google News (football, cricket, NBA, NFL, F1, tennis, UFC, boxing, golf).
Each new story is posted right away, with breaking stories first. Sports are mixed, and the same story from many sites is posted only once.

**Captions.** AI (Gemini, free) writes in its own words, specific to the story: score, star player, turning point,
what it means, and one question for fans. It never invents facts and never uses "Like if / Share if" bait.

**Pictures.** It uses **real, free-licence photos**: first photos of the actual match, then the newest photos of the players
(Wikimedia Commons, Openverse, Pexels, Pixabay). They are edited into a pro design with team colours, a big headline, a stat badge
or scoreboard, your logo, and photographer credits. Press photos are never used.

**Reels only for big stories** (finals, superstar news, big-team results). A reel shows a different photo in every scene,
a scoreboard, a counting stat and an AI voice telling the actual story. Everything else is a picture post.

**Daily fan debate** at 9 pm (Pakistan time) to get comments.

## Setup (about 30-45 minutes, one time)

Follow these guides in order:

1. [guides/1-facebook.md](guides/1-facebook.md): get your Facebook Page ID and token
2. [guides/2-ai-key.md](guides/2-ai-key.md): get a free Gemini key
3. [guides/3-github.md](guides/3-github.md): put the bot on GitHub and switch it on
4. [guides/4-change-settings.md](guides/4-change-settings.md): change page name, logo, music, schedule, niche
5. [guides/5-oracle-server.md](guides/5-oracle-server.md): **fastest mode**, a free always-on server (results in about 1 minute)

GitHub alone works too (steps 1-3), but it only checks every 5 minutes and often starts late.

## Files

| File | What it is |
|---|---|
| `config.yaml` | All settings. Edit this one. |
| `assets/logo.png` | Put your page logo here (square PNG). If it is missing, a round badge with your initials is used. |
| `assets/music/` | Put royalty-free mp3 files here for reels. If it is empty, a simple beat is generated. |
| `data/state.json` | What has already been posted (the bot updates it itself). |
| `data/history.jsonl` | A log of every post. |
| `bot/` | The program code. You don't need to touch it. |
