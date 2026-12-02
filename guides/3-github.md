# Step 3: Put the bot on GitHub and switch it on

## A. Make the repository
1. Make a free account at **https://github.com**.
2. Click **+** (top right) → **New repository**.
3. Name: `fb-bot`. Choose **Public**.
   - Why public? Public repos get **unlimited free run time**. A bot that checks every 10 minutes needs that.
     A private repo gets only 2,000 free minutes a month, which runs out in about a week.
   - Your keys stay **secret** anyway, because they go in "Secrets" (below), never in the files.
4. Click **Create repository**.

## B. Upload the files
1. Unzip `fb-bot.zip` on your computer.
2. On the new repo page click **uploading an existing file**.
3. Open the unzipped folder, select **everything inside it** (including the `.github` folder), and drag it into the page.
4. Click **Commit changes**.

⚠️ Check that the folder `.github/workflows` is now in your repo. On Mac, hidden folders like `.github` are not
shown. If it is missing: click **Add file → Create new file**, type the name `.github/workflows/bot.yml`, open
`bot.yml` from the zip with Notepad, copy everything into the page, and click **Commit**.

## C. Add your secret keys
In your repo: **Settings → Secrets and variables → Actions → New repository secret**. Add each one:

| Name | Value |
|---|---|
| `FB_PAGE_ID` | from guide 1 |
| `FB_PAGE_TOKEN` | from guide 1 |
| `GEMINI_API_KEY` | from guide 2 |
| `ANTHROPIC_API_KEY` | optional (Claude) |
| `PEXELS_API_KEY`, `PIXABAY_API_KEY` | optional, more free photos (guide 2) |
| `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` | optional, for error alerts on Telegram |

## D. Test it, then switch it on
1. Go to the **Actions** tab. If it asks, click **I understand my workflows, go ahead and enable them**.
2. Click **Facebook bot** (left) → **Run workflow** → mode **check** → **Run workflow**.
   Open the run to read the result. It should say "Token works" and list the latest stories.
3. Run again with mode **preview**. When it finishes, scroll down to **Artifacts** and download `bot-output`
   to see the picture or reel and caption. Nothing is posted yet.
4. Happy? Run with mode **now**. It posts to your page.
5. **Switch on automatic posting:** **Settings → Secrets and variables → Actions → Variables tab → New repository variable**.
   Name `BOT_ENABLED`, value `true`. From now on it runs **by itself every 10 minutes**. You can turn your laptop off. 🎉
   (To pause it, change the value to `false`.)
6. Before step 5, make the repo **public**: **Settings → General →** scroll to the bottom **→ Change visibility → Public**.
   Private repos only get 2,000 free minutes a month, which a 10-minute schedule uses up in about two weeks.

## Errors and alerts
- When a run fails, GitHub **emails you** automatically.
- To see what happened: **Actions** tab → click the red ❌ run → **Run bot** step.
- The most common problem is an expired Facebook token. Make a new one (guide 1) and update `FB_PAGE_TOKEN`.
- If the "Save what was posted" step fails: **Settings → Actions → General → Workflow permissions → Read and write**.

## To pause the bot
Set the variable `BOT_ENABLED` to `false` (step 5). Set it back to `true` to start again.
