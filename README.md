# Bangla AI Documentary Factory

A cloud-run workflow for producing Bangla documentary videos.

## Publishing plan
- Three separate full-length Bangla documentaries every day (target: 8–10 minutes each)
- Three distinct topics per day; a fresh script, narration and seven scene-specific Muse visuals for every slot
- Bangladesh publishing slots: 10:00, 15:00 and 20:00 (GitHub cron UTC: 04:00, 09:00 and 14:00)
- YouTube visibility: Public; each upload uses its generated title, description and hashtags
- Intended destination currently automated: YouTube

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
- A scheduled workflow now generates three separate full-length documentaries per day at 10:00, 15:00 and 20:00 Bangladesh time.
- Each run asks Gemini for a new topic, a seven-scene Bangla narration, scene-specific Muse visual prompts, and unique YouTube metadata.
- Bengali narration is normalized for stronger, clearer loudness.
- An original ambient instrumental bed is generated locally for each episode and mixed below the narration.
- Each completed video is uploaded directly to YouTube with Public visibility.
- Required repository Actions secrets: GEMINI_API_KEY, MUSE_COOKIES_JSON, MUSE2API_API_KEY, YOUTUBE_CLIENT_SECRET_JSON, YOUTUBE_REFRESH_TOKEN.
- Scheduled generation depends on third-party Gemini/Muse quotas and GitHub Actions availability; exact minute delivery is not guaranteed.
- Facebook publishing is not configured.

## Revised first-documentary render
Run the "Render scene-matched Bangla documentary" workflow manually from GitHub Actions, or use the matching render job in "Validate project setup". The result is saved as the artifact "first-documentary-scene-matched".
