# Muse Browser Automation Integration (Unofficial)

This repository now has a small client and a manual GitHub Actions smoke test for a
muse2api-compatible browser/CDP gateway.

## Important limitations

- This is **not an official Muse API**. It drives the Muse web app through a third-party
  browser gateway. The upstream site can change and break automation.
- The gateway's browser driver is marked as needing live testing by its maintainers.
- A persistent, always-on host is required for the gateway and its Chromium browser.
  GitHub-hosted runners are temporary and must not be used as the permanent gateway.
- The user's Muse Free plan quota applies. This integration cannot bypass quotas or
  guarantee 2–3 long documentaries per day.
- Muse video output is short clips (the current gateway docs describe up to ~10 seconds);
  full documentaries require many clips plus local/cloud assembly.
- Use a separate Muse account if you choose to test unofficial automation, and first
  confirm it complies with Muse's terms and your account's rules.

## Architecture

1. An always-on host runs the third-party `muse2api` gateway with its browser/CDP driver.
2. The user manually imports their own Muse browser session into that gateway's local
   admin dashboard/API. **Never send session cookies to ChatGPT or commit them to GitHub.**
3. The gateway is protected with HTTPS and a long random API key.
4. GitHub Actions calls the gateway through `src/muse_video_client.py`.
5. The generated clips are downloaded as workflow artifacts for review.
6. Only after the clip workflow is proven stable should the full daily production and
   YouTube publishing workflows be enabled.

## Required GitHub Actions secrets

Add these under Repository → Settings → Secrets and variables → Actions:

- `MUSE2API_BASE_URL`: HTTPS base URL of your own gateway, e.g. `https://muse-gateway.example.com`
- `MUSE2API_API_KEY`: gateway API key (not your Muse password or cookie)

Do not add Muse cookies, browser profile folders, or passwords to GitHub Secrets.

## First test

Run **Muse browser gateway smoke test** from Actions. It generates one 10-second 16:9
test clip and saves it as an artifact. A successful GitHub job only proves the gateway
connection and one clip download; it does not prove long-form editing or YouTube upload.

## Still required before daily publishing

- Deploy and secure the always-on gateway host.
- Manually import a Muse session on that host.
- Complete a successful test clip.
- Build and validate the multi-clip timeline, narration timing, logo-free output and
  audio overlap checks.
- Configure YouTube OAuth credentials and test an unlisted upload before public
  scheduling.

Public auto-publishing stays disabled until those checks are complete.
