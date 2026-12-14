# Shorts post queues

The poster (shorts-post.yml) posts story4/post/<ch>.json with secret YT_<CH>_REFRESH_TOKEN.
12 Dec: the two tokens were added the other way round, so:

- factory.json  -> posts to the **What If You 3D** channel (YT_FACTORY_REFRESH_TOKEN)
- whatif.json   -> posts to the **How It's Made** channel (YT_WHATIF_REFRESH_TOKEN)

Put What If reels in factory.json and How It's Made reels in whatif.json (until the secrets are swapped).
- cricket.json  -> posts to **AH CRICKET** (cooking reels; token YT_REFRESH_TOKEN, poster entry added in PR 57)

## Paused 14 Dec 13:56 UTC (person: focus on Military + What If only)
football, cricket, markets, whatif (= How It's Made) queues were renamed to <ch>.paused.json, so the poster finds no queue and posts nothing there.
To resume a channel: rename <ch>.paused.json back to <ch>.json. (Actions variables POST_<CH>=off could not be set from Claude's sandbox.)
