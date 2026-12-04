#!/usr/bin/env python3
"""Fetch reusable, attributed documentary stills from Wikimedia Commons."""
import json, re, time
from pathlib import Path
import requests
from PIL import Image
API="https://commons.wikimedia.org/w/api.php"
SESSION=requests.Session()
SESSION.headers.update({"User-Agent":"BanglaDocumentaryFactory/1.0 (educational documentary automation)"})
OUT=Path("output/stock-scenes")
def search_terms(scene):
    prompt=str(scene.get("visual_prompt",""))
    prompt=re.split(r"[.;]",prompt)[0]
    prompt=re.sub(r"\b(cinematic|photorealistic|documentary|camera|lighting|shot|wide|close-up|4k|8k|realistic)\b"," ",prompt,flags=re.I)
    query=" ".join(re.findall(r"[A-Za-z][A-Za-z'-]{2,}",prompt)[:9]).strip()
    return query if len(query)>=8 else str(scene.get("title","documentary history"))
def candidates(query):
    params={"action":"query","format":"json","generator":"search","gsrsearch":"filetype:bitmap "+query,"gsrnamespace":6,"gsrlimit":15,"prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":1920}
    r=SESSION.get(API,params=params,timeout=45); r.raise_for_status()
    pages=r.json().get("query",{}).get("pages",{})
    out=[]
    for page in pages.values():
        info=(page.get("imageinfo") or [{}])[0]; url=info.get("thumburl") or info.get("url")
        if not url: continue
        meta=info.get("extmetadata",{}); clean=lambda x: re.sub("<[^>]+>","",x or "")
        out.append({"title":page.get("title",""),"url":url,"source":info.get("descriptionurl",""),"license":clean(meta.get("LicenseShortName",{}).get("value","License not specified")),"artist":clean(meta.get("Artist",{}).get("value","Unknown"))[:400]})
    return out
def main():
    plan=json.loads(Path("output/documentary.json").read_text(encoding="utf-8")); OUT.mkdir(parents=True,exist_ok=True)
    credits=["Wikimedia Commons visual sources (file pages and license information):"]
    for i,scene in enumerate(plan["scenes"],1):
        target=OUT/f"scene-{i:02d}.jpg"; query=search_terms(scene)
        print(f"COMMONS_SEARCH scene={i}/7 query={query}",flush=True)
        for item in candidates(query):
            try:
                r=SESSION.get(item["url"],timeout=60); r.raise_for_status()
                tmp=OUT/f".scene-{i:02d}.download"; tmp.write_bytes(r.content)
                with Image.open(tmp) as im: im.verify()
                with Image.open(tmp) as im:
                    if im.width<640 or im.height<360: tmp.unlink(missing_ok=True); continue
                    im.convert("RGB").save(target,"JPEG",quality=91,optimize=True)
                tmp.unlink(missing_ok=True)
                credits.append(f"Scene {i}: {item['title']} | Creator: {item['artist']} | License: {item['license']} | Source: {item['source']}")
                print(f"COMMONS_IMAGE_READY scene={i} license={item['license']}",flush=True); break
            except Exception as exc: print(f"COMMONS_CANDIDATE_SKIPPED scene={i}: {exc}",flush=True)
        else: print(f"COMMONS_NO_MATCH scene={i}; built-in animated visual will be used",flush=True)
        time.sleep(1)
    Path("output/CREDITS.txt").write_text("\n".join(credits)+"\n",encoding="utf-8")
    print(f"COMMONS_VISUALS_READY: {len(list(OUT.glob('scene-*.jpg')))} / 7")
if __name__=="__main__": main()
