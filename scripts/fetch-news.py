#!/usr/bin/env python3
"""Googleニュース日本版トップRSSから見出し5件を取得して news.json を書く。NHK記事は除外。"""
import json, re, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

URL = "https://news.google.com/rss?hl=ja&gl=JP&ceid=JP:ja"
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
data = urllib.request.urlopen(req, timeout=30).read()
root = ET.fromstring(data)
items = []
for it in root.findall(".//item"):
    title = (it.findtext("title") or "").strip()
    link = (it.findtext("link") or "").strip()
    if not title or "NHK" in title:
        continue
    source = ""
    if " - " in title:
        title, source = title.rsplit(" - ", 1)
    if "NHK" in source:
        continue
    pub = ""
    raw = it.findtext("pubDate")
    if raw:
        try:
            dt = parsedate_to_datetime(raw).astimezone(timezone(timedelta(hours=9)))
            pub = f"{dt.month}月{dt.day}日 {dt:%H:%M}"
        except Exception:
            pass
    items.append({"title": title, "link": link, "source": source, "publishedAt": pub})
    if len(items) >= 5:
        break
out = {"updatedAt": datetime.now(timezone.utc).isoformat(), "items": items}
with open("news.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"wrote {len(items)} items")
