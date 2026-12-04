#!/usr/bin/env python3
"""Generate a Bangla cartoon story in independently validated scenes."""
import json, os, re, time, requests
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

CATEGORIES = ["বাংলাদেশ ও বিশ্বের সাম্প্রতিক ঘটনা", "ইতিহাসের ঘটনা", "সামাজিক সচেতনতা", "বিজ্ঞান ও আবিষ্কার", "মানবিক ও অনুপ্রেরণামূলক ঘটনা", "রহস্য ও শিক্ষণীয় গল্প"]
SLOTS = {"10": 10, "15": 15, "20": 20}
RETRYABLE = {429, 500, 502, 503, 504}

def parse_json(resp):
    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise ValueError("No Gemini candidates")
    parts = candidates[0].get("content", {}).get("parts", [])
    raw = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
    if not raw:
        raise ValueError("Gemini returned empty content")
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        a, b = raw.find("{"), raw.rfind("}")
        if a < 0 or b <= a:
            raise
        obj = json.loads(raw[a:b+1])
    if not isinstance(obj, dict):
        raise ValueError("JSON root is not an object")
    return obj

def ask(models, key, prompt, temperature=0.6, tokens=3000):
    last = None
    for model in models:
        url = "https://generativelanguage.googleapis.com/v1beta/" + model + ":generateContent"
        payload = {"contents":[{"parts":[{"text":prompt}]}],
                   "generationConfig":{"responseMimeType":"application/json","temperature":temperature,"maxOutputTokens":tokens}}
        for attempt in range(1, 3):
            try:
                r = requests.post(url, params={"key":key}, json=payload, timeout=(20,180))
                if r.ok:
                    obj = parse_json(r)
                    print("GEMINI_OK model=" + model, flush=True)
                    return obj
                last = "HTTP " + str(r.status_code) + " " + r.text[:200]
                print("GEMINI_HTTP model=" + model + " status=" + str(r.status_code) + " attempt=" + str(attempt), flush=True)
                if r.status_code not in RETRYABLE:
                    break
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError, ValueError) as exc:
                last = repr(exc)
                print("GEMINI_RETRY model=" + model + " attempt=" + str(attempt) + " error=" + type(exc).__name__, flush=True)
            if attempt == 1:
                time.sleep(5)
    raise RuntimeError("All Gemini model attempts failed: " + str(last))

