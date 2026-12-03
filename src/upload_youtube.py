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

VIDEO = Path(os.environ.get("YOUTUBE_VIDEO", "output/first-documentary.mp4"))
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main():
    raw_client = os.environ.get("YOUTUBE_CLIENT_SECRET_JSON", "").strip()
    refresh_token = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not raw_client or not refresh_token:
        print("YouTube upload skipped: add YOUTUBE_CLIENT_SECRET_JSON and YOUTUBE_REFRESH_TOKEN in GitHub Actions Secrets.")
        return 0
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
    title = os.environ.get("YOUTUBE_TITLE", "সমুদ্রের তলদেশের এক অজানা বিশ্ব | বাংলা তথ্যচিত্র")
    description = os.environ.get(
        "YOUTUBE_DESCRIPTION",
        "পৃথিবীর গভীর সমুদ্র, মারিয়ানা খাদ, হাইড্রোথার্মাল ভেন্ট এবং সমুদ্রতল অনুসন্ধানের অজানা জগৎ নিয়ে একটি বাংলা তথ্যচিত্র।\n\n#বাংলা_তথ্যচিত্র #বিজ্ঞান #সমুদ্র",
    )
    visibility = os.environ.get("YOUTUBE_PRIVACY_STATUS", "unlisted").lower()
    if visibility not in {"private", "unlisted", "public"}:
        raise SystemExit("YOUTUBE_PRIVACY_STATUS must be private, unlisted, or public.")

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "categoryId": "27",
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
    print(f"UPLOAD_SUCCESS video_id={video_id} privacy={visibility}")
    print(f"https://www.youtube.com/watch?v={video_id}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"YouTube upload failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
