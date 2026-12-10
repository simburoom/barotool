"""검색이 쌓인 장소의 고정 주소 페이지(/now/<장소>/)와 sitemap-now.xml을 만든다.
기준: 서버(/api/places)가 고른 장소 중, 실측 기록이 2건 이상 쌓인 곳만(내용 없는 페이지를 만들지 않는다)."""
import html, json, pathlib, re, urllib.parse, urllib.request

SITE = "https://barotool.kr"
ROOT = pathlib.Path(__file__).resolve().parent.parent
API = json.loads((ROOT / "now/api.json").read_text())["url"].rstrip("/")
MIN_ROWS = 2


def get(path):
    req = urllib.request.Request(API + path, headers={"user-agent": "barotool-pages/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def table(kind, rows):
    if kind == "seoul":
        head = "<tr><th>시각</th><th>서울시 혼잡도</th><th>추정 인원</th></tr>"
        body = "".join(f"<tr><td>{html.escape(r['t'])}</td><td>{html.escape(str(r.get('level','')))}</td><td>{int(r.get('min',0)):,}~{int(r.get('max',0)):,}명</td></tr>" for r in rows)
    else:
        head = "<tr><th>시각</th><th>평균 대기</th><th>운영 중</th><th>60분 넘는 곳</th></tr>"
        body = "".join(f"<tr><td>{html.escape(r['t'])}</td><td>{r['avg']}분</td><td>{r.get('open',0)}곳</td><td>{r.get('over60',0)}곳</td></tr>" for r in rows if r.get("avg") is not None)
    return f"<table>{head}{body}</table>" if body else ""


def main():
    tpl = (ROOT / "now/index.html").read_text(encoding="utf-8")
    places = get("/api/places").get("places", [])
    made = []
    for pl in places:
        name, kind = pl["name"].strip(), pl["kind"]
        if not re.fullmatch(r"[0-9A-Za-z가-힣 ·\-]{2,30}", name):
            continue
        h = get("/api/history?place=" + urllib.parse.quote(name))
        today, yday = h["today"]["rows"], h["yesterday"]["rows"]
        if len(today) + len(yday) < MIN_ROWS:
            continue
        n = html.escape(name)
        url = f"{SITE}/now/{urllib.parse.quote(name)}/"
        what = "실시간 인파" if kind == "seoul" else "대기 상황"
        src = "서울시 실시간 도시데이터" if kind == "seoul" else "Queue-Times.com"
        title = f"{n} 지금 상황 - {what}·날씨 | 바로툴"
        desc = f"{n} 지금 가도 될까요? {what}, 지금 날씨와 옷차림, 방금 올라온 소식을 한 화면에서 확인하세요. 30분마다 기록합니다."
        snap = f'<div class="card"><h2>{n} 오늘 기록</h2>{table(kind, today[-12:]) or "<p class=note>오늘 기록이 곧 쌓여요.</p>"}'
        if yday:
            t = table(kind, yday[-48::4])
            if t:
                snap += f'<h2 style="margin-top:14px">어제 기록</h2>{t}'
        snap += f'<p class="note">출처: {src} · 30분마다 기록한 수치 그대로예요.</p></div>'
        s = tpl
        s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{title}</title>", s, count=1)
        s = re.sub(r'<meta name="description" content=".*?">', lambda m: f'<meta name="description" content="{desc}">', s, count=1)
        s = s.replace('<link rel="canonical" href="https://barotool.kr/now/">', f'<link rel="canonical" href="{url}">', 1)
        s = re.sub(r'<meta property="og:title" content=".*?">', lambda m: f'<meta property="og:title" content="{n} 지금 상황">', s, count=1)
        s = s.replace('<meta property="og:url" content="https://barotool.kr/now/">', f'<meta property="og:url" content="{url}">', 1)
        s = s.replace("<h1>지금 현장 검색</h1>", f'<h1>{n} 지금 상황</h1>', 1)
        s = s.replace('<div id="out"></div>', f'<div id="out"></div>\n{snap}', 1)
        s = s.replace('<script src="/now/now.js"></script>', f"<script>window.NOW_Q={json.dumps(name, ensure_ascii=False)}</script>\n<script src=\"/now/now.js\"></script>", 1)
        d = ROOT / "now" / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(s, encoding="utf-8")
        made.append({"name": name, "url": url})
    (ROOT / "now/places.json").write_text(json.dumps({"places": made}, ensure_ascii=False), encoding="utf-8")
    urls = "".join(f"<url><loc>{html.escape(p['url'])}</loc></url>" for p in made)
    (ROOT / "sitemap-now.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
    print("pages:", [p["name"] for p in made])


if __name__ == "__main__":
    main()
