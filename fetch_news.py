"""抓取 sources.json 中的公开 RSS，生成 data/news.json。

黑料类来源在输出中标记 unverified=true，未经核实，仅供参考。
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import feedparser

try:
    import trafilatura
except ImportError:
    trafilatura = None

ROOT = Path(__file__).resolve().parent
MAX_PER_SOURCE = int(os.getenv("MAX_PER_SOURCE", "10"))
EXTRACT_PER_SOURCE = int(os.getenv("EXTRACT_PER_SOURCE", "3"))
USER_AGENT = "global-news-bot/1.0 (+https://github.com/Kitdxs/global-news)"


def clean_html(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", text).strip()


def extract_text(url):
    if trafilatura is None:
        return ""
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return ""
        return (trafilatura.extract(downloaded) or "")[:3000]
    except Exception:
        return ""


def main():
    config = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    items = []
    errors = []
    seen = set()
    for source in config.get("sources", []):
        name = source.get("name", "")
        try:
            feed = feedparser.parse(source["url"], agent=USER_AGENT)
        except Exception as exc:
            errors.append({"source": name, "error": str(exc)})
            continue
        if not feed.entries:
            errors.append({"source": name, "error": "no entries"})
            continue
        for index, entry in enumerate(feed.entries[:MAX_PER_SOURCE]):
            title = clean_html(entry.get("title", ""))
            link = (entry.get("link") or "").strip()
            if not title or not link or link in seen:
                continue
            seen.add(link)
            items.append({
                "title": title,
                "link": link,
                "source": name,
                "category": source.get("category", ""),
                "unverified": bool(source.get("unverified", False)),
                "published": entry.get("published") or entry.get("updated") or "",
                "summary": clean_html(entry.get("summary", ""))[:1000],
                "content": extract_text(link) if index < EXTRACT_PER_SOURCE else "",
            })
    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(items),
        "errors": errors,
        "items": items,
    }
    out_path = ROOT / "data" / "news.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(items)} items, {len(errors)} source errors")
    if not items:
        sys.exit(1)


if __name__ == "__main__":
    main()
