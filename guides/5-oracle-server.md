# Step 5: Free Oracle server (fastest posting)

On this server the bot runs **non-stop**: it checks live scores every 45 seconds and news every 2 minutes.
A result is posted about **1 minute** after the final whistle. Oracle's "Always Free" server costs nothing.
You need a debit/credit card only to prove you are a real person (Oracle does not charge it).

⚠️ When the server is running, keep the GitHub variable `BOT_ENABLED` set to `false` (or don't add it),
otherwise both would post and you'd get double posts.

Before you start, make your GitHub repo **public** (Settings → General → bottom → Change visibility → Public),
so the server can download the bot. Your keys are NOT in the repo, so this is safe.

## A. Make the account (10 minutes)
1. Go to **https://www.oracle.com/cloud/free/** → **Start for free**.
2. Fill in your details. **Home region**: pick one near you (for example *UAE East (Dubai)* or *India West (Mumbai)*).
   You can't change it later.
3. Add your card for the check, and finish. Wait for the "account ready" email.

## B. Create the free server (5 minutes)
1. Log in at **https://cloud.oracle.com**.
2. Menu ☰ → **Compute** → **Instances** → **Create instance**.
3. Name: `fb-bot`.
4. **Image and shape** → **Edit**:
   - Image: **Ubuntu** (22.04 or 24.04).
   - Shape: **Ampere** → `VM.Standard.A1.Flex`, 1 OCPU, 6 GB memory (it says "Always Free-eligible").
     If it says no capacity, choose **AMD** → `VM.Standard.E2.1.Micro` instead.
5. **Add SSH keys** → choose **Generate a key pair for me** → click **Save private key** (keep this file safe).
6. Click **Create**. After 1-2 minutes the status becomes green **Running**.
   Copy the **Public IP address** shown on the page.

## C. Open the server's terminal from your browser
1. At the top right of the Oracle page, click the **>_** icon (**Cloud Shell**). A black terminal opens at the bottom.
2. In Cloud Shell click the ⚙️ menu → **Upload** → choose the private key file you saved (it ends in `.key`).
3. Type these two lines (change the file name and IP to yours) and press Enter after each:
   ```
   chmod 600 ssh-key-*.key
   ssh -i ssh-key-*.key ubuntu@YOUR_PUBLIC_IP
   ```
   Type `yes` if it asks. You are now inside your server.

## D. Install the bot (one command)
Paste this and press Enter (takes about 3 minutes):
```
curl -sL https://raw.githubusercontent.com/abhannan990/fb-bot/main/server/install.sh | bash
```

## E. Add your keys and start
1. Type `nano ~/bot-data/.env` and press Enter.
2. Paste your keys after the `=` signs (FB_PAGE_ID, FB_PAGE_TOKEN, GEMINI_API_KEY...).
3. Save: press **Ctrl+O**, then **Enter**, then **Ctrl+X**.
4. Start the bot:
   ```
   sudo systemctl restart fb-bot
   ```
5. Watch it work (press Ctrl+C to stop watching; the bot keeps running):
   ```
   journalctl -u fb-bot -f
   ```

That's it. You can close the browser and turn off your laptop. The bot restarts by itself if the server reboots.

## Everyday things
| I want to... | Do this |
|---|---|
| Change settings | Edit `config.yaml` on GitHub. The server downloads changes within 15 minutes. |
| See what it's doing | Log in (step C) and run `journalctl -u fb-bot -f` |
| Pause the bot | `sudo systemctl stop fb-bot` |
| Start it again | `sudo systemctl start fb-bot` |
| Change a key | `nano ~/bot-data/.env`, then `sudo systemctl restart fb-bot` |
