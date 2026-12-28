import os, json, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
KEY = os.environ["FOOTBALL_API_KEY"]

today = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%d")
req = urllib.request.Request(
    f"https://v3.football.api-sports.io/fixtures?date={today}&timezone=Africa/Nairobi",
    headers={"x-apisports-key": KEY}
)
with urllib.request.urlopen(req, timeout=30) as r:
    data = json.loads(r.read())

msg = f"TEST {today}\nResults: {data.get('results')}\nErrors: {data.get('errors')}\nPaging: {data.get('paging')}"
print(msg)
body = urllib.parse.urlencode({"chat_id": CHAT, "text": msg}).encode()
urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=body, timeout=30)
