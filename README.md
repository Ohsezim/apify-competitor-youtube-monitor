# Competitor YouTube Content Monitor (Apify Actor)

An Apify Actor that benchmarks competitors' YouTube channels and answers the questions a growth or product marketer actually asks:

- Who gets the most views per video, and who gets the most **engagement**?
- How often does each competitor publish, and how much of it is **short-form**?
- Which competitor videos **broke out** (≥2× that channel's median views) and are worth studying?
- Where does **my own channel** stand against them?

It doesn't re-implement scraping. It calls the
[`streamers/youtube-scraper`](https://apify.com/streamers/youtube-scraper) Actor from the Apify Store and adds the analytics layer on top.

![Sample report](docs/report-sample.png)
*Report built from synthetic sample data (`python demo.py`). A real run's report goes here: see [Results](#results).*

## How it works

```
Input (channel URLs, own channel, limits)
        │
        ▼
Actor.call("streamers/youtube-scraper")      ← raw videos: views, likes, comments, date, duration
        │
        ▼
src/metrics.py  (pure Python, unit-tested)    ← enrich each video, benchmark each channel
        │
        ├─► Dataset          one row per video (table view, export to CSV/JSON/Excel)
        ├─► KVS: SUMMARY     per-channel benchmark as JSON (for a dashboard or Sheets)
        └─► KVS: REPORT      self-contained HTML report (the screenshot above)
```

## Metrics

| Metric | Definition | Why it matters |
|---|---|---|
| Median views | Median of views across analysed videos | The median isn't skewed by a single viral hit, which an average would be |
| Engagement rate (ER) | (likes + comments) / views | Content resonance, comparable across channel sizes |
| Views / subscribers | Median views / subscribers | How well a channel reaches its own audience |
| Uploads per week | Videos in window / window length | Content cadence and investment |
| Short-form share | Share of videos ≤ 3 min | Format strategy (Shorts vs long-form) |
| Views per day | Views / video age in days | Lets new and old videos be compared fairly |
| Breakout video | Views ≥ 2× the channel's median | Topics and formats worth studying |

## Input

| Field | Default | Notes |
|---|---|---|
| `channelUrls` | (required) | e.g. `https://www.youtube.com/@Revolut` |
| `ownChannel` | — | Your channel URL or exact name; highlighted in the report |
| `maxVideosPerChannel` | 20 | Hard-capped at 200 to protect credits |
| `maxShortsPerChannel` | 0 | Set > 0 to include Shorts |
| `daysBack` | — | Only videos from the last N days; uploads/week is computed over this window |

## Run it

**On Apify (no local setup):** Apify Console → Actors → Develop new → link this GitHub repository → Build → Start.

**With the Apify CLI:**
```bash
npm i -g apify-cli
apify login
apify push        # builds the Actor on the platform
```

**Offline demo and tests (no account needed):**
```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest          # 10 tests on the metrics, report and scraper input
python demo.py            # builds report.html from synthetic sample data
python demo.py my_dataset.json   # or from a dataset exported from a real run
```

## Cost

A run of 5 channels × 20 videos = 100 videos. At the scraper's Free-plan price listed in December 2026 ($0.004 per video) that is about $0.40, plus a little compute for this Actor, well inside Apify's $5 monthly free credits. Prices change, so check the scraper's Store page before large runs.

## Limitations (known, deliberate)

- "Short-form" is inferred from duration (≤ 3 min), not from YouTube's Shorts flag.
- When `daysBack` is set and a channel posted more than `maxVideosPerChannel` videos in that window, uploads/week is a lower bound.
- Breakout detection compares raw views, so in long windows older videos have had more time to accumulate. Views per day is in the dataset for a fairer per-video comparison.
- Likes can be hidden by creators; those videos then understate ER.

## Next steps

- Schedule it weekly on Apify and append SUMMARY to a Google Sheet to track trends over time
- Add TikTok / Instagram via their Store scrapers behind the same metrics layer
- Topic clustering of breakout titles to surface *what* competitors win on, not just *which* videos

## Results

<!-- After the first real run: add the report screenshot, the channels you compared, and 2–3 findings. -->

## Project structure

```
.actor/            Actor config, input schema, dataset view
src/main.py        Apify orchestration (input → scraper → outputs)
src/metrics.py     Analytics, no Apify dependency
src/report.py      HTML report
tests/             Unit tests + synthetic fixture generator
demo.py            Offline report from a JSON file
```
