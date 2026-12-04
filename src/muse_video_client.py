#!/usr/bin/env python3
"""Unofficial Muse browser-gateway client.

This talks only to a separately hosted muse2api-compatible gateway.
Never put Muse session cookies in this repository or GitHub Actions.
"""
import argparse
import os
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests


def api_url(base: str, path: str) -> str:
    return urljoin(base.rstrip("/") + "/", path.lstrip("/"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", default="output/muse-test.mp4")
    parser.add_argument("--duration", type=int, default=10)
    parser.add_argument("--size", default="16:9")
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()

    base = os.environ.get("MUSE2API_BASE_URL", "").strip()
    key = os.environ.get("MUSE2API_API_KEY", "").strip()
    if not base or not key:
        raise SystemExit(
            "Missing MUSE2API_BASE_URL or MUSE2API_API_KEY. "
            "Deploy the browser gateway first and add these GitHub Actions secrets."
        )

    if not (base.startswith("https://") or base.startswith("http://127.0.0.1:") or base.startswith("http://localhost:")):
        raise SystemExit("MUSE2API_BASE_URL must use HTTPS (HTTP is allowed only for localhost in the temporary runner).")
    if not 1 <= args.duration <= 10:
        raise SystemExit("Muse clip duration must be between 1 and 10 seconds.")

    session = requests.Session()
    session.headers.update({"Authorization": f"Bearer {key}"})
    health = session.get(api_url(base, "/healthz"), timeout=20)
    health.raise_for_status()
    ready = session.get(api_url(base, "/readyz"), timeout=20)
    ready.raise_for_status()

    deadline_seconds = args.timeout
    result = None
    task_id = None
    active_prompt = args.prompt
    safe_fallback_used = False
    # If Muse returns text instead of video, do not resubmit the rejected
    # prompt. Switch once to a neutral archival-documentary treatment.
    for generation_attempt in range(1, 4):
        response = session.post(
            api_url(base, "/v1/videos"),
            json={"prompt": active_prompt, "duration": args.duration, "size": args.size},
            timeout=60,
        )
        response.raise_for_status()
        try:
            task = response.json()
        except ValueError as exc:
            excerpt = response.text[:500]
            if generation_attempt < 3:
                delay = 20 * generation_attempt
                print(f"MUSE_SUBMIT_RETRY: non-JSON upstream response; waiting {delay}s (attempt {generation_attempt}/3): {excerpt}", flush=True)
                time.sleep(delay)
                continue
            raise RuntimeError(f"Muse gateway returned non-JSON response after 3 attempts: {excerpt}") from exc
        task_id = task.get("id")
        if not task_id:
            raise RuntimeError(f"Gateway did not return a task id: {task}")

        deadline = time.monotonic() + deadline_seconds
        result = None
        retry_generation = False
        while time.monotonic() < deadline:
            poll = session.get(api_url(base, f"/v1/videos/{task_id}"), timeout=30)
            poll.raise_for_status()
            try:
                result = poll.json()
            except ValueError as exc:
                raise RuntimeError(f"Muse task status endpoint returned non-JSON content: {poll.text[:500]}") from exc
            status = str(result.get("status", "")).lower()
            print(f"Muse task {task_id}: {status}", flush=True)
            if status in {"completed", "succeeded", "success", "done"}:
                break
            if status in {"failed", "error", "cancelled", "interrupted"}:
                error_text = str(result.get("error", "")).lower()
                if "upstream replied with text only" in error_text:
                    quota_markers = (
                        "24-hour video limit",
                        "video limit for the last 24 hours",
                        "reached your video limit",
                        "video generation limit",
                    )
                    if any(marker in error_text for marker in quota_markers):
                        raise RuntimeError(
                            "Muse account video-generation limit has been reached "
                            "for the current 24-hour window. This is an account/provider "
                            "quota response, not a prompt or GitHub secret problem. "
                            "No fallback prompt will be submitted. Wait for the limit "
                            "to reset or use an account/plan with available video quota. "
                            f"Task details: {result}"
                        )
                    if not safe_fallback_used:
                        safe_fallback_used = True
                        active_prompt = (
                            "Create a respectful, non-graphic historical documentary "
                            "visual. Use only era-appropriate archival photographs, "
                            "newspaper pages, handwritten documents, historical maps, "
                            "wide landscape shots, buildings, cultural landmarks, "
                            "memorial exteriors, and ordinary civilian street or home "
                            "life. Use a calm observational camera, natural lighting, "
                            "photorealistic documentary style, 16:9 composition. "
                            "Do not depict conflict, physical harm, weapons, injuries, "
                            "blood, death, or threatening action. Do not show readable "
                            "generated text, captions, logos, or watermarks."
                        )
                        print(
                            "MUSE_SAFE_PROMPT_FALLBACK: original prompt returned "
                            "text only; submitting one neutral archival visual prompt.",
                            flush=True,
                        )
                        retry_generation = True
                        break
                    raise RuntimeError(
                        "Muse also returned text instead of video for the neutral "
                        "archival fallback prompt. This is no longer being treated "
                        "as a prompt-wording retry. "
                        f"Task details: {result}"
                    )
                raise RuntimeError(f"Muse generation failed: {result}")
            time.sleep(10)
        else:
            if generation_attempt < 3:
                delay = 30 * generation_attempt
                print(f"MUSE_GENERATION_TIMEOUT_RETRY: waiting {delay}s before a fresh request (attempt {generation_attempt}/3)", flush=True)
                time.sleep(delay)
                continue
            raise TimeoutError(f"Muse task {task_id} did not finish within {deadline_seconds}s")

        if retry_generation:
            continue
        if str((result or {}).get("status", "")).lower() in {"completed", "succeeded", "success", "done"}:
            break
    else:
        raise RuntimeError("Muse generation failed after 3 fresh attempts.")

    # muse2api returns the media link inside result.url (not at the task top level).
    media_url = result.get("url") or result.get("video_url")
    for container_key in ("result", "data"):
        container = result.get(container_key)
        if not media_url and isinstance(container, dict):
            media_url = container.get("url") or container.get("video_url")
    if not media_url:
        raise RuntimeError(f"Completed task has no media URL in known response fields: {result}")

    # Preserve absolute gateway URLs (including the temporary localhost URL).
    download_url = urljoin(base.rstrip("/") + "/", media_url)
    video = session.get(download_url, timeout=180, stream=True)
    video.raise_for_status()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as handle:
        for chunk in video.iter_content(chunk_size=1024 * 1024):
            if chunk:
                handle.write(chunk)
    if not output.exists() or output.stat().st_size < 10_000:
        raise RuntimeError("Downloaded video is empty or unexpectedly small.")
    print(f"Saved Muse clip: {output} ({output.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except requests.RequestException as exc:
        print(f"Gateway request failed: {exc}", file=sys.stderr)
        raise SystemExit(2)
