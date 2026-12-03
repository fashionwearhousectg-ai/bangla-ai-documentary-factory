#!/usr/bin/env python3
"""Create one unique, researched-style Bangla documentary plan for a scheduled slot."""
import argparse, json, os, re, time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests

CATEGORIES = [
    "রহস্যময় পৃথিবী", "প্রযুক্তি ও আবিষ্কার", "ইতিহাস ও সভ্যতা",
    "বিজ্ঞান ও মহাবিশ্ব", "পৃথিবীর বিস্ময়", "অজানা তথ্য ও রহস্য",
]
SLOT_HOURS = {"10": 10, "15": 15, "20": 20}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--slot", choices=["10", "15", "20"], default="auto")
    p.add_argument("--date", default="")
    args = p.parse_args()
    now = datetime.now(ZoneInfo("Asia/Dhaka"))
    slot = str(now.hour) if args.slot == "auto" else args.slot
    if slot not in SLOT_HOURS:
        slot = min(SLOT_HOURS, key=lambda x: abs(SLOT_HOURS[x] - now.hour))
    day = args.date or now.strftime("%Y-%m-%d")
    slot_hour = SLOT_HOURS[slot]
    category = CATEGORIES[(now.timetuple().tm_yday + slot_hour // 5) % len(CATEGORIES)]
    seed = f"__DAY__-slot-__SLOT__"
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing GEMINI_API_KEY repository secret. Add a Gemini API key in GitHub Actions Secrets.")
    prompt = """
তুমি একজন অভিজ্ঞ বাংলা ডকুমেন্টারি গবেষক, চিত্রনাট্যকার ও ভিডিও পরিচালক।
তারিখ: __DAY__; প্রকাশের স্লট: বাংলাদেশ সময় __SLOT__:00; বিষয়শ্রেণি: __CATEGORY__; unique seed: __SEED__।
এই দিনের এই স্লটের জন্য সম্পূর্ণ নতুন, তথ্যসমৃদ্ধ, দর্শক ধরে রাখে এমন একটি ৮-১০ মিনিটের বাংলা ডকুমেন্টারি তৈরি করো।
একই দিনের অন্য স্লটের সঙ্গে বিষয় যেন একেবারেই আলাদা হয়। নির্দিষ্ট, সংকীর্ণ ও কৌতূহলোদ্দীপক একটি বিষয় বেছে নাও।
অতিরঞ্জিত/ভুয়া তথ্য নয়; অনিশ্চিত তথ্যকে নিশ্চিতভাবে বলবে না। বাংলা হবে স্বাভাবিক, প্রাঞ্জল, প্রফেশনাল ভয়েসওভারের উপযোগী।
মোট ৭টি দৃশ্য। প্রতিটি দৃশ্যের narration ১৭০-১৯০ বাংলা শব্দের হবে। ৭টি দৃশ্যে মোট ১২০০-১৩৩০ শব্দের পূর্ণাঙ্গ স্ক্রিপ্ট লিখবে। কোনো দৃশ্য সংক্ষিপ্ত করবে না; প্রতিটি দৃশ্যে প্রেক্ষাপট, ব্যাখ্যা, নির্দিষ্ট তথ্য, উদাহরণ ও পরবর্তী দৃশ্যে যাওয়ার সংযোগ থাকবে।
প্রতিটি দৃশ্যের জন্য একটি ইংরেজি photorealistic cinematic video prompt দাও; prompt-এ camera movement, subject, lighting, documentary realism উল্লেখ করবে; কোনো text/logo/subtitle নয়।
JSON ছাড়া কিছু দেবে না। schema:
{
"title":"বাংলা শিরোনাম (৯০ অক্ষরের মধ্যে)",
"description":"বাংলায় ২-৩ অনুচ্ছেদের ইউটিউব বর্ণনা",
"hashtags":["#বাংলা_তথ্যচিত্র","#বিজ্ঞান"],
"category":"__CATEGORY__",
"topic":"নির্দিষ্ট বিষয়",
"scenes":[
 {"title":"ছোট বাংলা দৃশ্য শিরোনাম","subtitle":"সংক্ষিপ্ত উপশিরোনাম","fact":"সংক্ষিপ্ত তথ্য","narration":"১৪০-১৮০ শব্দের বাংলা ভয়েসওভার","visual_prompt":"ইংরেজি ভিডিও জেনারেশন prompt"}
]
}
প্রতিটি scene narration সম্পূর্ণ মৌলিক হবে, ৭টি দৃশ্যের মধ্যে যৌক্তিক ধারাবাহিকতা থাকবে। প্রথম দৃশ্যে শক্তিশালী hook, শেষ দৃশ্যে meaningful conclusion ও দর্শককে subscribe করার স্বাভাবিক আহ্বান থাকবে।
"""
    prompt = prompt.replace("__DAY__", day).replace("__SLOT__", str(slot_hour)).replace("__CATEGORY__", category).replace("__SEED__", seed)
    # Discover models available to this exact API key instead of assuming a
    # fixed model alias. Only select models that advertise generateContent.
    models_url = "https://generativelanguage.googleapis.com/v1beta/models"
    models_response = requests.get(models_url, params={"key": api_key}, timeout=60)
    models_response.raise_for_status()
    available = models_response.json().get("models", [])
    supported = [
        m for m in available
        if "generateContent" in m.get("supportedGenerationMethods", [])
        and m.get("name", "").startswith("models/")
    ]
    # Audio/TTS, image, live and embedding models may advertise
    # generateContent but cannot produce the JSON text script required here.
    non_text_markers = ("-tts", "audio", "-live", "embedding", "-image")
    supported = [
        m for m in supported
        if not any(marker in m.get("name", "").lower() for marker in non_text_markers)
    ]
    preference = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.6-flash",
        "gemini-3.5-flash",
        "gemini-3.1-flash-lite",
        "gemini-3-flash-preview",
        "gemini-2.5-flash-lite",
        "gemini-2.5-flash",
    ]
    def model_rank(model):
        name = model["name"].removeprefix("models/")
        for rank, preferred in enumerate(preference):
            if name == preferred or name.startswith(preferred + "-"):
                return rank
        return len(preference) + 1
    supported.sort(key=model_rank)
    if not supported:
        names = [m.get("name", "unknown") for m in available]
        raise SystemExit(
            "No TEXT-generation model is available to this Gemini API key. "
            "Audio/TTS models are intentionally excluded because this step must create JSON script text. "
            f"Models returned by GET /v1beta/models: {names}"
        )
    transient_statuses = {429, 500, 502, 503, 504}
    response = None
    selected = None
    failures = []
    # Retry temporary Google capacity/rate-limit errors, then move to the
    # next available text model. This prevents a brief 503 from killing a run.
    for candidate in supported:
        candidate_name = candidate["name"]
        retry_url = f"https://generativelanguage.googleapis.com/v1beta/{candidate_name}:generateContent"
        for attempt in range(1, 5):
            try:
                attempt_response = requests.post(retry_url, params={"key": api_key}, json={
                    "contents":[{"parts":[{"text":prompt}]}],
                    "generationConfig":{"responseMimeType":"application/json","temperature":0.85,"maxOutputTokens":8192}
                }, timeout=180)
            except requests.RequestException as exc:
                failures.append(f"{candidate_name}: network error on attempt {attempt}: {exc}")
                if attempt < 4:
                    delay = min(15 * (2 ** (attempt - 1)), 90)
                    print(f"GEMINI_RETRY: {candidate_name} network error; waiting {delay}s (attempt {attempt}/4)")
                    time.sleep(delay)
                    continue
                break

            if attempt_response.ok:
                response = attempt_response
                selected = candidate_name
                if attempt == 1:
                    print(f"GEMINI_MODEL_SELECTED: {selected}")
                else:
                    print(f"GEMINI_MODEL_RECOVERED_AFTER_RETRY: {selected} (attempt {attempt}/4)")
                break

            status = attempt_response.status_code
            try:
                detail = attempt_response.json().get("error", {}).get("message", attempt_response.text[:1000])
            except Exception:
                detail = attempt_response.text[:1000]
            failures.append(f"{candidate_name}: HTTP {status}: {detail}")
            if status in transient_statuses and attempt < 4:
                retry_after = attempt_response.headers.get("Retry-After", "")
                try:
                    delay = min(max(int(retry_after), 1), 120) if retry_after else min(15 * (2 ** (attempt - 1)), 90)
                except ValueError:
                    delay = min(15 * (2 ** (attempt - 1)), 90)
                print(f"GEMINI_RETRY: {candidate_name} returned HTTP {status}; waiting {delay}s (attempt {attempt}/4)")
                time.sleep(delay)
                continue

            # A non-transient error (or the final retry) moves to another
            # compatible text model, if one is available.
            print(f"GEMINI_MODEL_FALLBACK: {candidate_name} returned HTTP {status}; trying next text model")
            break

        if response is not None:
            break

    if response is None:
        tail = "; ".join(failures[-12:])
        raise SystemExit(
            "Gemini text generation failed on all compatible models after retries. "
            "Temporary 429/500/502/503/504 errors were retried with exponential backoff. "
            + tail
        )
    payload=response.json()
    try:
        raw=payload["candidates"][0]["content"]["parts"][0]["text"]
        doc=json.loads(raw)
    except Exception as exc:
        raise RuntimeError(f"Gemini returned an invalid documentary JSON response: {payload}") from exc
    scenes=doc.get("scenes", [])
    if len(scenes)!=7:
        raise SystemExit(f"Expected exactly 7 scenes, got {len(scenes)}")
    for i, scene in enumerate(scenes,1):
        for key in ("title","subtitle","fact","narration","visual_prompt"):
            if not isinstance(scene.get(key),str) or len(scene[key].strip())<10:
                raise SystemExit(f"Scene {i} missing valid {key}")
    word_count=sum(len(re.findall(r"\\S+", s["narration"])) for s in scenes)
    # Expand undersized scripts before rejecting the run. Preserve topic and
    # scene structure; ask Gemini to enrich narration, not add filler.
    for expansion_attempt in range(1, 4):
        if word_count >= 1100:
            break
        print(f"SCRIPT_EXPANSION_REQUIRED: {word_count} words; requesting fuller narration (attempt {expansion_attempt}/3)")
        repair_prompt = """
তুমি আগের ডকুমেন্টারির স্ক্রিপ্টের সম্পাদক। একই বিষয়, শিরোনাম, ৭টি দৃশ্য এবং তথ্যগত অবস্থান বজায় রেখে স্ক্রিপ্টটি সম্প্রসারণ করো।
শুধু প্রতিটি দৃশ্যের narration দীর্ঘ ও সমৃদ্ধ করবে। প্রতিটি narration ১৭০-১৯০ বাংলা শব্দের হবে; মোট narration ১২০০-১৩৩০ শব্দের মধ্যে হবে।
পুনরাবৃত্তি, filler বা অপ্রাসঙ্গিক কথা নয়। ব্যাখ্যা, প্রেক্ষাপট, উদাহরণ, কারণ-ফলাফল ও দৃশ্যান্তরের সংযোগ যোগ করো। যাচাইহীন নতুন তথ্য যোগ করবে না।
title, description, hashtags, category, topic এবং প্রতিটি scene-এর title, subtitle, fact ও visual_prompt অপরিবর্তিত রাখবে।
JSON ছাড়া কিছু দেবে না; schema অপরিবর্তিত রাখবে।
বর্তমান স্ক্রিপ্ট:
""" + json.dumps(doc, ensure_ascii=False)
        repair_url = f"https://generativelanguage.googleapis.com/v1beta/{selected}:generateContent"
        repaired = None
        for repair_try in range(1, 4):
            try:
                rr = requests.post(repair_url, params={"key": api_key}, json={
                    "contents":[{"parts":[{"text":repair_prompt}]}],
                    "generationConfig":{"responseMimeType":"application/json","temperature":0.45,"maxOutputTokens":8192}
                }, timeout=180)
                if rr.ok:
                    repaired = rr.json()
                    break
                if rr.status_code not in transient_statuses or repair_try == 3:
                    print(f"SCRIPT_EXPANSION_API_ERROR: HTTP {rr.status_code}: {rr.text[:800]}")
                    break
                delay = min(15 * (2 ** (repair_try - 1)), 60)
                print(f"SCRIPT_EXPANSION_RETRY: HTTP {rr.status_code}; waiting {delay}s")
                time.sleep(delay)
            except requests.RequestException as exc:
                print(f"SCRIPT_EXPANSION_NETWORK_ERROR: {exc}")
                if repair_try < 3:
                    time.sleep(15 * repair_try)
        if not repaired:
            break
        try:
            repaired_text = repaired["candidates"][0]["content"]["parts"][0]["text"]
            repaired_doc = json.loads(repaired_text)
            repaired_scenes = repaired_doc.get("scenes", [])
            if len(repaired_scenes) != 7 or any(not isinstance(x.get("narration"), str) for x in repaired_scenes):
                print("SCRIPT_EXPANSION_INVALID: response did not contain seven valid scenes")
                break
            doc = repaired_doc
            scenes = doc["scenes"]
            word_count = sum(len(re.findall(r"\\S+", s["narration"])) for s in scenes)
            print(f"SCRIPT_EXPANSION_RESULT: {word_count} words")
        except Exception as exc:
            print(f"SCRIPT_EXPANSION_PARSE_ERROR: {exc}")
            break
    if word_count < 1000:
        raise SystemExit(f"Script too short after 3 expansion attempts ({word_count} words); refusing short documentary.")
    doc["date"]=day
    doc["slot"]=slot_hour
    doc["word_count"]=word_count
    Path("output").mkdir(exist_ok=True)
    Path("output/documentary.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf-8")
    Path("output/voiceover.txt").write_text("\n\n".join(s["narration"] for s in scenes),encoding="utf-8")
    print(f"TOPIC_READY: {doc.get('topic')} | {word_count} words | {len(scenes)} scenes | slot __SLOT__:00 BD")
    print(f"TITLE: {doc.get('title')}")
if __name__=="__main__":
    main()
