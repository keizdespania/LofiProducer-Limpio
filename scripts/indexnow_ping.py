#!/usr/bin/env python3
"""Ping IndexNow (Bing/Yandex/Seznam/Naver; Google no usa IndexNow, va por sitemap/Search Console).
Uso: python3 scripts/indexnow_ping.py [url ...]  Sin urls: home + ultimas del sitemap."""
import json,sys,urllib.request,re
KEY="a95055e5da30463abc07bea67569cda8"; HOST="elencuadre.pages.dev"
urls=sys.argv[1:]
if not urls:
    sm=urllib.request.urlopen(f"https://{HOST}/sitemap.xml",timeout=30).read().decode()
    locs=re.findall(r"<loc>([^<]+)</loc>",sm)
    urls=[f"https://{HOST}/"]+[u for u in locs if "/analisis/2026-" in u or "/noticias/2026-" in u][-20:]
body=json.dumps({"host":HOST,"key":KEY,"keyLocation":f"https://{HOST}/{KEY}.txt","urlList":urls}).encode()
req=urllib.request.Request("https://api.indexnow.org/indexnow",data=body,headers={"Content-Type":"application/json"})
try:
    with urllib.request.urlopen(req,timeout=30) as r: print("IndexNow",r.status,len(urls),"urls")
except urllib.error.HTTPError as e: print("IndexNow",e.code,e.read()[:200]); raise SystemExit(1)
