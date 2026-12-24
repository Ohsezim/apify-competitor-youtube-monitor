# Insights: LinkedIn-automation tools on YouTube

**Data:** run `MlxvdQYfOmCwJW5db` of `apify-competitor-youtube-monitor`, 21 Dec 2026. 5 channels (Linked Helper, Waalaxy, Expandi, Dux-Soup, Skylead), latest 20 regular videos per channel, 99 videos. Shorts excluded (`maxShortsPerChannel: 0`).

## So what (TL;DR)

Generic and top-of-funnel education gets the views in this category. Product and AI content mostly doesn't. Every competitor shifted to AI/MCP videos in the last six months, and those videos underperform on every channel. Linked Helper is the only channel whose best videos carry its positioning message, which is safety. The open slot is safety-tested comparison content. Only one video in the dataset, Linked Helper's own, has tried it so far.

## Read this first: the channels are not directly comparable

"Latest 20 videos" covers very different time windows:

| Channel | Age of videos, median (min–max), days | Videos ≤180 days old |
|---|---|---|
| Dux-Soup | 102 (19–173) | 20 |
| Skylead | 39 (14–1,775) | 13 |
| Expandi | 260 (13–438) | 9 |
| Linked Helper | 366 (6–544) | 5 |
| Waalaxy | 550 (35–691) | 4 |

Older videos have had more time to collect views, so a raw median of views favours Waalaxy and Linked Helper. For comparisons between channels, the insights below use views per day and each video's views relative to its own channel's median.

## 1. Linked Helper and Waalaxy win on recent reach, though they publish the least

Median views per day for videos up to 180 days old: Linked Helper 9.0 (n=5), Waalaxy 6.3 (n=4), Expandi 1.1 (n=9), Dux-Soup 1.05 (n=20), Skylead 0.8 (n=13).

Dux-Soup publishes the most (0.9 videos per week) and gets the lowest median engagement after Skylead (0.6%). More videos does not mean more reach. The two leaders publish less but stay on topics that buyers search for.

*Caveat: n=4–5 for the two leaders.*

## 2. The AI/MCP wave isn't landing with viewers

14 videos across all five channels are about AI agents, MCP or ChatGPT/Claude integrations. Their median is 0.46× their channel's median, and none of them is a breakout (≥2× the median). At Expandi, 4 such videos average 0.40×.

Every vendor is announcing the same feature at the same moment. To a buyer, "your AI can now run X" sounds the same from all five.

## 3. Expandi dropped the format that worked

Expandi's biggest videos are top-of-funnel strategy pieces: "12 B2B Lead Gen Strategies for 2026" (12,794 views, 37.5× median), "The Best LinkedIn Outreach Strategy for 2026" (19.2×), a profile-optimisation guide (15.8×), and a cold-outreach strategy video (10.8×). All of them are 250–440 days old.

Since then the channel has published MCP clips and hour-long GTM Society fireside chats. The four firesides average 0.12× median. That leaves a gap in strategy education that Expandi used to fill.

## 4. The biggest numbers in the category come from off-topic videos

The six "generic LinkedIn how-to" videos have a median of 82.7× their channel median, and 5 of the 6 are breakouts:
- Skylead, "7 Ways To Get LinkedIn Premium Free": 63,317 views, about 4.3 years old.
- Waalaxy, "How to use Google Adsense?": 23,330 views. This is Waalaxy's top video and has nothing to do with prospecting.

These videos inflate the channel totals without bringing in buyers. Skylead's channel-level numbers are mostly this kind of old traffic: its recent videos get 11–84 views.

**Takeaway for benchmarking:** judge a channel by its on-topic content, not its top video.

## 5. Linked Helper is the only brand whose best videos carry its positioning

Four of Linked Helper's safety-themed videos score 1.49–6.63× the channel median, and its top video, "The Safe & Smart Way to Scale Your LinkedIn" (4,903 views), is one of them. Linked Helper also has the highest median engagement rate of the five channels (2.8%).

Competitors' best videos don't sell their own product: Expandi's are strategy pieces, Waalaxy's and Skylead's are generic how-tos. Linked Helper's do sell the product, because safety is a real buyer fear in this category: LinkedIn restricts accounts that use automation.

## 6. Comparison content: few videos, strong early signals

- Linked Helper, "Best LinkedIn Automation Tools in 2027: 8 Tested for Account Safety": 14.9% engagement after 14 days, more than five times the channel median of 2.8%.
- Skylead: two "X vs Y" videos reached 1.27–1.91× channel median within 2–3 weeks. That is the best recent performance on that channel.

These are three videos in total, so this is a signal, not a proof. But it fits the buying stage: people who search "X vs Y" or "best tools" are already choosing a tool.

## 7. The open slot, and who is closest to it

The formats that work point to one combination: **strategy education (insight 3) plus proof of safety (insight 5), in comparison form (insight 6)**. Only one video in the dataset does this: Linked Helper's "8 Tested for Account Safety", 14 days old. Its engagement is strong (14.9%), but its reach so far is weak (0.52× channel median). So the slot is open, and Linked Helper has made a single, unproven attempt at it. No competitor is close: Expandi has left strategy education behind, Waalaxy rarely publishes, and Skylead's comparisons don't tie back to safety.

*The open question is whether one video's engagement turns into reach. Re-run the monitor in 30 days to check.*

## Limits

- 20 videos per channel, one run, Shorts excluded. These are directions, not conclusions.
- Views per day = lifetime views ÷ age. It still favours videos that went viral early.
- Topic labels come from keyword rules on titles. They were not watched or hand-coded.
- The Actor's `is_own_channel` flag was `false` for all channels, even though `ownChannel` was set to Linked Helper. The channel-handle matching needs a fix.
