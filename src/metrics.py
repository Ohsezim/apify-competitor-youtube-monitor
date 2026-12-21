"""Pure analytics layer: no Apify imports, so it can be tested offline.

Input: raw video items as returned by the `streamers/youtube-scraper` Actor.
Output: enriched per-video rows + per-channel benchmark summary.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from statistics import median
from typing import Any, Iterable

SHORT_FORM_MAX_SECONDS = 180  # YouTube Shorts can be up to 3 minutes
OUTLIER_MULTIPLIER = 2.0      # video views >= 2x channel median -> outlier


def _to_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return int(value)
    s = str(value).strip().replace(",", "").replace(" ", "")
    if not s:
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def parse_duration(value: Any) -> int | None:
    """'01:02:03' / '12:34' / '45' / 45 -> seconds."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return int(value)
    parts = str(value).strip().split(":")
    try:
        nums = [int(p) for p in parts]
    except ValueError:
        return None
    seconds = 0
    for n in nums:
        seconds = seconds * 60 + n
    return seconds


def parse_date(value: Any) -> datetime | None:
    if not value:
        return None
    s = str(value).strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


@dataclass
class VideoRow:
    channel_name: str
    channel_url: str | None
    subscribers: int | None
    title: str
    url: str | None
    published_at: str | None
    age_days: float | None
    duration_sec: int | None
    format: str            # "short_form" | "long_form" | "unknown"
    views: int | None
    likes: int | None
    comments: int | None
    engagement_rate: float | None   # (likes + comments) / views
    views_per_day: float | None
    views_vs_channel_median: float | None = None
    is_outlier: bool = False
    is_own_channel: bool = False


def enrich_video(item: dict, now: datetime, own_channel_urls: set[str] = frozenset()) -> VideoRow | None:
    """Turn one raw scraper item into a VideoRow. Returns None for error/empty items."""
    if item.get("error") or not item.get("title"):
        return None

    views = _to_int(item.get("viewCount"))
    likes = _to_int(item.get("likes"))
    comments = _to_int(item.get("commentsCount"))
    duration = parse_duration(item.get("duration"))
    published = parse_date(item.get("date"))

    age_days = None
    views_per_day = None
    if published:
        age_days = max((now - published).total_seconds() / 86400, 1 / 24)  # floor at 1 hour
        if views is not None:
            views_per_day = round(views / max(age_days, 1.0), 1)
        age_days = round(age_days, 1)

    er = None
    if views:  # None or 0 -> undefined
        er = round(((likes or 0) + (comments or 0)) / views, 4)

    if duration is None:
        fmt = "unknown"
    elif duration <= SHORT_FORM_MAX_SECONDS:
        fmt = "short_form"
    else:
        fmt = "long_form"

    channel_url = item.get("channelUrl")
    return VideoRow(
        channel_name=item.get("channelName") or "unknown",
        channel_url=channel_url,
        subscribers=_to_int(item.get("numberOfSubscribers")),
        title=item["title"],
        url=item.get("url"),
        published_at=published.isoformat() if published else None,
        age_days=age_days,
        duration_sec=duration,
        format=fmt,
        views=views,
        likes=likes,
        comments=comments,
        engagement_rate=er,
        views_per_day=views_per_day,
        is_own_channel=_is_own(channel_url, item.get("channelName"), own_channel_urls),
    )


def _squash(text: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def _is_own(channel_url: str | None, channel_name: str | None, own: set[str]) -> bool:
    """Own channel may be given as URL, @handle URL or name. The scraper returns
    /channel/UC... URLs, so an @handle is matched against the channel name too."""
    if not own:
        return False
    if channel_url and normalize_url(channel_url) in own:
        return True
    name = _squash(channel_name)
    for o in own:
        key = _squash(o.split("@", 1)[1].split("/")[0]) if "@" in o else _squash(o)
        if key and name and (name == key or name.startswith(key)):
            return True
    return False


def normalize_url(url: str | None) -> str:
    return (url or "").strip().lower().rstrip("/").replace("://youtube.com", "://www.youtube.com")


def _med(values: Iterable[float | int | None]) -> float | None:
    vals = [v for v in values if v is not None]
    return round(median(vals), 4) if vals else None


def summarize_channels(rows: list[VideoRow], window_days: int | None) -> list[dict]:
    """Per-channel benchmark. Also marks outliers on the rows in place."""
    by_channel: dict[str, list[VideoRow]] = {}
    for r in rows:
        by_channel.setdefault(r.channel_name, []).append(r)

    summaries = []
    for name, vids in by_channel.items():
        med_views = _med(r.views for r in vids)
        for r in vids:
            if med_views and r.views is not None:
                r.views_vs_channel_median = round(r.views / med_views, 2)
                r.is_outlier = r.views >= OUTLIER_MULTIPLIER * med_views

        dates = sorted(r.published_at for r in vids if r.published_at)
        if window_days:
            span_days = window_days
        elif len(dates) >= 2:
            span_days = max((parse_date(dates[-1]) - parse_date(dates[0])).days, 1)
        else:
            span_days = None
        uploads_per_week = round(len(vids) / span_days * 7, 2) if span_days else None

        subs = next((r.subscribers for r in vids if r.subscribers), None)
        top = max((r for r in vids if r.views is not None), key=lambda r: r.views, default=None)
        known_fmt = [r for r in vids if r.format != "unknown"]
        short_share = (
            round(sum(r.format == "short_form" for r in known_fmt) / len(known_fmt), 2) if known_fmt else None
        )

        summaries.append({
            "channel_name": name,
            "channel_url": vids[0].channel_url,
            "is_own_channel": any(r.is_own_channel for r in vids),
            "subscribers": subs,
            "videos_analyzed": len(vids),
            "uploads_per_week": uploads_per_week,
            "median_views": med_views,
            "median_engagement_rate": _med(r.engagement_rate for r in vids),
            "median_views_per_day": _med(r.views_per_day for r in vids),
            "views_to_subscribers": round(med_views / subs, 3) if med_views and subs else None,
            "short_form_share": short_share,
            "outlier_videos": sum(r.is_outlier for r in vids),
            "top_video": {"title": top.title, "url": top.url, "views": top.views} if top else None,
        })

    summaries.sort(key=lambda s: s["median_views"] or 0, reverse=True)
    return summaries


def analyze(items: list[dict], now: datetime | None = None, window_days: int | None = None,
            own_channel_urls: Iterable[str] = ()) -> tuple[list[dict], list[dict]]:
    """Full pipeline: raw items -> (video rows as dicts, channel summaries)."""
    now = now or datetime.now(timezone.utc)
    # Own channel can be given as a URL or as the exact channel name.
    own = {normalize_url(u) for u in own_channel_urls} | {u.strip().lower() for u in own_channel_urls}
    rows = [r for r in (enrich_video(i, now, own) for i in items) if r is not None]
    summaries = summarize_channels(rows, window_days)
    rows.sort(key=lambda r: (r.channel_name, -(r.views or 0)))
    return [asdict(r) for r in rows], summaries
