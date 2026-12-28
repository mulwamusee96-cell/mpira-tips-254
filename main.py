import os, json, math, urllib.request, urllib.parse
from collections import Counter
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
KEY = os.environ["FOOTBALL_API_KEY"]

def api(path):
    req = urllib.request.Request("https://v3.football.api-sports.io/" + path, headers={"x-apisports-key": KEY})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    print(path, "results:", data.get("results"), "errors:", data.get("errors"))
    return data.get("response", [])

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT, "text": text}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data, timeout=30)

def num(v):
    try:
        return float(v)
    except:
        return 1.2

def avg(team, kind, side):
    try:
        return num(team["league"]["goals"][kind]["average"][side])
    except:
        return 1.2

def poisson(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

today = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%d")
fixtures = api(f"fixtures?date={today}&timezone=Africa/Nairobi")
if not fixtures:
    print("Za leo hakuna, nachukua next=100")
    fixtures = api("fixtures?next=100&timezone=Africa/Nairobi")

bad = ["U17", "U18", "U19", "U20", "U21", "U23", "Women", "Reserve", "Youth"]
fixtures = [f for f in fixtures if f["fixture"]["status"]["short"] in ("NS", "TBD") and not any(b in f["league"]["name"] for b in bad)]
print("Fixtures baada ya filter:", len(fixtures))

counts = Counter(f["league"]["id"] for f in fixtures)
top9 = [league_id for league_id, _ in counts.most_common(9)]
names = {f["league"]["id"]: f["league"]["name"] for f in fixtures}
print("Leagues 9 za leo:", [names[x] for x in top9])

GROUPS = {"OVER 1.5": (top9[0:3], 3), "UNDER 3.5": (top9[3:6], 2), "GG": (top9[6:9], 1)}
fixtures = [f for f in fixtures if f["league"]["id"] in top9]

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
            text = f"⚽ {home} vs {away}\n🏆 {f['league']['name']} - {f['league']['country']} | 📅 {f['fixture']['date'][:10]} 🕐 {f['fixture']['date'][11:16]}\n✅ {name} ({conf}%)\n📊 Expected goals: {xh:.1f} - {xa:.1f}"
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
    sections.append(f"🔥 {name} ({len(picks)}/{need})\n" + ("\n\n".join(picks) if picks else "Hakuna mechi."))

league_list = ", ".join(names[x] for x in top9)
msg = f"🔥 MPIRA TIPS 254 - {today}\nLeagues 9: {league_list}\n\n" + "\n\n".join(sections)
send(msg)
print(msg)
