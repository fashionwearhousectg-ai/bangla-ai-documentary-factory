# Muse Browser Automation Integration (Unofficial)

This repository includes a manual smoke-test workflow that starts the third-party
muse2api browser/CDP gateway inside a temporary GitHub Actions runner. It does not
require a permanent VPS for the first test.

## Important limitations

- This is **not an official Muse API**. It drives the Muse web app through a third-party
  browser gateway. The upstream site can change and break automation.
- The gateway maintainer marks the browser driver as needing live testing against a
  real Muse account.
- The gateway runs only for the duration of a GitHub Actions job. The runner is temporary;
  no persistent browser session is kept between runs.
- Your Muse Free plan quota applies. This integration cannot bypass quotas or guarantee
  2–3 long documentaries per day.
- Muse returns short video clips (the gateway documents a short-clip video endpoint);
  a long documentary needs many clips plus narration, timeline assembly, audio mixing
  and quality control.
- Session cookies are highly sensitive. Use a separate Muse account for testing if
  possible. Never send cookies to ChatGPT, commit them, paste them into logs, or store
  them in workflow artifacts.
- Use this only if permitted by Muse's terms and your account rules.

## GitHub Actions secrets

Open Repository → Settings → Secrets and variables → Actions → New repository secret.

Add:

1. `MUSE_COOKIES_JSON`: JSON object containing your own Muse browser cookies. The
   gateway currently requires at least `hatch_sess` and
   `hatch_native_auth_device`; include the other Muse cookies exported from your own
   logged-in browser if present.
2. `MUSE2API_API_KEY`: a long random secret string used only to protect the temporary
   gateway API.

Do not use your Muse password. Do not paste cookies into a GitHub issue, commit, or
ChatGPT message. A browser session cookie can grant access to your account; rotate or
revoke the session if it is exposed.

## First test

Run **Actions → Muse browser gateway smoke test → Run workflow**. It builds the pinned
muse2api Docker image, starts Chromium in the temporary runner, imports the cookie JSON
from GitHub Secrets, generates one 10-second test clip and saves it as an artifact.

A successful job proves only that one test clip was generated and downloaded. It does
not prove that a complete long documentary, daily schedule, audio mix or YouTube upload
is ready.

## Current implementation boundary

- Added: gateway client, temporary-runner workflow and setup guide.
- Not yet implemented: daily topic scheduler, 2–3-documentary batch production, full
  Muse multi-clip rendering, narration timeline assembly, final logo/audio QC, YouTube
  OAuth upload and public scheduling.
- Public publishing stays disabled until private/unlisted upload tests and all QC checks
  succeed.
- Free-tier quotas and GitHub-hosted runner availability/limits are not guaranteed.

## Session refresh

The browser session may expire. If the workflow reports authentication failure, export
a fresh cookie set from your own Muse browser and replace the
`MUSE_COOKIES_JSON` repository secret. Never put the raw cookies into workflow logs.
