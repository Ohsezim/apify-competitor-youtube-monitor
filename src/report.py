"""Renders a self-contained HTML benchmark report from analyze() output."""

from __future__ import annotations

from html import escape


def _fmt_int(v):
    return f"{v:,.0f}".replace(",", " ") if v is not None else "—"


def _fmt_pct(v):
    return f"{v * 100:.1f}%" if v is not None else "—"


def _fmt_num(v, digits=1):
    return f"{v:.{digits}f}" if v is not None else "—"


def _bar_chart(summaries: list[dict], key: str, label: str, fmt) -> str:
    vals = [s[key] or 0 for s in summaries]
    top = max(vals) if vals and max(vals) > 0 else 1
    rows = []
    for s, v in zip(summaries, vals):
        width = v / top * 100
        own = " own" if s["is_own_channel"] else ""
        rows.append(
            f'<div class="bar-row"><span class="bar-label" title="{escape(s["channel_name"])}">{escape(s["channel_name"])}</span>'
            f'<span class="bar-track"><span class="bar{own}" style="width:{width:.1f}%"></span></span>'
            f'<span class="bar-value">{fmt(s[key])}</span></div>'
        )
    return f'<section class="chart"><h3>{escape(label)}</h3>{"".join(rows)}</section>'


def render_html(summaries: list[dict], rows: list[dict], meta: dict) -> str:
    table_rows = []
    for s in summaries:
        top = s["top_video"] or {}
        top_link = (
            f'<a href="{escape(top.get("url") or "#")}">{escape(top.get("title", "")[:60])}</a>' if top else "—"
        )
        table_rows.append(
            f'<tr class="{"own" if s["is_own_channel"] else ""}">'
            f'<td><a href="{escape(s["channel_url"] or "#")}">{escape(s["channel_name"])}</a></td>'
            f'<td>{_fmt_int(s["subscribers"])}</td>'
            f'<td>{s["videos_analyzed"]}</td>'
            f'<td>{_fmt_num(s["uploads_per_week"])}</td>'
            f'<td>{_fmt_int(s["median_views"])}</td>'
            f'<td>{_fmt_pct(s["median_engagement_rate"])}</td>'
            f'<td>{_fmt_pct(s["views_to_subscribers"])}</td>'
            f'<td>{_fmt_pct(s["short_form_share"])}</td>'
            f'<td>{s["outlier_videos"]}</td>'
            f'<td>{top_link}</td></tr>'
        )

    outliers = sorted((r for r in rows if r["is_outlier"]), key=lambda r: -(r["views_vs_channel_median"] or 0))[:10]
    outlier_rows = "".join(
        f'<tr><td>{escape(r["channel_name"])}</td>'
        f'<td><a href="{escape(r["url"] or "#")}">{escape(r["title"][:80])}</a></td>'
        f'<td>{_fmt_int(r["views"])}</td><td>{_fmt_num(r["views_vs_channel_median"])}×</td>'
        f'<td>{_fmt_pct(r["engagement_rate"])}</td><td>{escape(r["format"])}</td></tr>'
        for r in outliers
    ) or '<tr><td colspan="6">No outliers in this window.</td></tr>'

    banner = f'<p class="banner">{escape(meta["banner"])}</p>' if meta.get("banner") else ""

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Competitor YouTube benchmark</title>
<style>
 body{{font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;margin:0;padding:32px;color:#1d1d1f;background:#fafafa}}
 main{{max-width:1100px;margin:0 auto}}
 h1{{font-size:26px;margin:0 0 4px}} .meta{{color:#666;margin:0 0 24px}}
 .banner{{background:#fff4d6;border:1px solid #f0d58a;padding:8px 12px;border-radius:6px}}
 table{{width:100%;border-collapse:collapse;background:#fff;margin:8px 0 28px;font-size:14px}}
 th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid #eee;vertical-align:top}}
 th{{background:#f2f2f4;font-weight:600}} tr.own td{{background:#eef6ff}}
 a{{color:#0b5cad;text-decoration:none}}
 .charts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:20px;margin-bottom:28px}}
 .chart{{background:#fff;padding:14px 14px;border:1px solid #eee;border-radius:8px}}
 .chart h3{{margin:0 0 10px;font-size:15px}}
 .bar-row{{display:grid;grid-template-columns:150px 1fr 64px;gap:8px;align-items:center;margin:5px 0}}
 .bar-label{{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
 .bar-track{{background:#f0f0f2;border-radius:4px;height:14px}}
 .bar{{display:block;height:100%;background:#7a8899;border-radius:4px}} .bar.own{{background:#2f7fe0}}
 .bar-value{{text-align:right;font-variant-numeric:tabular-nums}}
 footer{{color:#888;font-size:13px}}
</style></head><body><main>
<h1>Competitor YouTube benchmark</h1>
<p class="meta">{escape(meta.get("subtitle", ""))}</p>
{banner}
<div class="charts">
 {_bar_chart(summaries, "median_views", "Median views per video", _fmt_int)}
 {_bar_chart(summaries, "median_engagement_rate", "Median engagement rate", _fmt_pct)}
 {_bar_chart(summaries, "uploads_per_week", "Uploads per week", _fmt_num)}
</div>
<h2>Channel benchmark</h2>
<table><thead><tr><th>Channel</th><th>Subscribers</th><th>Videos</th><th>Uploads/wk</th>
<th>Median views</th><th>Median ER</th><th>Views / subs</th><th>Short-form share</th>
<th>Outliers</th><th>Top video</th></tr></thead><tbody>{"".join(table_rows)}</tbody></table>
<h2>Breakout videos (≥2× the channel's median views)</h2>
<table><thead><tr><th>Channel</th><th>Video</th><th>Views</th><th>vs median</th><th>ER</th><th>Format</th></tr></thead>
<tbody>{outlier_rows}</tbody></table>
<footer>ER = (likes + comments) / views. Short-form = duration ≤ 3 min.
Views per day is views divided by video age, so recent videos are not penalised for being new.</footer>
</main></body></html>"""
