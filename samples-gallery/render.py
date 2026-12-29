#!/usr/bin/env python3
"""items.json 순서대로 public/index.html 을 만든다.
"store": true 인 항목은 저장소에 파일이 없고 따로 올려 둔 것이다(올리기.md).
real(실제 작업)이 비어 있으면 그 구역과 소제목은 화면에 나오지 않는다."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent


def card(item, lazy):
    vid, title = item["id"], html.escape(item["title"])
    for path in (f"v/{vid}.mp4", f"p/{vid}.jpg"):
        if not item.get("store") and not (ROOT / "public" / path).exists():
            raise SystemExit(f"파일이 없습니다: {path}")
    m, s = divmod(item["sec"], 60)
    dur = f"{m}분 {s}초" if m else f"{s}초"
    tall = " tall" if item.get("tall") else ""
    loading = 'loading="lazy" ' if lazy else ""
    return (
        f'<li class="c{tall}"><div class="f">'
        f'<video src="v/{vid}.mp4" poster="p/{vid}.jpg" preload="none" playsinline webkit-playsinline controls></video>'
        f'<button type="button" class="play" aria-label="{title} 재생"><img src="p/{vid}.jpg" alt="" {loading}decoding="async">'
        f'<i></i><span>{dur}</span></button></div><h3>{title}</h3></li>'
    )


def section(title, items, start):
    head = f"<h2>{title}</h2>" if title else ""
    cards = "".join(card(it, start + i >= 2) for i, it in enumerate(items))
    return f"<section>{head}<ol>{cards}</ol></section>"


data = json.loads((ROOT / "items.json").read_text())
real, samples = data["real"], data["samples"]
body = (section("실제 작업", real, 0) if real else "") + section("샘플" if real else "", samples, len(real))
page = (ROOT / "template.html").read_text().replace("<!--LIST-->", body)
(ROOT / "public/index.html").write_text(page)
print(f"실제 작업 {len(real)}개, 샘플 {len(samples)}개")
