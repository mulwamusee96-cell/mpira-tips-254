import os, json, math, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
KEY = os.environ["FOOTBALL_API_KEY"]

# Leagues 9 tu, kila pick leagues 3 tofauti
GROUPS = {
    "OVER 1.5": ([78, 88, 103], 3),    # Bundesliga, Eredivisie, Eliteserien
    "UNDER 3.5": ([136, 141, 62], 2),  # Serie B, La Liga 2, Ligue 2
    "GG": ([144, 203, 40], 1),         # Belgian Pro League, Super Lig, Championship
}
ALL_LEAGUES = [x for leagues, _ in GROUPS.values() for x in leagues]

def api(path):
    req = urllib.request.Request("https://v3.football.api-sports.io/" + path, headers={"x-apisports-key": KEY})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read()).get("response", [])

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT, "text": text}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data, timeout=30)

def num(v, default=1.2):
    try:
        return float(v)
    except:
        return default

def avg(team, kind, side):
    try:
        return num(team["league"]["goals"][kind]["average"][side])
    except:
        return 1.2

def poisson(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

today = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%d")
fixtures = api(f"fixtures?date={today}&timezone=Africa/Nairobi")
fixtures = [f for f in fixtures if f["fixture"]["status"]["short"] == "NS" and f["league"]["id"] in ALL_LEAGUES]
print("Fixtures za leagues 9:", len(fixtures))

found = {name: [] for name in GROUPS}
for f in fixtures:
    try:
        data = api(f"predictions?fixture={f['fixture']['id']}")
    except Exception as e:
        print(e)
        continue
    if not data:
        continue
    teams = data[0]["teams"]
    xh = (avg(teams["home"], "for", "home") + avg(teams["away"], "against", "away")) / 2
    xa = (avg(teams["away"], "for", "away") + avg(teams["home"], "against", "home")) / 2
    total = xh + xa
    probs = {
        "OVER 1.5": 1 - poisson(0, total) - poisson(1, total),
        "UNDER 3.5": sum(poisson(k, total) for k in range(4)),
        "GG": (1 - math.exp(-xh)) * (1 - math.exp(-xa)),
    }
    home, away = f["teams"]["home"]["name"], f["teams"]["away"]["name"]
    for name, (leagues, _) in GROUPS.items():
        if f["league"]["id"] in leagues:
            conf = round(probs[name] * 100)
            text = f"⚽ {home} vs {away}\n🏆 {f['league']['name']} | 🕐 {f['fixture']['date'][11:16]}\n✅ {name} ({conf}%)\n📊 Expected goals: {xh:.1f} - {xa:.1f}"
            found[name].append((conf, f["fixture"]["id"], text))

used, sections = set(), []
for name, (_, need) in GROUPS.items():
    picks = []
    for conf, fid, text in sorted(found[name], reverse=True):
        if fid not in used:
            picks.append(text)
            used.add(fid)
        if len(picks) == need:
            break
    sections.append(f"🔥 {name} ({len(picks)}/{need})\n" + ("\n\n".join(picks) if picks else "Hakuna mechi leo kwa leagues hizi."))

msg = f"🔥 MPIRA TIPS 254 - {today}\nLeagues 9 tu: Over 1.5 x3 | Under 3.5 x2 | GG x1\n\n" + "\n\n".join(sections)
send(msg)
print(msg)
