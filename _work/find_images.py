"""Query Wikimedia Commons for candidate healthcare images (data only).

Usage: python -I _work/find_images.py <search term> [search term ...]
Prints title, mime, size and URL for raster (jpg/png) results, plus
1200px PNG thumbnails for SVG results.
"""
import json
import sys
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"


def query(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "dataset-curation/1.0 (coursework)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


for term in sys.argv[1:]:
    print(f"\n=== SEARCH: {term} ===")
    data = query({
        "action": "query", "format": "json",
        "generator": "search", "gsrsearch": f"{term}",
        "gsrnamespace": 6, "gsrlimit": 8,
        "prop": "imageinfo", "iiprop": "url|mime|size",
        "iiurlwidth": 1200,
    })
    pages = (data.get("query") or {}).get("pages") or {}
    for page in pages.values():
        infos = page.get("imageinfo") or [{}]
        info = infos[0]
        print(f"- {page.get('title')}")
        print(f"  mime={info.get('mime')} {info.get('width')}x{info.get('height')}")
        print(f"  url={info.get('url')}")
        if info.get("thumburl"):
            print(f"  thumb1200={info.get('thumburl')}")
