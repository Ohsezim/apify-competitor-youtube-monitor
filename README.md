# Competitor YouTube Content Monitor (Apify Actor)

## So what

**Linked Helper is the only brand in its category whose best-performing YouTube videos carry its own positioning.** Four of its safety-themed videos reach 1.5–6.6× the channel median, and its top video is about safety. It also has the highest median engagement of the five channels (2.8%). Competitors' top videos sell something else: Expandi's are lead-gen strategy pieces, and Waalaxy's and Skylead's are generic LinkedIn how-tos (Waalaxy's #1 video is a Google AdSense tutorial).

Meanwhile, every competitor moved to AI/MCP content in the last six months. 14 such videos average 0.46× their channel's median, with zero breakouts.

**Recommendation:** lead with "scale outreach without risking your account", and build a series of safety-tested tool comparisons, a slot no competitor holds yet.

| | |
|---|---|
| Market | LinkedIn automation for B2B outreach (US/EU) |
| Channels | Linked Helper, Waalaxy, Expandi, Dux-Soup, Skylead |
| Data | 99 videos, latest 20 per channel, run of 21 Dec 2026 |
| My role | Built the Actor, analysed the output, wrote the battlecard and messaging |

- [Insights](docs/insights.md): 7 findings, each with its number and caveats
- [Battlecard](docs/battlecard.md): Linked Helper vs Waalaxy and Expandi, with objection handling
- [Messaging recommendation](docs/messaging-recommendation.md): what to publish next and how to measure it

*Directional: one run, 20 videos per channel, Shorts excluded. Channels are compared by views per day and by views relative to each channel's own median, because the "latest 20 videos" cover very different time spans.*

![Battlecard preview](docs/battlecard.png)

## The Actor

An Apify Actor that benchmarks competitors' YouTube channels and answers the questions a growth or product marketer actually asks:

- Who gets the most views per video, and who gets the most **engagement**?
- How often does each competitor publish, and how much of it is **short-form**?
- Which competitor videos **broke out** (≥2× that channel's median views) and are worth studying?
- Where does **my own channel** stand against them?

It doesn't re-implement scraping. It calls the
[`streamers/youtube-scraper`](https://apify.com/streamers/youtube-scraper) Actor from the Apify Store and adds the analytics layer on top.

![Real report: LinkedIn automation tools](docs/report-real-benchmark.png)
*First real run, 21 Dec 2026: 5 LinkedIn-automation tools, 99 videos. Findings in [Results](#results).*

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

**First run (21 Dec 2026).** Niche: LinkedIn automation tools, a market I worked in. Channels: Waalaxy, Linked Helper, Expandi, Dux-Soup, Skylead; latest 20 regular videos each (99 total). The run took 5.5 minutes and cost under $0.50 of Apify's free credits.

| Channel | Subscribers | Median views | Median ER | Uploads / week |
|---|---|---|---|---|
| Waalaxy | 10,000 | 1,216 | 1.1% | 0.2 |
| Linked Helper | 8,090 | 740 | **2.8%** | 0.3 |
| Expandi | 3,300 | 341 | 1.7% | 0.3 |
| Dux-Soup | 5,000 | 84 | 0.6% | 0.9 |
| Skylead | 865 | 44 | 0.1% | 0.1 |

**What the data says** (raw run; the age-adjusted analysis is in [docs/insights.md](docs/insights.md))

1. **YouTube is an under-used channel in this category.** No one publishes more than about once a week, and median views are in the hundreds. A competitor that commits to video has little competition there.
2. **Search-intent topics beat product tutorials by an order of magnitude.** Expandi's "12 B2B Lead Gen Strategies for 2026" got 12.8k views against a channel median of 341 (37×). Skylead's "7 Ways to Get LinkedIn Premium Free" got 63k against a median of 44.
3. **Linked Helper has the most engaged audience** (2.8% median ER, 1.6–2.4× the next channels) but publishes about once a month. The audience is there; the output isn't.
4. **Posting more doesn't buy reach.** Dux-Soup posts 3–4× more often than anyone else and has the second-lowest median views.
5. **Reach is not the same as the right audience.** Waalaxy's most-viewed video is a Google AdSense tutorial, which brings views but probably not buyers of a LinkedIn tool.

**Caveats.** "Latest 20 videos" covers different time spans per channel (months for Dux-Soup, years for Skylead). Skylead's channel is 74% short-form, so its long-form median is not comparable and its breakout multiples are inflated by a very low median. Hidden likes would understate ER. With n = 20 per channel, treat these as directional signals, not statistics.

![Breakout videos](docs/report-real-breakouts.png)

<details><summary>Sample report on synthetic data (offline demo)</summary>

![Sample report](docs/report-sample.png)
</details>

## Project structure

```
.actor/            Actor config, input schema, dataset view
src/main.py        Apify orchestration (input → scraper → outputs)
src/metrics.py     Analytics, no Apify dependency
src/report.py      HTML report
tests/             Unit tests + synthetic fixture generator
demo.py            Offline report from a JSON file
```
