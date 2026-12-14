# Shorts post queues

The poster (shorts-post.yml) posts story4/post/<ch>.json with secret YT_<CH>_REFRESH_TOKEN.
12 Dec: the two tokens were added the other way round, so:

- factory.json  -> posts to the **What If You 3D** channel (YT_FACTORY_REFRESH_TOKEN)
- whatif.json   -> posts to the **How It's Made** channel (YT_WHATIF_REFRESH_TOKEN)

Put What If reels in factory.json and How It's Made reels in whatif.json (until the secrets are swapped).
- cricket.json  -> posts to **AH CRICKET** (cooking reels; token YT_REFRESH_TOKEN, poster entry added in PR 57)


To pause a channel without the Actions variables: rename story4/post/<ch>.json to <ch>.paused.json (poster then finds no queue).
