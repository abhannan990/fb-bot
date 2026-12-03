# Guide 6 - Post every reel to YouTube Shorts too (free, one-time setup, ~15 minutes)

The bot uploads each reel to your YouTube channel by itself. It needs 3 secrets.
Never paste these values in a chat - only into GitHub secrets.

## A. Make a Google Cloud project and turn on the YouTube API
1. Open https://console.cloud.google.com/ and sign in with the Google account that owns your YouTube channel.
2. Top bar: project menu -> **New project** -> name it `alfha-bot` -> Create. Make sure it is selected.
3. Open https://console.cloud.google.com/apis/library/youtube.googleapis.com -> **Enable**.

## B. Consent screen (who is allowed to use the app = only you)
1. Open https://console.cloud.google.com/auth/overview -> **Get started**.
2. App name `alfha-bot`, support email = your email -> Next. Audience: **External** -> Next. Contact email -> Next -> Create.
3. Left menu **Audience** -> click **Publish app** -> Confirm.
   (Important: if you skip this, the key stops working after 7 days.)

## C. Make the client ID
1. Left menu **Clients** -> **Create client**.
2. Application type: **Web application**, name `alfha-bot`.
3. Under **Authorised redirect URIs** add: `https://developers.google.com/oauthplayground`
4. Create. Copy the **Client ID** and **Client secret** somewhere safe for 5 minutes.

## D. Get the refresh token (in the browser, no code)
1. Open https://developers.google.com/oauthplayground
2. Click the gear icon (top right) -> tick **Use your own OAuth credentials** -> paste Client ID and Client secret.
3. Left box "Input your own scopes": type `https://www.googleapis.com/auth/youtube.upload` -> **Authorize APIs**.
4. Choose your YouTube account. If Google says "Google hasn't verified this app": click **Advanced** ->
   **Go to alfha-bot (unsafe)** -> Continue (it is your own app).
5. Click **Exchange authorization code for tokens**. Copy the **Refresh token**.

## E. Put the 3 values in GitHub
GitHub repo -> Settings -> Secrets and variables -> Actions -> **New repository secret**, three times:
- `YT_CLIENT_ID` = the Client ID
- `YT_CLIENT_SECRET` = the Client secret
- `YT_REFRESH_TOKEN` = the Refresh token

Done. The next reel goes to Facebook and YouTube Shorts. The log shows "Posted to YouTube Shorts: ...".

## Good to know
- YouTube allows about **6 uploads a day** for a new API project (the bot makes max 5 reels a day: `reels: max_per_day`).
- New API projects may have uploads set to **private** by YouTube until the project passes their free audit:
  https://support.google.com/youtube/contact/yt_api_form (choose "audit"). If your Shorts show as private, fill this form.
- Turn YouTube off any time in `config.yaml`: `youtube: enabled: false`.
