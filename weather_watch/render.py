"""Render the dashboard page and the daily email."""
from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

LABEL = {"high_alert": "High Alert", "caution": "Caution", "clear": "Clear",
         "out_of_range": "Out of range", "unmapped_venue": "Venue not mapped"}
COLOUR = {"high_alert": "#9e2a1f", "caution": "#e07000", "clear": "#0070c0",
          "out_of_range": "#6d6e71", "unmapped_venue": "#6d6e71"}


def page(template: Path, data: dict) -> str:
    """Inject the data into the page template (one self-contained HTML file)."""
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return template.read_text(encoding="utf-8").replace("__DATA__", payload)


def _d(iso):
    return date.fromisoformat(iso).strftime('%-d %b')


def _mm(v):
    return "Nil" if v is None or v < 1 else f"{v:g} mm"


def email(data: dict, page_url: str) -> tuple[str, str]:
    """Subject and HTML body: a plain table that Outlook renders, plus a link to the page."""
    ms = data["meetings"]
    flagged = [m for m in ms if m["status"] in ("high_alert", "caution")]
    subject = (f"Weather watch: {len(flagged)} meeting{'s' if len(flagged) != 1 else ''} flagged"
               if flagged else "Weather watch: no alerts") + f" ({_d(data['window'][0])} to {_d(data['window'][1])})"
    rows = []
    for m in ms:
        s = m["src"][0] if m["src"] else {}
        d = date.fromisoformat(m["d"]).strftime("%a %d %b")
        wind = "Light" if s.get("wind") == 10 else (f"{s['wind']} km/h" if s.get("wind") else "–")
        rows.append(
            "<tr>"
            f"<td style='padding:8px;border-bottom:1px solid #d9e5f1'>{html.escape(d)}<br><span style='color:#6d6e71;font-size:12px'>{html.escape(m['s'] or '')}</span></td>"
            f"<td style='padding:8px;border-bottom:1px solid #d9e5f1'><b>{html.escape(m['n'])}</b></td>"
            f"<td style='padding:8px;border-bottom:1px solid #d9e5f1;text-align:right'>{s.get('max', '–') if s.get('max') is not None else '–'}{'°C' if s.get('max') is not None else ''}</td>"
            f"<td style='padding:8px;border-bottom:1px solid #d9e5f1;text-align:right'>{_mm(s.get('rd')) if s else '–'}</td>"
            f"<td style='padding:8px;border-bottom:1px solid #d9e5f1;text-align:right'>{_mm(s.get('wk')) if s else '–'}</td>"
            f"<td style='padding:8px;border-bottom:1px solid #d9e5f1;text-align:right'>{wind}</td>"
            f"<td style='padding:8px;border-bottom:1px solid #d9e5f1'><span style='background:{COLOUR[m['status']]};color:#fff;border-radius:10px;padding:3px 10px;font-size:12px;font-weight:bold;white-space:nowrap'>{LABEL[m['status']]}</span></td>"
            "</tr>")
    th = "padding:8px;text-align:left;color:#0070c0;border-bottom:2px solid #d9e5f1;font-size:13px"
    body = f"""<div style="font-family:Gotham,Arial,sans-serif;color:#3f3f3f;max-width:760px">
<div style="background:linear-gradient(90deg,#006da6,#ec008c);background-color:#0070c0;color:#fff;padding:16px 20px">
<div style="font-size:20px;font-weight:bold">Race meeting weather watch</div>
<div style="font-size:13px">Meetings {_d(data['window'][0])} to {_d(data['window'][1])} · BoM forecast issued {_d(data['issued']['precis'][:10])} at {html.escape(data['issued']['precis'][11:16])}</div></div>
<table style="border-collapse:collapse;width:100%;font-size:14px;margin-top:8px">
<tr><th style="{th}">Date</th><th style="{th}">Meeting</th><th style="{th};text-align:right">Max</th><th style="{th};text-align:right">Race day rain</th><th style="{th};text-align:right">7 day rain</th><th style="{th};text-align:right">Wind</th><th style="{th}">Status</th></tr>
{''.join(rows)}</table>
<p style="font-size:14px"><a href="{html.escape(page_url)}" style="color:#0070c0;font-weight:bold">Open the live page</a> for each meeting's full forecast wording and the alert thresholds.</p>
<p style="font-size:12px;color:#6d6e71">Source: Bureau of Meteorology. Wind is the forecast average; gusts can be 40 per cent stronger. A guide only: BoM warnings and stewards' decisions take precedence.</p></div>"""
    return subject, body
