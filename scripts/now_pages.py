"""검색이 쌓인 장소의 고정 주소 페이지(/now/<장소>/)와 sitemap-now.xml을 만든다.
기준: 서버(/api/places)가 고른 장소 중, 실측 기록이 2건 이상 쌓인 곳만(내용 없는 페이지를 만들지 않는다)."""
import datetime, html, json, pathlib, re, urllib.parse, urllib.request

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


# 12월·연말연시 행사 페이지: 주소는 고정, 내용은 열 때마다 실시간으로 채운다. (주소, 검색어, 안내 문장, 마지막 날)
EVENTS = [
    ("명동 크리스마스", "명동", "크리스마스 시즌 명동 거리에 지금 사람이 얼마나 모였는지 서울시가 발표하는 실시간 수치로 확인하세요. 지금 날씨와 옷차림, 명동역 지하철 도착, 방금 올라온 소식과 영상도 함께 보여 드려요.", "2026-12-27"),
    ("성수 크리스마스", "성수", "크리스마스 시즌 성수동 카페거리와 팝업 주변의 지금 인파를 서울시 실시간 수치로 확인하세요. 날씨와 옷차림, 방금 올라온 소식도 함께 보여 드려요.", "2026-12-27"),
    ("롯데월드 크리스마스", "롯데월드", "크리스마스 시즌 롯데월드, 지금 가도 될까요? 지금 날씨와 옷차림, 잠실역 지하철 도착, 방금 올라온 소식을 한 화면에서 확인하세요.", "2026-12-27"),
    ("에버랜드 크리스마스", "에버랜드", "크리스마스 시즌 에버랜드, 지금 가도 될까요? 공원 전체 평균 대기 시간과 운영 중인 놀이기구 수, 지금 날씨와 옷차림, 방금 올라온 소식을 한 화면에서 확인하세요.", "2026-12-27"),
    ("보신각 타종행사", "보신각 타종행사", "12월 31일 밤 보신각 주변은 지금 어떤가요? 종각 일대 실시간 인파 수치와 지금 날씨, 옷차림, 지하철 도착, 방금 올라온 소식과 영상을 모아 보여 드려요.", "2027-01-02"),
    ("정동진 해돋이", "정동진 해돋이", "새해 첫날 정동진 해돋이를 보러 가기 전에 지금 날씨와 하늘 상태, 옷차림, 방금 올라온 현장 소식과 영상을 확인하세요.", "2027-01-03"),
    ("호미곶 해돋이", "호미곶 해돋이", "새해 첫날 포항 호미곶 해돋이를 보러 가기 전에 지금 날씨와 하늘 상태, 옷차림, 방금 올라온 현장 소식과 영상을 확인하세요.", "2027-01-03"),
    ("해운대 해돋이", "해운대 해돋이", "새해 첫날 부산 해운대 해돋이를 보러 가기 전에 지금 날씨와 하늘 상태, 옷차림, 방금 올라온 현장 소식과 영상을 확인하세요.", "2027-01-03"),
]


def page(tpl, slug, q, title, desc, h1, extra):
    url = f"{SITE}/now/{urllib.parse.quote(slug)}/"
    s = tpl
    s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{title}</title>", s, count=1)
    s = re.sub(r'<meta name="description" content=".*?">', lambda m: f'<meta name="description" content="{desc}">', s, count=1)
    s = s.replace('<link rel="canonical" href="https://barotool.kr/now/">', f'<link rel="canonical" href="{url}">', 1)
    s = re.sub(r'<meta property="og:title" content=".*?">', lambda m: f'<meta property="og:title" content="{h1}">', s, count=1)
    s = s.replace('<meta property="og:url" content="https://barotool.kr/now/">', f'<meta property="og:url" content="{url}">', 1)
    s = s.replace("<h1>지금 현장 검색</h1>", f"<h1>{h1}</h1>", 1)
    s = s.replace('<div id="out"></div>', f'<div id="out"></div>\n{extra}', 1)
    s = s.replace('<script src="/now/now.js?v=8"></script>', f"<script>window.NOW_Q={json.dumps(q, ensure_ascii=False)}</script>\n<script src=\"/now/now.js?v=8\"></script>", 1)
    d = ROOT / "now" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(s, encoding="utf-8")
    return url


def main():
    tpl = (ROOT / "now/index.html").read_text(encoding="utf-8")
    today_kst = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")
    events = []
    for slug, q, intro, until in EVENTS:
        if today_kst > until:
            continue
        n = html.escape(slug)
        url = page(tpl, slug, q, f"{n} 지금 사람 많아? 실시간 상황·날씨·현장 소식 | 바로툴", html.escape(intro), f"{n} 지금 상황",
                   f'<div class="card"><h2>{n}, 가기 전에</h2><p>{html.escape(intro)}</p><p class="note">이 페이지는 열 때마다 지금 시점의 공개 데이터로 새로 채워져요.</p></div>')
        events.append({"name": slug, "url": url})
    places = get("/api/places").get("places", [])
    made = []
    for pl in places:
        name, kind = pl["name"].strip(), pl["kind"]
        if not re.fullmatch(r"[0-9A-Za-z가-힣 ·\-]{2,30}", name):
            continue
        h = get("/api/history?place=" + urllib.parse.quote(name))
        today, yday = h["today"]["rows"], h["yesterday"]["rows"]
        if kind == "park":  # 평균 0분은 원본에 대기시간이 없는 것이므로 기록으로 쓰지 않는다
            today, yday = ([r for r in x if r.get("avg")] for x in (today, yday))
        has_rows = len(today) + len(yday) >= MIN_ROWS
        if not has_rows and kind != "park":
            continue
        n = html.escape(name)
        url = f"{SITE}/now/{urllib.parse.quote(name)}/"
        what = "실시간 인파" if kind == "seoul" else "대기 상황" if has_rows else "현장 소식"
        src = "서울시 실시간 도시데이터" if kind == "seoul" else "Queue-Times.com"
        title = f"{n} 지금 사람 많아? {what}·날씨·교통 | 바로툴"
        desc = f"{n} 지금 가도 될까요? {what}, 지금 날씨와 옷차림, 방금 올라온 소식을 한 화면에서 확인하세요." + (" 30분마다 기록합니다." if has_rows else "")
        snap = f'<div class="card"><h2>{n} 오늘 기록</h2>{table(kind, today[-12:]) or "<p class=note>오늘 기록이 곧 쌓여요.</p>"}'
        if yday:
            t = table(kind, yday[-48::4])
            if t:
                snap += f'<h2 style="margin-top:14px">어제 기록</h2>{t}'
        snap += f'<p class="note">출처: {src} · 30분마다 기록한 수치 그대로예요.</p></div>'
        if not has_rows:
            snap = ""
        page(tpl, name, name, title, desc, f"{n} 지금 상황", snap)
        made.append({"name": name, "url": url})
    (ROOT / "now/places.json").write_text(json.dumps({"places": made, "events": events}, ensure_ascii=False), encoding="utf-8")
    urls = "".join(f"<url><loc>{html.escape(p['url'])}</loc></url>" for p in events + made)
    (ROOT / "sitemap-now.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
    print("pages:", [p["name"] for p in made], "events:", [p["name"] for p in events])


if __name__ == "__main__":
    main()
