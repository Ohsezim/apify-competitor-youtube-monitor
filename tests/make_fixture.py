"""Generates tests/fixtures/sample_items.json — SYNTHETIC data shaped like streamers/youtube-scraper output."""
import json, random
from datetime import datetime, timedelta, timezone
from pathlib import Path

random.seed(42)
NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
channels = [  # name, subs, median views, ER, uploads/week, short share
    ("Sample Neobank A", 410_000, 18_000, 0.031, 2.0, 0.5),
    ("Sample Neobank B", 150_000, 9_000, 0.048, 1.0, 0.2),
    ("Sample Fintech C", 60_000, 4_500, 0.022, 3.0, 0.7),
]
items = []
for name, subs, med, er, per_week, short_share in channels:
    for i in range(20):
        published = NOW - timedelta(days=i * 7 / per_week + random.random())
        views = int(med * random.lognormvariate(0, 0.6))
        if i == 3:
            views = med * 6  # a deliberate breakout
        short = random.random() < short_share
        dur = random.randint(20, 170) if short else random.randint(240, 1500)
        likes = int(views * er * 0.85)
        items.append({
            "title": f"{name} video {i + 1}",
            "id": f"{name[-1]}{i}",
            "url": f"https://www.youtube.com/watch?v={name[-1]}{i:03d}",
            "viewCount": views,
            "likes": likes,
            "commentsCount": int(views * er * 0.15),
            "date": published.isoformat().replace("+00:00", "Z"),
            "duration": f"{dur // 60:02d}:{dur % 60:02d}",
            "channelName": name,
            "channelUrl": f"https://www.youtube.com/@{name.replace(' ', '')}",
            "numberOfSubscribers": subs,
        })
items.append({"error": "Video unavailable", "url": "https://www.youtube.com/watch?v=x"})
Path(__file__).with_name("fixtures").joinpath("sample_items.json").write_text(json.dumps(items, indent=1))
print(len(items), "items")
