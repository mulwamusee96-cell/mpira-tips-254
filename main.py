import os, json, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
KEY = os.environ["FOOTBALL_API_KEY"]

TOP_LEAGUES = [39,40,140,135,78,61,2,3,848,88,94,144,203,179,106,119,197,207,235,253,71,128,262,307,98,292,188,169,17,12,20,6,5,4,1]

def api(path):
    req = urllib.request.Request(
        "https://v3.football.api-sports.io/" + path,
        headers={"x-apisports-key": KEY}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read()).get("response", [])

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT, "text": text}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data, timeout=30)

def pct(v):
    try:
        return int(str(v).replace("%", ""))
    except:
        return 0

today = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%d")
fixtures = api(f"fixtures?date={today}&timezone=Africa/Nairobi")
fixtures = [f for f in fixtures if f["fixture"]["status"]["short"] == "NS"]
fixtures.sort(key=lambda f: TOP_LEAGUES.index(f["league"]["id"]) if f["league"]["id"] in TOP_LEAGUES else 999)
fixtures = fixtures[:50]
print("Fixtures:", len(fixtures))

results = []
for f in fixtures:
    fid = f["fixture"]["id"]
    try:
        data = api(f"predictions?fixture={fid}")
    except Exception as e:
        print(fid, e)
        continue
    if not data:
        continue
    p = data[0]["predictions"]
    home, away = f["teams"]["home"]["name"], f["teams"]["away"]["name"]
    ph, pd, pa = pct(p["percent"]["home"]), pct(p["percent"]["draw"]), pct(p["percent"]["away"])
    best = max(ph, pd, pa)
    tip = home + " Win" if best == ph else away + " Win" if best == pa else "Draw"
    text = f"⚽ {home} vs {away}\n🏆 {f['league']['name']} - {f['league']['country']} | 🕐 {f['fixture']['date'][11:16]}\n✅ Tip: {tip} ({best}%)\n📊 Home {ph}% | Draw {pd}% | Away {pa}%\n💡 {p.get('advice','')}"
    results.append((best, text))

results.sort(key=lambda x: x[0], reverse=True)
picks = [x for x in results if x[0] >= 55]

if picks:
    msg = f"🔥 MPIRA TIPS 254 - {today}\nUchambuzi wa kweli, confidence 55%+\n\n" + "\n\n".join(x[1] for x in picks[:8])
elif results:
    msg = f"⚽ MPIRA TIPS 254 - {today}\n\nHakuna tip rasmi ya 55%+ leo.\nHizi ndio 3 zilizo karibu zaidi, cheza kwa tahadhari:\n\n" + "\n\n".join(x[1] for x in results[:3])
else:
    msg = f"⚽ MPIRA TIPS 254 - {today}\n\nHakuna mechi zilizopatikana leo."

send(msg)
print(msg)
