#!/usr/bin/env python3
"""Generate one original Bangla cartoon story package for a scheduled slot."""
import json, os, re, requests, time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

CATEGORIES = ["বাংলাদেশ ও বিশ্বের সাম্প্রতিক ঘটনা", "ইতিহাসের ঘটনা", "সামাজিক সচেতনতা", "বিজ্ঞান ও আবিষ্কার", "মানবিক ও অনুপ্রেরণামূলক ঘটনা", "রহস্য ও শিক্ষণীয় গল্প"]
SLOTS = {"10": 10, "15": 15, "20": 20}


def parse_gemini_json(response):
    """Parse Gemini JSON safely; reject truncated or structurally invalid responses."""
    data=response.json()
    candidates=data.get("candidates") or []
    if not candidates:
        raise ValueError("Gemini response contains no candidates")
    candidate=candidates[0]
    finish=candidate.get("finishReason","UNKNOWN")
    parts=candidate.get("content",{}).get("parts",[])
    raw="".join(part.get("text","") for part in parts if isinstance(part,dict))
    if not raw.strip():
        raise ValueError(f"Gemini returned empty text (finishReason={finish})")
    cleaned=raw.strip()
    cleaned=re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE)
    try:
        parsed=json.loads(cleaned)
    except json.JSONDecodeError:
        # Recover a complete JSON object if the model wrapped it in explanatory text.
        first=cleaned.find("{")
        last=cleaned.rfind("}")
        if first >= 0 and last > first:
            parsed=json.loads(cleaned[first:last+1])
        else:
            raise ValueError(f"Gemini returned malformed/truncated JSON (finishReason={finish}, chars={len(raw)}): {raw[-300:]}")
    if not isinstance(parsed,dict):
        raise ValueError("Gemini JSON root must be an object")
    return parsed, raw, finish