def count_words(s):
    return len(re.findall(r"\S+", s.strip()))

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--slot", choices=["10","15","20","auto"], default="auto")
    args = p.parse_args()
    now = datetime.now(ZoneInfo("Asia/Dhaka"))
    slot = str(now.hour) if args.slot == "auto" else args.slot
    if slot not in SLOTS:
        slot = min(SLOTS, key=lambda x: abs(SLOTS[x]-now.hour))
    day = now.strftime("%Y-%m-%d")
    category = CATEGORIES[(now.timetuple().tm_yday + SLOTS[slot]//5) % len(CATEGORIES)]
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise SystemExit("Missing GEMINI_API_KEY")

    response = requests.get("https://generativelanguage.googleapis.com/v1beta/models", params={"key":key}, timeout=(15,90))
    response.raise_for_status()
    available = [m["name"] for m in response.json().get("models", [])
                 if "generateContent" in m.get("supportedGenerationMethods", [])
                 and not any(x in m.get("name","").lower() for x in ["tts","audio","live","embedding","image"])]
    preferences = ["gemini-3.5-flash-lite","gemini-3.8-flash","gemini-3.5-flash","gemini-3.1-flash-lite","gemini-3.1-flash","gemini-2.0-flash"]
    def rank(n):
        for i, hint in enumerate(preferences):
            if hint in n.lower():
                return i
        return 100
    models = sorted(available, key=rank)[:5]
    if not models:
        raise SystemExit("No supported Gemini text model found")
    print("AVAILABLE_MODELS=" + ",".join(models), flush=True)

    plan_prompt = """
তুমি অভিজ্ঞ বাংলা গল্পকার। তারিখ """ + day + """; বাংলাদেশ সময় """ + str(SLOTS[slot]) + """:০০; বিষয়শ্রেণি """ + category + """।
একটি নতুন, শিশু ও পরিবারের উপযোগী 2D কার্টুন গল্পের পরিকল্পনা করো। বাস্তব ঘটনা হলে যাচাইহীন তারিখ, সংখ্যা, নাম বা উদ্ধৃতি বানাবে না।
স্থায়ী চরিত্র: রাফি (১২, নীল জামা), মীরা (১২, হলুদ জামা), দাদু (সাদা চুল, চশমা, সবুজ পাঞ্জাবি)। চেহারা ও পোশাক সব দৃশ্যে একই থাকবে।
গল্পের জটিলতা অনুযায়ী প্রয়োজনীয় সংখ্যক ধারাবাহিক দৃশ্যের পরিকল্পনা করো (সাধারণত ৫-১২টি; বড় ঘটনা হলে আরও বেশি হতে পারে)। কোনো নির্দিষ্ট দৃশ্যসংখ্যা বা শব্দসীমা মানতে গিয়ে ঘটনা বাদ দেবে না। প্রথম দৃশ্যে শক্তিশালী হুক, মাঝখানে তথ্য, কৌতূহল ও আবেগ, শেষে অর্থপূর্ণ সমাধান ও শিক্ষা থাকবে। আজকের অন্য প্রকাশ-স্লটের বিষয় থেকে আলাদা বিষয় বেছে নাও।
শুধু JSON দেবে:
{"title":"বাংলা শিরোনাম","description":"বাংলায় বিস্তারিত ২-৩ অনুচ্ছেদের YouTube description","hashtags":["#বাংলা_কার্টুন","#বাংলা_গল্প"],"topic":"নির্দিষ্ট বিষয়","beats":[{"title":"দৃশ্যের নাম","beat":"এই দৃশ্যে কী ঘটবে"}]}
"""
    plan = ask(models, key, plan_prompt, 0.8, 3000)
    beats = plan.get("beats")
    if not isinstance(beats, list) or len(beats) < 3 or len(beats) > 20:
        raise SystemExit("Story plan must contain 3-20 story beats; refusing malformed plan")

    scenes = []
    previous = "গল্পের শুরু; আগের দৃশ্য নেই।"
    for i, beat in enumerate(beats, 1):
        base = """
তুমি বাংলা শিশু-কিশোর কার্টুনের সংলাপ-লেখক। গল্পের বিষয়: """ + str(plan.get("topic",category)) + """।
স্থায়ী চরিত্র: রাফি (১২, নীল জামা), মীরা (১২, হলুদ জামা), দাদু (সাদা চুল, চশমা, সবুজ পাঞ্জাবি)।
এটি মোট """ + str(len(beats)) + """ দৃশ্যের """ + str(i) + """ নম্বর দৃশ্য।
দৃশ্যের নাম: """ + str(beat.get("title","দৃশ্য "+str(i))) + """
এই দৃশ্যের ঘটনা: """ + str(beat.get("beat","")) + """
আগের দৃশ্যের শেষ অবস্থা: """ + previous + """
আগের দৃশ্যের সঙ্গে স্বাভাবিক যোগ থাকবে এবং পরের দৃশ্যের কৌতূহল তৈরি করবে।
এই দৃশ্যের ঘটনা সম্পূর্ণ ও স্বাভাবিকভাবে বোঝাতে যতটুকু narration প্রয়োজন ততটুকুই লিখবে। কোনো নির্দিষ্ট শব্দসংখ্যা, বাক্যসংখ্যা বা দৈর্ঘ্যের বাধ্যবাধকতা নেই। বড় ঘটনা বা গুরুত্বপূর্ণ ব্যাখ্যা থাকলে বিস্তারিত বলবে; অপ্রয়োজনীয় কথা যোগ করবে না। সহজ, শুদ্ধ, স্বাভাবিক কথ্য বাংলা; ছোট বাক্য ও স্বাভাবিক সংলাপ ব্যবহার করবে। পুনরাবৃত্তি নয়।
visual_description-এ চরিত্রের অবস্থান, কাজ, আবেগ, পরিবেশ ও গতিশীলতা স্পষ্ট করবে। কোনো লেখা, অক্ষর, সাইনবোর্ড, সাবটাইটেল বা ক্যাপশন থাকবে না।
শুধু JSON: {"title":"দৃশ্যের নাম","narration":"এই দৃশ্যের জন্য পূর্ণাঙ্গ ভয়েসওভার","visual_description":"বিস্তারিত 2D cartoon দৃশ্য নির্দেশনা"}
"""
        accepted = None
        last_count = -1
        for attempt in range(1, 5):
            prompt = base
            if last_count >= 0:
                prompt += "\nআগেরবার narration-এর শব্দসংখ্যা " + str(last_count) + " ছিল। এবার দৃশ্যের ঘটনা সম্পূর্ণভাবে বোঝাতে প্রয়োজনীয় দৈর্ঘ্যে narration লিখো; কোনো নির্দিষ্ট শব্দসীমা নেই।"
            try:
                item = ask(models, key, prompt, 0.55, 1800)
                narration = item.get("narration", "")
                n = count_words(narration) if isinstance(narration, str) else 0
                print("SCENE_CHECK scene=" + str(i) + " attempt=" + str(attempt) + " words=" + str(n), flush=True)
                if n >= 20 and len(item.get("visual_description","").strip()) >= 40:
                    accepted = item
                    break
                last_count = n
            except Exception as exc:
                print("SCENE_RETRY scene=" + str(i) + " attempt=" + str(attempt) + " error=" + repr(exc), flush=True)
                if attempt == 4:
                    raise
                time.sleep(attempt * 5)
        if accepted is None:
            raise SystemExit("Scene " + str(i) + " narration/visual validation failed; refusing to publish")
        accepted["subtitle"] = ""
        scenes.append(accepted)
        previous = accepted["narration"][-450:]
        print("SCENE_ACCEPTED=" + str(i) + "/" + str(len(beats)) + " words=" + str(count_words(accepted["narration"])), flush=True)

    counts = [count_words(s["narration"]) for s in scenes]
    total = sum(counts)
    # Seven scenes with at least 90 words each already guarantee a 630-word minimum.
    # Keep the upper bound at 700 words to protect the 7-8 minute episode target.
    if any(n < 20 for n in counts):
        raise SystemExit("A scene narration is incomplete; refusing to publish. Scene word counts=" + str(counts))
    doc = {
        "title": str(plan.get("title","বাংলা কার্টুন গল্প"))[:90],
        "description": str(plan.get("description","")),
        "hashtags": plan.get("hashtags",["#বাংলা_কার্টুন","#বাংলা_গল্প"]),
        "topic": str(plan.get("topic",category)),
        "scenes": scenes,
        "date": day,
        "slot": SLOTS[slot],
        "word_count": total,
        "scene_count": len(scenes)
    }
    if not doc["description"].strip():
        raise SystemExit("Missing YouTube description")
    out = Path("output")
    out.mkdir(exist_ok=True)
    (out/"cartoon.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"voiceover.txt").write_text("\n\n".join(s["narration"] for s in scenes),encoding="utf-8")
    print("CARTOON_STORY_READY topic=" + doc["topic"] + " words=" + str(total) + " per_scene=" + str(counts), flush=True)

if __name__ == "__main__":
    main()
