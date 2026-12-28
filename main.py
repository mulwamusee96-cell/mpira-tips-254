import os, json, urllib.request, urllib.parse

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
API_KEY = os.environ["ODDS_API_KEY"]

PICKS = [
    ("OVER 1.5", 3, "totals", "Over", 1.5, [
        ("Bundesliga", "soccer_germany_bundesliga"),
        ("Eredivisie", "soccer_netherlands_eredivisie"),
        ("Eliteserien", "soccer_norway_eliteserien"),
    ]),
    ("UNDER 3.5", 2, "totals", "Under", 3.5, [
        ("Serie B", "soccer_italy_serie_b"),
        ("La Liga 2", "soccer_spain_segunda_division"),
        ("Ligue 2", "soccer_france_ligue_two"),
    ]),
    ("GG", 2, "btts", "Yes", None, [
        ("Belgian Pro League", "soccer_belgium_first_div"),
        ("Super Lig", "soccer_turkey_super_league"),
        ("Championship", "soccer_efl_champ"),
    ]),
]

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data)

def get_games(sport, market):
    q = urllib.parse.urlencode({"apiKey": API_KEY, "regions": "eu", "markets": market, "oddsFormat": "decimal"})
    url = f"https://api.the-odds-api.com/v4/sports/{sport}/odds/?{q}"
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.loads(r.read())
    except Exception as e:
        print(sport, e)
        return []

lines = ["⚽ MPIRA TIPS 254 ⚽", "🎯 Slip ya leo: 3x Over 1.5 | 2x Under 3.5 | 2x GG", ""]
total_odds = 1.0
found = 0

for label, need, market, outcome_name, point, leagues in PICKS:
    candidates = []
    for league_name, sport in leagues:
        for g in get_games(sport, market):
            prices = []
            for book in g.get("bookmakers", []):
                for m in book.get("markets", []):
                    if m.get("key") != market:
                        continue
                    for o in m.get("outcomes", []):
                        if o.get("name") == outcome_name and (point is None or o.get("point") == point):
                            prices.append(o["price"])
            if prices:
                price = sorted(prices)[len(prices)//2]
                candidates.append((price, league_name, g))
    if label == "GG":
        candidates = [c for c in candidates if 1.45 <= c[0] <= 1.95]
    elif label == "OVER 1.5":
        candidates = [c for c in candidates if 1.15 <= c[0] <= 1.55]
    else:
        candidates = [c for c in candidates if 1.10 <= c[0] <= 1.50]
    candidates.sort(key=lambda x: x[0])
    chosen = candidates[:need]
    lines.append(f"📌 {label} ({len(chosen)}/{need})")
    if not chosen:
        lines.append("Hakuna mechi imequalify leo kwa leagues hizi.")
    for price, league_name, g in chosen:
        found += 1
        total_odds *= price
        lines.append(f"{g['home_team']} vs {g['away_team']}")
        lines.append(f"🏆 {league_name} | 👉 {label} | Odd: {price:.2f}")
    lines.append("")

if found:
    lines.append(f"💰 Total odds: {total_odds:.2f} ({found} teams)")
else:
    lines.append("Leo hakuna slip, mechi za leagues zetu 9 hazijapatikana.")
lines.append("Bet responsibly. 18+")

send("\n".join(lines))
print("Sent", found)
