# Factory 3D Reels (runs on GitHub, laptop off)

Fast restoration Reels for the Factory 3D Facebook Page. Separate from the sports bot: nothing outside
`factory3d/` and `.github/workflows/factory3d-reels.yml` is used or changed.

## How it works
1. **prep**: put a video link in `prep.txt`. The bot downloads it and saves contact sheets in `prep/<id>/`.
2. **plan**: Claude looks at the sheets and writes `plans/<id>_*.json` (shots, flashes, sounds, voice lines),
   then adds a queue item in `queue/`.
3. **queue**: twice a day (9 AM and 6 PM New York) the bot renders the next item and uploads it to the Page.

## Safety
- A creator is posted only if `approved_channels.yaml` has their written permission
  (`permission_proof` + `facebook_monetization_ok: true`). Queue items with `"test": true` are rendered only,
  never posted, and the video is kept as a workflow artifact for 3 days.
- `config.yaml` -> `facebook.mode`: `draft` (you press Publish in Meta Business Suite) until you're happy, then `publish`.

## Settings
- Token: the repo secret `FB_REELS_TOKEN` (falls back to `FB_PAGE_TOKEN`). A user token is swapped for the Page's own token.
- Page: repo variable `FB_REELS_PAGE_ID`, or `facebook.page_id` in `config.yaml`. `status/pages.txt` lists
  the Pages the token can manage after a run.
- Music: `assets/music/sources.txt` (CC BY tracks, downloaded each run; the credit goes into every caption).
- Results and errors: `status/log.txt`.
