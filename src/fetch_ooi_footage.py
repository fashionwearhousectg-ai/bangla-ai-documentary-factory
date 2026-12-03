#!/usr/bin/env python3
"""Fetch attribution-cleared OOI Regional Cabled Array footage for documentary edits.

OOI RCA states its archive videos are free to use and distribute with proper attribution.
This downloader only accepts direct video files linked from OOI pages and records source credits.
"""
import json
import re
import time
from pathlib import Path
from urllib.parse import urlparse, urljoin

import requests
from bs4 import BeautifulSoup

ROOT = Path(".")
OUT = ROOT / "assets" / "footage"
MANIFEST = OUT / "manifest.json"
HEADERS = {"User-Agent": "BanglaDocumentaryFactory/1.0 (educational video editing)"}
SEARCHES = {
    "vents": ["hydrothermal vent", "black smoker", "tubeworm"],
    "biology": ["creatures of the deep", "deep sea fish", "jellyfish"],
    "rov": ["ROV dive highlights", "Jason ROV", "underwater camera"],
    "geology": ["mid ocean ridge", "underwater volcano", "seafloor geology"],
}
VIDEO_EXT = (".mp4", ".m4v", ".mov", ".webm")
MAX_CLIPS_PER_CATEGORY = 5  # keep the free cloud run bounded
MAX_BYTES = 180 * 1024 * 1024

def get(url):
    r = requests.get(url, headers=HEADERS, timeout=35)
    r.raise_for_status()
    return r

def search_posts(term):
    api = "https://interactiveoceans.washington.edu/wp-json/wp/v2/search"
    try:
        data = get(api).url
        r = requests.get(api, params={"search": term, "per_page": 15}, headers=HEADERS, timeout=35)
        r.raise_for_status()
        return [x.get("url") for x in r.json() if x.get("url")]
    except Exception as exc:
        print(f"Search skipped ({term}): {exc}")
        return []

def extract_video_urls(page_url):
    soup = BeautifulSoup(get(page_url).text, "html.parser")
    found = []
    for tag in soup.find_all(["a", "video", "source", "iframe"]):
        candidates = []
        for attr in ("href", "src", "data-src"):
            value = tag.get(attr)
            if value:
                candidates.append(urljoin(page_url, value))
        for value in candidates:
            clean = value.split("?")[0].lower()
            if clean.endswith(VIDEO_EXT) and urlparse(value).scheme in ("http", "https"):
                if value not in found:
                    found.append(value)
    # Some OOI pages expose the file URL in a plain anchor labelled download.
    for value in re.findall(r'https?://[^\\"\\s<>]+?\\.(?:mp4|m4v|mov|webm)(?:\\?[^\\"\\s<>]*)?', get(page_url).text, re.I):
        if value not in found:
            found.append(value)
    return found

def download(url, target):
    with requests.get(url, headers=HEADERS, stream=True, timeout=60) as r:
        r.raise_for_status()
        size = int(r.headers.get("content-length", "0") or 0)
        if size and size > MAX_BYTES:
            print(f"Skip oversized clip ({size} bytes): {url}")
            return False
        total = 0
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("wb") as f:
            for chunk in r.iter_content(1024 * 1024):
                if not chunk:
                    continue
                total += len(chunk)
                if total > MAX_BYTES:
                    target.unlink(missing_ok=True)
                    print(f"Skip clip over size limit: {url}")
                    return False
                f.write(chunk)
    return total > 250_000

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    seen_pages, seen_videos = set(), set()
    for category, terms in SEARCHES.items():
        count = 0
        for term in terms:
            for page in search_posts(term):
                if page in seen_pages:
                    continue
                seen_pages.add(page)
                try:
                    urls = extract_video_urls(page)
                except Exception as exc:
                    print(f"Page skipped {page}: {exc}")
                    continue
                for url in urls:
                    if url in seen_videos or count >= MAX_CLIPS_PER_CATEGORY:
                        continue
                    seen_videos.add(url)
                    ext = Path(urlparse(url).path).suffix.lower() or ".mp4"
                    target = OUT / category / f"clip-{count+1:02d}{ext}"
                    try:
                        if download(url, target):
                            manifest.append({
                                "category": category,
                                "path": target.as_posix(),
                                "source_url": url,
                                "source_page": page,
                                "credit": "Ocean Observatories Initiative (OOI) Regional Cabled Array / University of Washington; credit source page as specified."
                            })
                            count += 1
                            print(f"Downloaded {category}: {target}")
                    except Exception as exc:
                        print(f"Download failed {url}: {exc}")
                time.sleep(0.4)
            if count >= MAX_CLIPS_PER_CATEGORY:
                break
        print(f"{category}: {count} usable clips")
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    if not manifest:
        raise SystemExit("No usable OOI footage was downloaded. Refusing to render a graphics-only video.")
    print(f"FOOTAGE READY: {len(manifest)} clips; manifest: {MANIFEST}")

if __name__ == "__main__":
    main()
