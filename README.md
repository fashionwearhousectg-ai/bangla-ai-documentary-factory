# Bangla AI Documentary Factory

A cloud-run workflow for producing Bangla documentary videos.

## Publishing plan
- 1 long documentary per day (target: 6–10 minutes)
- 1 short video per day (target: 45–60 seconds)
- Intended destinations: YouTube and a Facebook Page

## Content categories
1. রহস্যময় পৃথিবী
2. প্রযুক্তি ও আবিষ্কার
3. ইতিহাস ও সভ্যতা
4. বিজ্ঞান ও মহাবিশ্ব
5. পৃথিবীর বিস্ময়
6. অজানা তথ্য ও রহস্য

## Safety and publishing
- Keep API keys and access tokens in GitHub Actions Secrets. Never commit secrets.
- Verify facts and keep source notes for every script.
- Use only assets whose licences permit the intended use; retain attribution records.
- Begin with local/manual test renders. Keep public publishing disabled until private test uploads and platform permissions are verified.
- Free-tier quotas and scheduled runner availability are not guaranteed.

## Current status
- First documentary renderer now uses seven narration-aligned scene segments.
- Bengali motion typography is timed to each paragraph.
- Visual sources for the first documentary are curated from Ifremer and Wikimedia Commons; NOAA footage is excluded.
- The renderer creates original sonar graphics and an original low-level ambient bed.
- Daily topic/script/voice/video generation and public auto-upload are not yet fully configured.
- YouTube and Facebook publishing require the user's platform OAuth credentials and page permissions; keep publishing disabled until those are securely configured and private test uploads succeed.

## Revised first-documentary render
Run the "Render scene-matched Bangla documentary" workflow manually from GitHub Actions, or use the matching render job in "Validate project setup". The result is saved as the artifact "first-documentary-scene-matched".
