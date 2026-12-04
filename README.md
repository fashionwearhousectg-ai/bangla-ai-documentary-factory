# Bangla AI Cartoon Factory

A cloud-scheduled pipeline for creating and publishing original Bangla 2D cartoon story episodes.

## Daily publishing schedule
- 3 separate episodes every day
- Bangladesh time: 10:00 AM, 3:00 PM, 8:00 PM
- GitHub Actions UTC cron: 04:00, 09:00, 14:00
- Target episode duration: 7–8 minutes (workflow accepts 7–9 minutes)
- Each episode gets a newly generated story, Bengali narration, cartoon scenes, background music, thumbnail, title and detailed description.
- YouTube privacy is explicitly set to Public.

## Free-first toolchain
- Gemini API free quota (quota and model availability are controlled by Google; not guaranteed).
- Microsoft Edge TTS Bengali voice (no ElevenLabs API needed in the free-first workflow).
- Python + Pillow + FFmpeg for original 2D cartoon scenes and editing.
- Original instrumental background generated locally.
- GitHub Actions scheduled runner.
- YouTube Data API for video upload and custom thumbnail upload.

## Required GitHub Actions secrets
- GEMINI_API_KEY
- YOUTUBE_CLIENT_SECRET_JSON
- YOUTUBE_REFRESH_TOKEN

Never commit API keys, OAuth client secrets, or refresh tokens to the repository.

## How it works
1. Generate a new seven-scene Bangla story with a recurring cast (Rafi, Mira and Dadu).
2. Generate Bengali narration using Edge TTS.
3. Create original background music.
4. Render animated 2D scenes and combine narration/music with FFmpeg.
5. Generate a 1280x720 thumbnail.
6. Validate that the video is 7–9 minutes.
7. Upload as Public and set the custom thumbnail through the YouTube API.

## Important limitations
- This is a lightweight, original 2D cartoon renderer made from vector-style drawings and scene props. It is not a paid generative-video model and does not create photorealistic character animation.
- Gemini free quota may be insufficient for three long scripts every day, and GitHub Actions runner availability/time limits are not guaranteed. Three daily uploads are the target schedule, not a guarantee until several full runs succeed.
- Edge TTS is a free-first voice option; availability, voice quality and service terms may change. ElevenLabs is not used in this no-cost workflow.
- YouTube custom thumbnail API eligibility depends on the channel's verification/features and API access. If YouTube rejects the thumbnail request, the video may already have uploaded Public; inspect the run log before retrying to avoid duplicate uploads.
- The first run must be checked for successful video rendering, duration, Public upload and thumbnail upload. A scheduled workflow does not prove that a video was published.
- Topic generation is AI-assisted; factual claims in current-event stories should be checked. Avoid presenting unverified claims as confirmed facts.

## Manual test
Open GitHub → Actions → Daily Three Bangla Cartoon Stories → Run workflow. Select one slot (10, 15, or 20). Confirm the run log contains:
- CARTOON_STORY_READY
- CARTOON_RENDER_SUCCESS
- THUMBNAIL_READY
- THUMBNAIL_UPLOAD_SUCCESS
- UPLOAD_SUCCESS video_id=... privacy=public

Do not assume a public upload succeeded unless the final upload success line and video URL appear in the logs.
