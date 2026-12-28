import os, json, urllib.request, urllib.parse

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
API_KEY = os.environ["ODDS_API_KEY"]

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data)

url = "https://api.the-odds-api.com/v4/sports/soccer_epl/odds/?" + urllib.parse.urlencode({
    "apiKey": API_KEY, "regions": "eu", "markets": "h2h", "oddsFormat": "decimal"
})

with urllib.request.urlopen(url) as r:
    games = json.loads(r.read())

lines = ["⚽ MPIRA TIPS 254 - EPL ODDS", ""]
for g in games[:5]:
    lines.append(f"{g['home_team']} vs {g['away_team']}")
    try:
        outcomes = g["bookmakers"][0]["markets"][0]["outcomes"]
        for o in outcomes:
            lines.append(f"{o['name']}: {o['price']}")
    except Exception:
        lines.append("Odds bado hazijatoka")
    lines.append("")

send("\n".join(lines))
print("Sent")