def request_json_repair(model, key, broken_text, finish_reason, retryable_http):
    """Ask Gemini to repair malformed JSON without changing story meaning."""
    repair_prompt = (
        "তুমি JSON মেরামতকারী। নিচের অসম্পূর্ণ/ভুল JSON-কে বৈধ, সম্পূর্ণ JSON-এ ঠিক করো। "
        "সব বাংলা লেখা ও গল্পের অর্থ অপরিবর্তিত রাখবে; কেবল JSON syntax ঠিক করবে। "
        "কোনো ব্যাখ্যা বা markdown fence নয়। scenes ঠিক ৭টি থাকবে। "
        "যদি শেষ অংশ কাটা থাকে, একই গল্পের স্বাভাবিক ধারাবাহিকতায় সেটি সম্পূর্ণ করবে। "
        "শুধু বৈধ JSON ফেরত দেবে।\\n\\n"
        + broken_text
    )
    payload={"contents":[{"parts":[{"text":repair_prompt}]}],
             "generationConfig":{"responseMimeType":"application/json","temperature":0.1,"maxOutputTokens":8192}}
    endpoint=f"https://generativelanguage.googleapis.com/v1beta/{model}:generateContent"
    for attempt_no in range(1,3):
        try:
            rr=requests.post(endpoint,params={"key":key},json=payload,timeout=(20,240))
            if rr.ok:
                return parse_gemini_json(rr)
            print(f"GEMINI_JSON_REPAIR_HTTP={rr.status_code} attempt={attempt_no}/2",flush=True)
            if rr.status_code not in retryable_http: break
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError, ValueError) as exc:
            print(f"GEMINI_JSON_REPAIR_RETRY={attempt_no}/2 error={type(exc).__name__}: {exc}",flush=True)
        if attempt_no < 2: time.sleep(8*attempt_no)
    return None

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--slot", choices=["10","15","20","auto"], default="auto")
    a=p.parse_args()
    now=datetime.now(ZoneInfo("Asia/Dhaka"))
    slot=str(now.hour) if a.slot=="auto" else a.slot
    if slot not in SLOTS: slot=min(SLOTS,key=lambda k:abs(SLOTS[k]-now.hour))
    day=now.strftime("%Y-%m-%d")
    # Rotate categories by date and slot so the three daily episodes start from distinct subject areas.
    category=CATEGORIES[(now.timetuple().tm_yday + SLOTS[slot]//5) % len(CATEGORIES)]
    key=os.environ.get("GEMINI_API_KEY","").strip()
    if not key: raise SystemExit("Missing GEMINI_API_KEY GitHub Actions secret.")
    prompt="""
তুমি বাংলা কার্টুন সিরিজের প্রধান গল্পকার ও তথ্য-যাচাই সম্পাদক।
তারিখ __DAY__, বাংলাদেশ সময় __SLOT__:০০, বিষয়শ্রেণি __CATEGORY__।
৭-৮ মিনিটের একটি সম্পূর্ণ নতুন, আকর্ষণীয় বাংলা 2D কার্টুন গল্প বানাও। বিষয় হবে বাস্তব ঘটনা/ইতিহাস/সামাজিক সমস্যা/বিজ্ঞান অথবা শিক্ষামূলক কল্পকাহিনি। বাস্তব ঘটনা হলে তারিখ, নাম, সংখ্যা বা উদ্ধৃতি বানাবে না; নিশ্চিত না হলে সাধারণভাবে বলবে। শিশু ও পরিবারের উপযোগী, সহিংসতার গ্রাফিক বর্ণনা নয়।
একটি স্থায়ী 2D cartoon cast রাখো: রাফি (১২ বছরের কৌতূহলী ছেলে, নীল জামা), মীরা (১২ বছরের বুদ্ধিমতী মেয়ে, হলুদ জামা), দাদু (সাদা চুল, চশমা, সবুজ পাঞ্জাবি)। গল্পের প্রয়োজনে পার্শ্বচরিত্র যোগ হতে পারে। প্রতিটি দৃশ্যে একই চরিত্রের পোশাক/চেহারা অপরিবর্তিত রাখবে।
মোট ৭টি দৃশ্য, প্রতিটি narration ৯৩-৯৯ বাংলা শব্দ লেখো; সাতটি দৃশ্য মিলিয়ে মোট ৬৫১-৬৯৩ শব্দ রাখো। গল্প সংক্ষিপ্ত, টানটান ও আবেগপূর্ণ হবে; অপ্রয়োজনীয় বর্ণনা বা একই কথা পুনরাবৃত্তি করবে না। সংলাপসহ খুব স্বাভাবিক, সহজ ও শুদ্ধ কথ্য বাংলা ব্যবহার করবে। অপ্রচলিত/কঠিন শব্দ, ইংরেজি মিশ্রণ, জড়ানো বাক্য, ভুল বিভক্তি ও উচ্চারণে বিভ্রান্তিকর শব্দ এড়িয়ে চলবে। সংলাপগুলো ছোট বাক্যে লিখবে; যতিচিহ্ন দিয়ে স্বাভাবিক বিরতি দেবে। প্রতিটি narration একবার মনে মনে পড়ে ভাষাগত ভুল সংশোধন করবে। ভিডিওর দৃশ্যে কোনো লেখা, শিরোনাম, সাবটাইটেল, ক্যাপশন, সাইনবোর্ড বা অক্ষর থাকবে না। প্রতিটি দৃশ্যের visual_description বাংলায় লিখবে যাতে 2D cartoon renderer দৃশ্যের বিষয় বুঝতে পারে।
JSON ছাড়া কিছু দেবে না:
{
"title":"সর্বোচ্চ ৯০ অক্ষরের বাংলা শিরোনাম",
"description":"বাংলায় বিস্তারিত ২-৩ অনুচ্ছেদের YouTube description",
"hashtags":["#বাংলা_কার্টুন","#বাংলা_গল্প"],
"topic":"গল্পের নির্দিষ্ট বিষয়",
"scenes":[
{"title":"দৃশ্যের নাম","subtitle":"","narration":"পূর্ণ বাংলা ভয়েসওভার","visual_description":"দৃশ্যের বিস্তারিত কার্টুন নির্দেশনা"}
]
}
শুরুতে শক্তিশালী হুক, মাঝখানে কৌতূহল ও আবেগ, শেষে অর্থপূর্ণ সমাধান/শিক্ষা। একই দিনের ১০/১৫/২০টার অন্য স্লটের বিষয় থেকে আলাদা বিষয় বেছে নাও। SEO description-এ ভিডিওর সারাংশ, শিক্ষণীয় দিক, এবং দর্শককে সাবস্ক্রাইব করার আহ্বান রাখো।
"""
    prompt = prompt.replace("__DAY__", day).replace("__SLOT__", str(SLOTS[slot])).replace("__CATEGORY__", category)
    url="https://generativelanguage.googleapis.com/v1beta/models"
    mr=None
    for discovery_try in range(1,4):
        try:
            mr=requests.get(url,params={"key":key},timeout=(15,90))
            mr.raise_for_status()
            break
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
            print(f"GEMINI_MODEL_DISCOVERY_RETRY={discovery_try}/3 ERROR={type(exc).__name__}",flush=True)
            if discovery_try==3: raise
            time.sleep(5*discovery_try)
        except requests.exceptions.HTTPError:
            if mr is not None and mr.status_code not in (429,500,502,503,504): raise
            print(f"GEMINI_MODEL_DISCOVERY_HTTP_RETRY={discovery_try}/3 HTTP={mr.status_code}",flush=True)
            if discovery_try==3: mr.raise_for_status()
            time.sleep(5*discovery_try)
    models=[m["name"] for m in mr.json().get("models",[]) if "generateContent" in m.get("supportedGenerationMethods",[]) and not any(x in m.get("name","").lower() for x in ["tts","audio","live","embedding","image","gemini-2.5","gemini-2.0"])]
    if not models: raise SystemExit("No supported non-legacy Gemini text model available for this API key. Check Google AI Studio model access.")
    # Prefer current Flash-family models, but try other listed text models if an account-specific 404/403 occurs.
    def model_rank(name):
        n=name.lower()
        for i,hint in enumerate(["gemini-3.5-flash-lite","gemini-3.8-flash","gemini-3.5-flash","gemini-3.1-flash-lite","gemini-3.1-flash"]):
            if hint in n: return i
        return 100
    candidates=sorted(models,key=model_rank)
    payload={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json","temperature":0.85,"maxOutputTokens":8192}}
    response=None
    selected_model=None
    # Bounded retries prevent transient Gemini outages from aborting the whole job.
    retryable_http=(429,500,502,503,504)
    for model in candidates[:4]:
        endpoint=f"https://generativelanguage.googleapis.com/v1beta/{model}:generateContent"
        for attempt_no in range(1,3):
            try:
                attempt=requests.post(endpoint,params={"key":key},json=payload,timeout=(20,240))
                if attempt.ok:
                    response=attempt
                    selected_model=model
                    print(f"GEMINI_MODEL_SELECTED={model}",flush=True)
                    break
                print(f"GEMINI_MODEL_UNAVAILABLE={model} HTTP={attempt.status_code} ATTEMPT={attempt_no}/2",flush=True)
                if attempt.status_code in (400,403,404):
                    break
                if attempt.status_code not in retryable_http:
                    attempt.raise_for_status()
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
                print(f"GEMINI_REQUEST_RETRY model={model} attempt={attempt_no}/2 error={type(exc).__name__}",flush=True)
            if attempt_no < 2:
                time.sleep(8 * attempt_no)
        if response is not None:
            break
    if response is None:
        raise SystemExit("All listed non-legacy Gemini text models failed. Check the API key/project model access and quota in Google AI Studio.")
    try:
        doc, raw, finish_reason=parse_gemini_json(response)
        print(f"GEMINI_JSON_VALID finishReason={finish_reason}",flush=True)
    except ValueError as exc:
        print(f"GEMINI_JSON_INVALID={exc}",flush=True)
        broken_text=response.text
        try:
            api_data=response.json()
            api_candidates=api_data.get("candidates") or []
            if api_candidates:
                broken_text="".join(part.get("text","") for part in api_candidates[0].get("content",{}).get("parts",[]) if isinstance(part,dict))
        except (ValueError, AttributeError, TypeError):
            pass
        repaired=request_json_repair(selected_model,key,broken_text,
                                     "MALFORMED",retryable_http)
        if repaired is None:
            raise SystemExit("Gemini response was not valid JSON and automatic JSON repair failed.")
        doc, raw, finish_reason=repaired
        print(f"GEMINI_JSON_REPAIRED finishReason={finish_reason}",flush=True)
    scenes=doc.get("scenes",[])
    if len(scenes)!=7: raise SystemExit(f"Expected 7 scenes, received {len(scenes)}")
    def narration_counts(scene_list):
        return [len(re.findall(r"\S+", str(scene.get("narration", "")))) for scene in scene_list]

    # Validate total length AND each scene independently; retry targeted corrections.
    scene_words=narration_counts(scenes)
    words=sum(scene_words)
    for repair_round in range(1,4):
        valid=(len(scenes)==7 and 650 <= words <= 700
               and all(90 <= count <= 105 for count in scene_words))
        if valid:
            break
        print(
            f"SCRIPT_LENGTH_REPAIR_REQUIRED round={repair_round}/3 "
            f"total={words} per_scene={scene_words}",
            flush=True
        )
        repair_prompt=(
            "তুমি একজন অভিজ্ঞ বাংলা গল্প সম্পাদক। নিচের JSON গল্পটি সংশোধন করো। "
            "ঠিক ৭টি দৃশ্য রাখতে হবে। প্রতিটি দৃশ্যের narration ৯৩-৯৯ শব্দের মধ্যে লিখবে "
            "এবং সব narration মিলিয়ে মোট ৬৫১-৬৯৩ শব্দ নিশ্চিত করবে। "
            "প্রথমে প্রতিটি দৃশ্যের শব্দসংখ্যা আলাদাভাবে গুনে নেবে; কোনো দৃশ্য কম বা বেশি হলে "
            "সেই দৃশ্যটি সংশোধন করবে। মোট শব্দ ঠিক থাকলেও কোনো দৃশ্যের সীমা ভাঙা চলবে না। "
            "শুধু narration-এর দৈর্ঘ্য ঠিক করতে হবে; গল্পের বিষয়, চরিত্র, ঘটনা ও ধারাবাহিকতা বজায় রাখবে। "
            "স্বাভাবিক, শুদ্ধ ও সহজ কথ্য বাংলা ব্যবহার করবে। প্রতিটি narration-এ পূর্ণ বাক্য থাকবে। "
            "কোনো অন-স্ক্রিন লেখা, সাবটাইটেল বা ক্যাপশন যোগ করবে না। "
            "শুধু সম্পূর্ণ বৈধ JSON ফেরত দেবে, কোনো ব্যাখ্যা নয়.\n"
            f"বর্তমান মোট শব্দ: {words}; দৃশ্যভিত্তিক শব্দসংখ্যা: {scene_words}.\n\n"
            + json.dumps(doc, ensure_ascii=False)
        )
        repair_payload={"contents":[{"parts":[{"text":repair_prompt}]}],
                        "generationConfig":{"responseMimeType":"application/json","temperature":0.25,"maxOutputTokens":8192}}
        repair_url=f"https://generativelanguage.googleapis.com/v1beta/{selected_model}:generateContent"
        repaired_doc=None
        for api_try in range(1,4):
            try:
                rr=requests.post(repair_url,params={"key":key},json=repair_payload,timeout=(20,240))
                if rr.ok:
                    try:
                        candidate_doc, _, _=parse_gemini_json(rr)
                        if len(candidate_doc.get("scenes",[]))==7:
                            repaired_doc=candidate_doc
                    except ValueError as exc:
                        print(f"GEMINI_LENGTH_REPAIR_INVALID_JSON={exc}",flush=True)
                    break
                print(f"GEMINI_LENGTH_REPAIR_HTTP={rr.status_code} attempt={api_try}/3",flush=True)
                if rr.status_code not in retryable_http:
                    break
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as exc:
                print(f"GEMINI_LENGTH_REPAIR_RETRY={api_try}/3 error={type(exc).__name__}",flush=True)
            if api_try < 3:
                time.sleep(8*api_try)
        if repaired_doc is None:
            continue
        doc=repaired_doc
        scenes=doc["scenes"]
        scene_words=narration_counts(scenes)
        words=sum(scene_words)
        print(
            f"SCRIPT_LENGTH_REPAIR_RESULT round={repair_round} "
            f"total={words} per_scene={scene_words}",
            flush=True
        )

    if len(scenes)!=7:
        raise SystemExit(f"Expected 7 scenes after repair, received {len(scenes)}")
    # Subtitles are intentionally disabled: the finished video must contain no on-screen text.
    for i, scene in enumerate(scenes,1):
        scene["subtitle"] = ""
        limits={"title":3,"narration":100,"visual_description":20}
        for field, minimum in limits.items():
            value=scene.get(field)
            if not isinstance(value,str) or len(value.strip())<minimum:
                actual=len(value.strip()) if isinstance(value,str) else 0
                raise SystemExit(f"Scene {i} field '{field}' is missing/too short (length={actual}, minimum={minimum}).")
    scene_words=[len(re.findall(r"\S+",scene["narration"])) for scene in scenes]
    words=sum(scene_words)
    if not 650 <= words <= 700 or any(count < 90 or count > 105 for count in scene_words):
        raise SystemExit(
            f"Script length validation failed after 3 repair rounds "
            f"(total={words}; per-scene={scene_words}; required total=650-700, "
            "each scene=90-105); refusing to publish."
        )
    doc.update({"date":day,"slot":SLOTS[slot],"topic":doc.get("topic",category),"word_count":words})
    out=Path("output"); out.mkdir(exist_ok=True)
    (out/"cartoon.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"voiceover.txt").write_text("\n\n".join(s["narration"] for s in scenes),encoding="utf-8")
    print(f"CARTOON_STORY_READY topic={doc['topic']} words={words} slot={SLOTS[slot]}")
if __name__=="__main__": main()
