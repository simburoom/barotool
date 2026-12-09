"""지금 현장(barotool.kr/now) 데이터 수집기.

GitHub Actions가 20분마다 실행해 now/data.json 을 갱신한다.
- 놀이공원 대기시간: Queue-Times.com 무료 API (출처 표기 필수, 5분 갱신)
- 날씨: MET Norway Locationforecast (CC BY 4.0, 상업 이용 가능, User-Agent 필수)
- 서울 혼잡도: 서울 실시간 도시데이터 (SEOUL_KEY 있을 때만)
- 최신 블로그·카페 글: 네이버 검색 API sort=date (NAVER_ID/NAVER_SECRET 있을 때만)
키가 없거나 한 소스가 실패해도 나머지는 그대로 만든다.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

UA = "barotool-now/0.1 (+https://barotool.kr/about/)"
OUT = os.path.join(os.path.dirname(__file__), "..", "now", "data.json")

PARKS = [
    {"key": "everland", "name": "에버랜드", "qt": ["Everland"], "lat": 37.2939, "lon": 127.2025,
     "aliases": ["에버랜드", "everland", "에버"], "tag": "에버랜드"},
    {"key": "lotteworld", "name": "롯데월드 어드벤처", "qt": ["Lotte World"], "lat": 37.5111, "lon": 127.0980,
     "aliases": ["롯데월드", "lotteworld", "롯데월드어드벤처"], "tag": "롯데월드"},
    {"key": "usj", "name": "유니버설 스튜디오 재팬", "qt": ["Universal Studios Japan"], "lat": 34.6654, "lon": 135.4323,
     "aliases": ["유니버설스튜디오재팬", "유니버셜스튜디오재팬", "유니버셜", "유니버설", "usj", "오사카유니버셜"], "tag": "유니버셜스튜디오재팬"},
    {"key": "tdl", "name": "도쿄 디즈니랜드", "qt": ["Tokyo Disneyland"], "lat": 35.6329, "lon": 139.8804,
     "aliases": ["도쿄디즈니랜드", "디즈니랜드", "tokyodisneyland"], "tag": "도쿄디즈니랜드"},
    {"key": "tds", "name": "도쿄 디즈니씨", "qt": ["Tokyo DisneySea"], "lat": 35.6267, "lon": 139.8851,
     "aliases": ["도쿄디즈니씨", "디즈니씨", "tokyodisneysea"], "tag": "디즈니씨"},
]

# 영문 놀이기구 이름 일부 → 한국어 이름 (검색용 별칭)
RIDE_KO = {
    "t express": "티익스프레스", "t-express": "티익스프레스", "amazon express": "아마존 익스프레스",
    "safari": "사파리 월드", "lost valley": "로스트 밸리", "rolling x": "롤링 엑스 트레인",
    "hurricane": "허리케인", "thunder falls": "썬더폴스", "double rock spin": "더블 락스핀",
    "atlantis": "아틀란티스", "gyro drop": "자이로드롭", "gyro swing": "자이로스윙",
    "french revolution": "후렌치 레볼루션", "comet express": "혜성특급", "giant loop": "자이언트 루프",
    "flying dinosaur": "플라잉 다이너소어", "mario kart": "마리오카트", "harry potter": "해리포터",
    "minion": "미니언", "jurassic": "쥬라기 파크", "hollywood dream": "할리우드 드림",
    "yoshi": "요시", "donkey kong": "동키콩", "space mountain": "스페이스 마운틴",
    "beauty and the beast": "미녀와 야수", "big thunder": "빅썬더 마운틴", "splash mountain": "스플래시 마운틴",
    "soaring": "소어링", "tower of terror": "타워 오브 테러", "toy story": "토이스토리 매니아",
    "frozen": "겨울왕국", "journey to the center": "센터 오브 디 어스", "indiana jones": "인디아나 존스",
}

CITIES = [
    ("seoul", "서울", 37.5665, 126.9780, ["서울"]), ("busan", "부산", 35.1796, 129.0756, ["부산", "해운대"]),
    ("jeju", "제주", 33.4996, 126.5312, ["제주", "제주도"]), ("gangneung", "강릉", 37.7519, 128.8761, ["강릉"]),
    ("sokcho", "속초", 38.2070, 128.5918, ["속초", "설악산"]), ("gyeongju", "경주", 35.8562, 129.2247, ["경주"]),
    ("osaka", "오사카", 34.6937, 135.5023, ["오사카", "osaka"]), ("tokyo", "도쿄", 35.6762, 139.6503, ["도쿄", "동경", "tokyo"]),
    ("kyoto", "교토", 35.0116, 135.7681, ["교토", "kyoto"]), ("fukuoka", "후쿠오카", 33.5904, 130.4017, ["후쿠오카", "fukuoka"]),
    ("sapporo", "삿포로", 43.0618, 141.3545, ["삿포로", "sapporo", "홋카이도"]), ("okinawa", "오키나와", 26.2124, 127.6809, ["오키나와", "나하"]),
    ("taipei", "타이베이", 25.0330, 121.5654, ["타이베이", "대만", "타이페이"]), ("hongkong", "홍콩", 22.3193, 114.1694, ["홍콩"]),
    ("bangkok", "방콕", 13.7563, 100.5018, ["방콕", "태국"]), ("danang", "다낭", 16.0544, 108.2022, ["다낭"]),
    ("singapore", "싱가포르", 1.3521, 103.8198, ["싱가포르", "싱가폴"]), ("guam", "괌", 13.4443, 144.7937, ["괌"]),
    ("paris", "파리", 48.8566, 2.3522, ["파리"]), ("newyork", "뉴욕", 40.7128, -74.0060, ["뉴욕"]),
]

# 서울 실시간 도시데이터 장소명(공식 AREA_NM과 같아야 함)
SEOUL_AREAS = ["강남역", "홍대 관광특구", "명동 관광특구", "잠실 관광특구", "이태원 관광특구",
               "광화문·덕수궁", "여의도한강공원", "성수카페거리", "서울숲공원", "경복궁"]

SKY = {
    "clearsky": "맑음 ☀️", "fair": "대체로 맑음 🌤️", "partlycloudy": "구름 조금 ⛅", "cloudy": "흐림 ☁️", "fog": "안개 🌫️",
    "rain": "비 🌧️", "rainshowers": "소나기 🌦️", "sleet": "진눈깨비 🌨️", "sleetshowers": "진눈깨비 🌨️",
    "snow": "눈 ❄️", "snowshowers": "눈 소나기 ❄️",
}


def get(url, headers=None, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def sky_ko(code):
    base = re.sub(r"_(day|night|polartwilight)$", "", code or "")
    thunder = "andthunder" in base
    base = base.replace("andthunder", "")
    lvl = ""
    for p, w in (("light", "약한 "), ("heavy", "강한 ")):
        if base.startswith(p) and base[len(p):] in SKY:
            lvl, base = w, base[len(p):]
    txt = lvl + SKY.get(base, base)
    return txt + (" · 천둥 ⚡" if thunder else "")


def weather(lat, lon):
    d = get(f"https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={lat:.4f}&lon={lon:.4f}")
    ts = d["properties"]["timeseries"]
    now = datetime.now(timezone.utc)
    cur = min(ts[:6], key=lambda t: abs((datetime.fromisoformat(t["time"].replace("Z", "+00:00")) - now).total_seconds()))
    det = cur["data"]["instant"]["details"]
    nxt = cur["data"].get("next_1_hours") or cur["data"].get("next_6_hours") or {}
    code = nxt.get("summary", {}).get("symbol_code", "")
    precip = nxt.get("details", {}).get("precipitation_amount")
    later = []
    for t in ts[1:7]:
        n1 = t["data"].get("next_1_hours")
        if n1:
            later.append({"t": t["time"], "sky": sky_ko(n1["summary"]["symbol_code"]),
                          "mm": round(n1.get("details", {}).get("precipitation_amount") or 0, 1)})
    return {"temp": det.get("air_temperature"), "wind": det.get("wind_speed"), "hum": det.get("relative_humidity"),
            "sky": sky_ko(code), "code": code, "mm": round(precip or 0, 1), "later": later[:4]}


def parks():
    try:
        groups = get("https://queue-times.com/parks.json")
    except Exception as e:
        print("parks.json 실패", e, file=sys.stderr)
        return {}
    idx = {p["name"].lower(): p["id"] for g in groups for p in g["parks"]}
    out = {}
    for p in PARKS:
        pid = next((idx[n.lower()] for n in p["qt"] if n.lower() in idx), None)
        if pid is None:
            pid = next((v for k, v in idx.items() if p["qt"][0].lower() in k), None)
        if pid is None:
            continue
        try:
            d = get(f"https://queue-times.com/parks/{pid}/queue_times.json")
        except Exception as e:
            print("queue_times 실패", p["key"], e, file=sys.stderr)
            continue
        rides = [r for land in d.get("lands", []) for r in land.get("rides", [])] + d.get("rides", [])
        rs = []
        for r in rides:
            low = r["name"].lower()
            ko = next((v for k, v in RIDE_KO.items() if k in low), "")
            rs.append({"name": r["name"], "ko": ko, "open": r.get("is_open"), "wait": r.get("wait_time"),
                       "at": r.get("last_updated")})
        rs.sort(key=lambda r: (not r["open"], -(r["wait"] or 0)))
        out[p["key"]] = {"qt_id": pid, "rides": rs}
        time.sleep(1)
    return out


def naver(q, n=5):
    cid, sec = os.environ.get("NAVER_ID"), os.environ.get("NAVER_SECRET")
    if not (cid and sec):
        return []
    res = []
    for kind in ("blog", "cafearticle"):
        try:
            d = get(f"https://openapi.naver.com/v1/search/{kind}.json?query={urllib.parse.quote(q)}&display={n}&sort=date",
                    {"X-Naver-Client-Id": cid, "X-Naver-Client-Secret": sec})
        except Exception as e:
            print("naver 실패", q, kind, e, file=sys.stderr)
            continue
        for it in d.get("items", []):
            res.append({"src": "블로그" if kind == "blog" else "카페", "title": re.sub("<[^>]+>", "", it["title"]),
                        "link": it["link"], "date": it.get("postdate", "")})
    res.sort(key=lambda x: x["date"], reverse=True)
    return res[:n]


def seoul():
    key = os.environ.get("SEOUL_KEY")
    if not key:
        return {}
    out = {}
    for a in SEOUL_AREAS:
        try:
            d = get(f"http://openapi.seoul.go.kr:8088/{key}/json/citydata_ppltn/1/5/{urllib.parse.quote(a)}")
            row = (d.get("SeoulRtd.citydata_ppltn") or [{}])[0]
            out[a] = {"lvl": row.get("AREA_CONGEST_LVL"), "msg": row.get("AREA_CONGEST_MSG"),
                      "min": row.get("AREA_PPLTN_MIN"), "max": row.get("AREA_PPLTN_MAX"), "at": row.get("PPLTN_TIME")}
        except Exception as e:
            print("seoul 실패", a, e, file=sys.stderr)
    return out


def main():
    data = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "places": []}
    pk = parks()
    for p in PARKS:
        item = {"key": p["key"], "type": "park", "name": p["name"], "aliases": p["aliases"], "tag": p["tag"]}
        try:
            item["weather"] = weather(p["lat"], p["lon"])
        except Exception as e:
            print("weather 실패", p["key"], e, file=sys.stderr)
        if p["key"] in pk:
            item.update(pk[p["key"]])
        item["posts"] = naver(p["name"])
        data["places"].append(item)
    for key, name, lat, lon, al in CITIES:
        item = {"key": key, "type": "city", "name": name, "aliases": al, "tag": name}
        try:
            item["weather"] = weather(lat, lon)
        except Exception as e:
            print("weather 실패", key, e, file=sys.stderr)
        data["places"].append(item)
    for a, v in seoul().items():
        data["places"].append({"key": "seoul-" + a, "type": "area", "name": a, "aliases": [a.replace(" 관광특구", "")],
                               "tag": a.replace(" 관광특구", ""), "crowd": v})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("ok", len(data["places"]), "places")


if __name__ == "__main__":
    main()
