import argparse
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from google import genai


CATEGORIES = [
    "রহস্যময় পৃথিবী",
    "প্রযুক্তি ও আবিষ্কার",
    "ইতিহাস ও সভ্যতা",
    "বিজ্ঞান ও মহাবিশ্ব",
    "পৃথিবীর বিস্ময়",
    "অজানা তথ্য ও রহস্য",
]


def build_prompt(category: str, content_type: str) -> str:
    if content_type == "long":
        duration = "৬–১০ মিনিট"
        structure = "শক্তিশালী হুক, ভূমিকা, ৪–৬টি মূল অধ্যায়, ব্যাখ্যা, উপসংহার"
    else:
        duration = "৪৫–৬০ সেকেন্ড"
        structure = "প্রথম ২ সেকেন্ডে হুক, সংক্ষিপ্ত ব্যাখ্যা, স্মরণীয় শেষ লাইন"

    return f"""
তুমি একজন দায়িত্বশীল বাংলা তথ্যচিত্র ও বিজ্ঞান-ইতিহাস বিষয়ক স্ক্রিপ্ট রাইটার।
বিষয় বিভাগ: {category}
ভিডিওর ধরন: {"দীর্ঘ ডকুমেন্টারি" if content_type == "long" else "YouTube Short"}
লক্ষ্য দৈর্ঘ্য: {duration}

বাংলায় একটি মৌলিক, আকর্ষণীয় এবং তথ্যভিত্তিক স্ক্রিপ্ট তৈরি করো।
গঠন: {structure}

নিয়ম:
- অতিরঞ্জিত বা ভুয়া দাবি করবে না।
- কোনো তথ্য নিশ্চিত না হলে [যাচাই প্রয়োজন] লিখবে।
- কাল্পনিক উদ্ধৃতি, ঘটনা, পরিসংখ্যান বা সূত্র বানাবে না।
- দর্শককে বিভ্রান্ত করে এমন শিরোনাম দেবে না।
- ভয়েসওভারের উপযোগী স্বাভাবিক কথ্য বাংলা ব্যবহার করবে।
- দৃশ্যের পরামর্শ এবং অন-স্ক্রিন টেক্সট আলাদা করে দেবে।
- শেষে আলাদা "তথ্য যাচাইয়ের তালিকা" ও "আরও গবেষণার জন্য সূত্র/কীওয়ার্ড" দেবে।
- কোনো সূত্র না দেখে থাকলে সেটিকে যাচাইকৃত সূত্র হিসেবে দাবি করবে না।

আউটপুট Markdown-এ দাও:
1. শিরোনাম
2. ভিডিওর সংক্ষিপ্ত পরিচিতি
3. ভয়েসওভার স্ক্রিপ্ট (দৃশ্য নির্দেশনাসহ)
4. তথ্য যাচাইয়ের তালিকা
5. গবেষণার জন্য প্রস্তাবিত সূত্র/কীওয়ার্ড
6. YouTube description ও ৫টি প্রাসঙ্গিক hashtag
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--type", choices=["long", "short"], default="long")
    parser.add_argument("--category", choices=CATEGORIES, default=CATEGORIES[0])
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is missing. Add it as a GitHub Actions secret.")

    # Google AI Studio reported that gemini-2.5-flash is unavailable to new users.
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=build_prompt(args.category, args.type),
    )

    script_text = response.text
    if not script_text:
        raise SystemExit("The model returned an empty response.")

    now = datetime.now(ZoneInfo("Asia/Dhaka")).strftime("%Y%m%d-%H%M%S")
    output_dir = Path("output/scripts")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{args.type}-{now}.md"
    output_file.write_text(script_text.strip() + "\n", encoding="utf-8")
    print(f"Script saved to {output_file}")


if __name__ == "__main__":
    main()
