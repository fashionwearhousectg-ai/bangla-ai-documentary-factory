# Professional 2D Animation Rebuild

## Goal
Replace the current repetitive Pillow cartoon renderer with a scene-driven 2D documentary engine. This branch is isolated from `main`; it must not change the active publishing schedule or upload videos.

## Non-negotiable output rules
- 1920x1080, 30 fps, 16:9.
- No visible text, subtitles, captions, labels, logos, or watermarks inside the picture.
- A story-specific storyboard; no fixed seven-scene assumption.
- Distinct compositions and backgrounds per scene; avoid cycling a small set of layouts.
- Reusable character rigs with stable proportions, clothes, colors and facial features.
- Character actions, facial expressions, environmental motion, camera pan/zoom/parallax and purposeful transitions.
- Bengali narration and sound design are separate tracks, mixed only after scene timing is validated.
- Failed quality checks must block publishing.

## Current repository findings
- `src/render_cartoon.py` draws a small cast with Pillow and cycles seven layouts/actions. It is not a full character-rig animation system.
- `src/render_documentary_2d.py` is a hand-authored underwater explainer with fixed scene-specific artwork; it is not a reusable story-driven renderer.
- `src/render_2d_preview.py` is a short fixed preview, not a general production engine.
- The production workflow in `.github/workflows/daily-three-documentaries.yml` still publishes automatically. Do not run or enable it as part of this rebuild.
- The earlier ambient-music pipeline had an exact-seven-track assumption. All audio/render stages must derive their inputs from the storyboard manifest.

## Free-first architecture
1. Gemini free tier (optional, quota-limited) or a manually supplied JSON storyboard for development.
2. JSON storyboard schema: project metadata, stable character definitions, scene list, scene duration, background, camera, character actions, props, narration text and sound cues.
3. SVG/React scene components for layered vector art and character rigs.
4. Remotion for deterministic 1080p/30fps composition and transitions.
5. FFmpeg for audio mixing, loudness normalization, encoding and media validation.
6. Edge TTS for Bengali narration during the prototype; provider availability is not guaranteed.
7. GitHub Actions manual preview workflow only; store rendered preview as a short-lived artifact. No YouTube upload.

## Quality gates
- Schema validation and non-empty narration for every scene.
- Character IDs resolve to defined character rigs.
- Scene count and audio count match dynamically.
- No blank frames, broken assets, or unexpected freeze frames.
- Video is exactly 1920x1080 at 30fps.
- Audio stream exists, is audible, and is not clipped.
- Sample frames are reviewed before any publishing workflow is considered.

## Phases
- Phase A: isolated Remotion prototype with one animated documentary scene.
- Phase B: reusable character rig, multiple distinct scene layouts and camera moves.
- Phase C: storyboard-driven multi-scene rendering and Bengali audio.
- Phase D: visual/audio quality checks and review artifact.
- Phase E: only after explicit approval, integrate with the existing topic and YouTube pipeline.

## Cost and capability limits
Open-source renderers do not require paid video-generation credits, but they create authored 2D animation rather than unlimited generative-video footage. GitHub-hosted runners are not free unlimited GPU machines. Gemini free quota and Edge TTS availability are limited/subject to provider terms. This branch must not add paid API dependencies or silently use paid providers.
