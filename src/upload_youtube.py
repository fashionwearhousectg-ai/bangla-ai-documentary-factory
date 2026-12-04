#!/usr/bin/env python3
"""Upload the rendered documentary to the authenticated YouTube channel."""
import json
import os
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

VIDEO = Path(os.environ.get("YOUTUBE_VIDEO", "output/cartoon.mp4"))
THUMBNAIL = Path(os.environ.get("YOUTUBE_THUMBNAIL", "output/thumbnail.jpg"))
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main():
    raw_client = os.environ.get("YOUTUBE_CLIENT_SECRET_JSON", "").strip()
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not raw_client or not refresh_token:
        raise SystemExit("YouTube upload blocked: YOUTUBE_CLIENT_SECRET_JSON and YOUTUBE_REFRESH_TOKEN are required.")
    if not VIDEO.is_file() or VIDEO.stat().st_size < 100_000:
        raise SystemExit(f"Rendered video missing or too small: {VIDEO}")

    client_doc = json.loads(raw_client)
    client = client_doc.get("installed") or client_doc.get("web") or client_doc
    required = ("client_id", "client_secret")
    if any(not client.get(k) for k in required):
        raise SystemExit("YOUTUBE_CLIENT_SECRET_JSON must be the OAuth client JSON downloaded from Google Cloud.")
    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri=client.get("token_uri", "https://oauth2.googleapis.com/token"),
        client_id=client["client_id"],
        client_secret=client["client_secret"],
        scopes=SCOPES,
    )
    credentials.refresh(Request())

    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    plan_path = Path("output/cartoon.json")
    if not plan_path.is_file():
        raise SystemExit("Missing output/documentary.json; refusing upload without unique metadata.")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    hashtags = " ".join(plan.get("hashtags", ["#বাংলা_কার্টুন", "#বাংলা_গল্প"]))
    title = os.environ.get("YOUTUBE_TITLE", plan["title"])
    description = os.environ.get("YOUTUBE_DESCRIPTION", plan["description"] + "\n\n" + hashtags + "\n\nপ্রতিদিন নতুন বাংলা কার্টুন গল্প পেতে চ্যানেলটি সাবস্ক্রাইব করুন।")
    visibility = os.environ.get("YOUTUBE_PRIVACY_STATUS", "public").lower()
    if visibility not in {"private", "unlisted", "public"}:
        raise SystemExit("YOUTUBE_PRIVACY_STATUS must be private, unlisted, or public.")

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "categoryId": "24",
                "defaultLanguage": "bn",
                "defaultAudioLanguage": "bn",
            },
            "status": {
                "privacyStatus": visibility,
                "selfDeclaredMadeForKids": False,
            },
        },
        media_body=MediaFileUpload(str(VIDEO), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True),
    )
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"YouTube upload progress: {int(status.progress() * 100)}%", flush=True)
    video_id = response.get("id")
    if not video_id:
        raise RuntimeError(f"YouTube API did not return a video ID: {response}")
    # The video is already published at this point. Report success before the
    # optional thumbnail call so a channel thumbnail-permission error cannot
    # mark a successful video upload as a failed workflow or trigger duplicates.
    print(f"UPLOAD_SUCCESS video_id={video_id} privacy={visibility}", flush=True)
    print(f"https://www.youtube.com/watch?v={video_id}", flush=True)
    if THUMBNAIL.is_file():
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(THUMBNAIL), mimetype="image/jpeg"),
            ).execute()
            print(f"THUMBNAIL_UPLOAD_SUCCESS file={THUMBNAIL}")
        except Exception as exc:
            print(f"::warning::Video uploaded successfully, but custom thumbnail could not be set. video_id={video_id}; {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
            print("THUMBNAIL_UPLOAD_SKIPPED video upload remains successful. Enable custom thumbnails in YouTube Studio and retry thumbnail setting separately.", flush=True)
    else:
        print(f"::warning::Custom thumbnail file is missing: {THUMBNAIL}. Video upload remains successful.", file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"YouTube upload failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
