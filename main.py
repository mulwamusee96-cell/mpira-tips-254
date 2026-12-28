import os, json, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
KEY = os.environ["FOOTBALL_API_KEY"]

def api(path):
    req = urllib.request.Request(
        "https://v3.football.api-sports.io/" + path,
        headers={"x-apisports-key": KEY}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read()).get("response", [])

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT, "text": text}).encode()
    urllib.request.urlopen(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data=data, timeout=30
    )

def pct(v):
    try:
        return int(str(v).replace("%", ""))
    except:
        return 0

today = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%d")
fixtures = api(f"fixtures?date={today}&timezone=Africa/Nairobi")
fixtures = [f for f in fixtures if f["fixture"]["status"]["short"] == "NS"][:30]

picks = []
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
    home = f["teams"]["home"]["name"]
    away = f["teams"]["away"]["name"]
    league = f["league"]["name"]
    time = f["fixture"]["date"][11:16]
    ph, pd, pa = pct(p["percent"]["home"]), pct(p["percent"]["draw"]), pct(p["percent"]["away"])
    best = max(ph, pd, pa)
    if best < 55:
        continue
    tip = home + " Win" if best == ph else away + " Win" if best == pa else "Draw"
    picks.append((best, f"⚽ {home} vs {away}\n🏆 {league} | 🕐 {time}\n✅ Tip: {tip} ({best}%)\n📊 Home {ph}% | Draw {pd}% | Away {pa}%\n💡 {p.get('advice','')}"))

picks.sort(reverse=True)
if picks:
    msg = f"🔥 MPIRA TIPS 254 - {today}\nUchambuzi wa kweli, sio kubahatisha odds\n\n"
    msg += "\n\n".join(x[1] for x in picks[:8])
else:
    msg = f"⚽ MPIRA TIPS 254 - {today}\n\nHakuna mechi yenye confidence 55%+ leo. Hakuna kulazimisha tip."

send(msg)
print(msg)
