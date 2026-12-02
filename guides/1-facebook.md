# Step 1: Facebook Page ID and token

You need two things: your **Page ID** and a **Page token** that never expires.
Use a computer browser (not the phone app).

## A. Make a developer account and an app

1. Go to **https://developers.facebook.com** and log in with the Facebook account that manages your page.
2. Click **Get Started** (first time only) and finish the short sign-up.
3. Click **My Apps** → **Create App**.
4. App name: anything, e.g. `My Page Bot`. Click Next.
5. Use case: choose **"Manage everything on your Page"** (if you don't see it, choose **Other** → **Business**).
6. Finish creating the app.

## B. Get a token

1. Open **https://developers.facebook.com/tools/explorer**
2. On the right side, under **Meta App**, choose your new app.
3. Under **User or Page**, choose **Get User Access Token**.
4. Click **Add a Permission** and tick these 5:
   - `pages_show_list`
   - `pages_read_engagement`
   - `pages_manage_posts`
   - `pages_manage_engagement`
   - `publish_video`
5. Click **Generate Access Token**. A Facebook window opens: choose **your page**, then allow everything.

## C. Make the token long-lasting

1. Copy the token from the **Access Token** box.
2. Open **https://developers.facebook.com/tools/debug/accesstoken**, paste it, click **Debug**.
3. At the bottom click **Extend Access Token**, then copy the new long token it shows.
4. Go back to the **Graph API Explorer** tab. Paste the long token into the **Access Token** box.
5. In the query box type `me/accounts` and click **Submit**.
6. You will see your page. Copy two things into a notepad:
   - `"id"` → this is your **FB_PAGE_ID**
   - `"access_token"` → this is your **FB_PAGE_TOKEN**

**Check it:** paste the FB_PAGE_TOKEN into the Access Token Debugger again. "Expires" should say **Never**.

⚠️ Keep this token secret. Anyone who has it can post on your page.

## D. Make the app Live (so everyone can see the posts)

1. In your app, open **App settings → Basic**.
2. Add a **Privacy Policy URL**. A free privacy-policy generator page or a simple Google Sites page is fine.
3. Choose a **Category** and save.
4. At the top, switch **App Mode** from Development to **Live**.

You don't need "App Review", because you only post to your own page.

## If the token stops working later
You changed your Facebook password, or removed the app from your page. Do steps B and C again, then
update the `FB_PAGE_TOKEN` secret on GitHub (see guide 3). The bot also tells you in the error message.
