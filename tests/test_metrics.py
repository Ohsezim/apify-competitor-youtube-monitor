import json
from datetime import datetime, timezone
from pathlib import Path

from src.metrics import analyze, enrich_video, parse_duration, parse_date
from src.report import render_html
from src.main import build_scraper_input

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
ITEMS = json.loads((Path(__file__).parent / "fixtures" / "sample_items.json").read_text())


def test_parse_duration():
    assert parse_duration("01:02:03") == 3723
    assert parse_duration("12:34") == 754
    assert parse_duration(45) == 45
    assert parse_duration("live") is None


def test_parse_date_handles_z_suffix():
    assert parse_date("2026-12-01T10:00:00.000Z").tzinfo is not None
    assert parse_date("not a date") is None


def test_engagement_rate_and_format():
    row = enrich_video({"title": "t", "viewCount": 1000, "likes": 40, "commentsCount": 10,
                        "duration": "00:45", "date": "2026-12-10T12:00:00Z", "channelName": "X"}, NOW)
    assert row.engagement_rate == 0.05
    assert row.format == "short_form"
    assert row.views_per_day == 100.0


def test_zero_views_does_not_divide_by_zero():
    row = enrich_video({"title": "t", "viewCount": 0, "likes": 0, "channelName": "X"}, NOW)
    assert row.engagement_rate is None


def test_error_items_are_skipped():
    rows, _ = analyze(ITEMS, now=NOW)
    assert len(rows) == 60


def test_outlier_detected_and_channels_ranked():
    rows, summaries = analyze(ITEMS, now=NOW)
    assert [s["channel_name"] for s in summaries][0] == "Sample Neobank A"
    breakout = next(r for r in rows if r["title"] == "Sample Neobank A video 4")
    assert breakout["is_outlier"] and breakout["views_vs_channel_median"] >= 2
    b = next(s for s in summaries if s["channel_name"] == "Sample Neobank B")
    assert 0.04 < b["median_engagement_rate"] < 0.06


def test_uploads_per_week_close_to_truth():
    _, summaries = analyze(ITEMS, now=NOW)
    c = next(s for s in summaries if s["channel_name"] == "Sample Fintech C")
    assert 2.5 < c["uploads_per_week"] < 3.6


def test_own_channel_by_name():
    _, summaries = analyze(ITEMS, now=NOW, own_channel_urls=["sample neobank b"])
    assert [s["channel_name"] for s in summaries if s["is_own_channel"]] == ["Sample Neobank B"]


def test_scraper_input_shape():
    inp = build_scraper_input(["https://www.youtube.com/@a"], 20, 0, 30)
    assert inp["startUrls"] == [{"url": "https://www.youtube.com/@a"}]
    assert inp["oldestPostDate"] == "30 days"


def test_report_renders():
    rows, summaries = analyze(ITEMS, now=NOW)
    html = render_html(summaries, rows, {"subtitle": "test"})
    assert "Sample Neobank A" in html and "Breakout videos" in html


def test_own_channel_by_handle_when_scraper_returns_channel_id_url():
    item = {"title": "t", "viewCount": 10, "channelName": "Linked Helper",
            "channelUrl": "https://www.youtube.com/channel/UCsSV9at7cPszVfPcAdVXMyQ"}
    _, s = analyze([item], now=NOW, own_channel_urls=["https://www.youtube.com/@LinkedHelper"])
    assert s[0]["is_own_channel"]
    _, s = analyze([item], now=NOW, own_channel_urls=["https://www.youtube.com/@Expandi"])
    assert not s[0]["is_own_channel"]
