"""Apify Actor entry point.

Flow: input -> call streamers/youtube-scraper -> enrich + benchmark -> dataset + SUMMARY + REPORT.
"""

from __future__ import annotations

from datetime import datetime, timezone

from apify import Actor

from .metrics import analyze
from .report import render_html

SCRAPER_ACTOR_ID = "streamers/youtube-scraper"
MAX_VIDEOS_HARD_CAP = 200  # protects free-plan credits from a typo in the input


def build_scraper_input(channel_urls: list[str], max_videos: int, max_shorts: int, days_back: int | None) -> dict:
    run_input = {
        "startUrls": [{"url": u} for u in channel_urls],
        "maxResults": max_videos,
        "maxResultsShorts": max_shorts,
        "maxResultStreams": 0,
    }
    if days_back:
        run_input["oldestPostDate"] = f"{days_back} days"
    else:
        run_input["sortVideosBy"] = "NEWEST"
    return run_input


def _url(entry) -> str | None:
    # Input editor "requestListSources" gives [{"url": ...}], plain arrays give strings.
    if isinstance(entry, dict):
        return entry.get("url")
    return entry


async def main() -> None:
    async with Actor:
        actor_input = await Actor.get_input() or {}

        channel_urls = [u for u in (_url(e) for e in actor_input.get("channelUrls", [])) if u]
        own_channel = (actor_input.get("ownChannel") or "").strip()
        if own_channel.startswith("http") and own_channel not in channel_urls:
            channel_urls.append(own_channel)
        if not channel_urls:
            await Actor.fail(status_message="Add at least one YouTube channel URL in 'channelUrls'.")
            return

        max_videos = min(int(actor_input.get("maxVideosPerChannel", 20)), MAX_VIDEOS_HARD_CAP)
        max_shorts = min(int(actor_input.get("maxShortsPerChannel", 0)), MAX_VIDEOS_HARD_CAP)
        days_back = actor_input.get("daysBack") or None

        scraper_input = build_scraper_input(channel_urls, max_videos, max_shorts, days_back)
        Actor.log.info(f"Calling {SCRAPER_ACTOR_ID} for {len(channel_urls)} channels "
                       f"(≤{max_videos} videos, ≤{max_shorts} shorts each)")
        await Actor.set_status_message(f"Scraping {len(channel_urls)} channels…")

        run = await Actor.call(SCRAPER_ACTOR_ID, run_input=scraper_input)
        if run is None:
            await Actor.fail(status_message=f"{SCRAPER_ACTOR_ID} run did not start.")
            return
        status = getattr(run, "status", None)
        if status is not None and str(getattr(status, "value", status)) != "SUCCEEDED":
            await Actor.fail(status_message=f"{SCRAPER_ACTOR_ID} finished with status {status}.")
            return

        dataset_id = getattr(run, "default_dataset_id", None) or run["defaultDatasetId"]
        source = await Actor.open_dataset(id=dataset_id, force_cloud=True)
        items = [item async for item in source.iterate_items()]
        Actor.log.info(f"Got {len(items)} raw items from the scraper")

        await Actor.set_status_message("Calculating benchmarks…")
        now = datetime.now(timezone.utc)
        rows, summaries = analyze(items, now=now, window_days=days_back,
                                  own_channel_urls=[own_channel] if own_channel else [])
        if not rows:
            await Actor.fail(status_message="Scraper returned no usable videos. Check the channel URLs.")
            return

        await Actor.push_data(rows)
        await Actor.set_value("SUMMARY", {
            "generated_at": now.isoformat(),
            "window_days": days_back,
            "channels": summaries,
        })
        window = f"last {days_back} days" if days_back else f"latest {max_videos} videos per channel"
        html = render_html(summaries, rows, {
            "subtitle": f"{len(summaries)} channels · {len(rows)} videos · {window} · "
                        f"generated {now:%Y-%m-%d %H:%M} UTC",
        })
        await Actor.set_value("REPORT", html, content_type="text/html")

        await Actor.set_status_message(
            f"Done: {len(rows)} videos from {len(summaries)} channels. Open REPORT in the key-value store."
        )
