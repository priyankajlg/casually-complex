# Casually Complex — daily Instagram Reel automation

This starter creates an original typographic Reel, generates a voiceover, commits the MP4 to this **public** GitHub repository so Meta can fetch it, then publishes that exact committed video through Instagram's official API.

## Important
- Instagram publishing requires an Instagram **Professional** account and an access token with publishing permission.
- Never put tokens in source code. Add them as GitHub Actions secrets.
- The repository must be public because this starter uses its raw GitHub URL as the public video host.
- A long-lived Instagram token expires; refresh it before expiry and update the GitHub secret.
- `edge-tts` uses Microsoft's online speech service. This is a free community tool, not an SLA-backed commercial TTS API.
- Gemini free-tier access, model availability and quotas vary by account/region. If the configured model is unavailable, change the `GEMINI_MODEL` repository variable to one available in your AI Studio project.
- This creates clean text-led Reels (not stock-footage montages). It uses original typography, voice and a slow zoom.
- Scheduled GitHub workflows can be delayed. GitHub may disable scheduled workflows in inactive public repositories.

## 1. Create the repository
1. Create a new **public** GitHub repository named `casually-complex`.
2. Upload all files from this project, preserving folders.
3. In Settings → Actions → General, allow GitHub Actions and read/write repository permissions (the workflow also declares `contents: write`).

## 2. Get a Gemini API key
1. Open https://aistudio.google.com/app/apikey
2. Create an API key.
3. In your repository: Settings → Secrets and variables → Actions → New repository secret.
4. Name: `GEMINI_API_KEY`; value: your key.

Repository variable (Settings → Secrets and variables → Actions → Variables):
- `GEMINI_MODEL` = `gemini-3.5-flash-lite` (change if unavailable to your project).

## 3. Prepare Instagram publishing
1. Switch the Instagram account to **Creator** or **Business**: Instagram → Settings and activity → Account type and tools → Switch to professional account.
2. Open https://developers.facebook.com/ and create a Meta app.
3. Add the Instagram product / Instagram API with Instagram Login.
4. Configure the app for your own professional Instagram account and generate an access token with `instagram_business_basic` and `instagram_business_content_publish`.
5. Obtain the Instagram professional account's user ID (`IG_USER_ID`) from the app's Instagram API setup / account lookup.
6. In GitHub → Settings → Secrets and variables → Actions → Secrets, add:
   - `IG_ACCESS_TOKEN` = your long-lived Instagram user access token
   - `IG_USER_ID` = your Instagram professional account ID
7. Add repository variable `META_API_VERSION` with the currently supported version shown in Meta's API setup/docs, e.g. `v25.0` only if your app supports it.

Meta docs:
- https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/
- https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/content-publishing/

## 4. Run a safe first test
1. In `.github/workflows/daily-reel.yml`, temporarily change `PUBLISH_TO_INSTAGRAM` in the final step to `"false"` OR temporarily remove the final publishing step.
2. Open Actions → Casually Complex daily Reel → Run workflow.
3. Check the run log. Confirm a dated MP4 appears in `public/reels/`.
4. Open the raw video URL from the run log / repository and verify it loads without signing in.
5. Re-enable publishing and run manually. Check Instagram.

## 5. Schedule
The workflow is set for 19:00 IST daily (13:30 UTC). GitHub schedule runs may be delayed. To change it, edit the cron expression.

## 6. Notes / troubleshooting
- `401` or `190`: token invalid/expired or wrong token type.
- `OAuthException` / permission error: ensure the app has Instagram Login publishing permission and the account is Professional.
- `Media processing ERROR`: verify the raw MP4 URL is public and accessible; rerun.
- Gemini `404`: model name unavailable; change `GEMINI_MODEL`.
- Gemini `429`: free quota/rate limit reached; wait or change project/model.
- Do not commit `.env`, API keys, or access tokens.
- Keep the account compliant with Instagram's terms and disclose AI-generated content where required by platform policy.

## Cost
This project uses GitHub Actions, Gemini API free tier where available, and edge-tts. It is designed to start at ₹0, but free-tier availability, usage limits, API access and hosting terms can change. The public GitHub repository is the media host; no separate paid cloud storage is required.
