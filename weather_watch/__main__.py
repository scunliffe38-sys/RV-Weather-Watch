"""Daily run: python -m weather_watch [--source-dir DIR] [--today YYYY-MM-DD] [--send]"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import bom, model, render

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=ROOT / "config.json", type=Path)
    ap.add_argument("--meetings", default=ROOT / "data" / "meetings.csv", type=Path)
    ap.add_argument("--source-dir", type=Path, help="read BoM XML from here instead of FTP")
    ap.add_argument("--today", help="override the run date (YYYY-MM-DD)")
    ap.add_argument("--out", default=ROOT / "out", type=Path)
    ap.add_argument("--send", action="store_true", help="send the email via Microsoft Graph")
    a = ap.parse_args(argv)

    cfg = json.loads(a.config.read_text())
    tz = timezone(timedelta(hours=cfg["timezone_offset_hours"]))
    today = date.fromisoformat(a.today) if a.today else datetime.now(tz).date()
    b = cfg["bom"]
    ftp = {"host": b["ftp_host"], "directory": b["ftp_dir"]}

    try:
        px = bom.load(b["precis_product"], a.source_dir, **ftp)
        tx = bom.load(b["town_product"], a.source_dir, **ftp)
    except Exception as e:  # fail loudly: no report is better than a stale one
        print(f"BoM fetch failed: {e}", file=sys.stderr)
        return 2

    meetings = model.build(model.read_meetings(a.meetings), bom.parse_precis(px), bom.parse_town(tx),
                           cfg["venues"], cfg["thresholds"], today, cfg["window_days"])
    data = {
        "generated": datetime.now(tz).isoformat(timespec="minutes"),
        "issued": {"precis": bom.issue_time(px), "town": bom.issue_time(tx)},
        "window": [today.isoformat(), (today + timedelta(days=cfg["window_days"] - 1)).isoformat()],
        "thresholds": cfg["thresholds"],
        "meetings": meetings,
    }
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    (a.out / "index.html").write_text(render.page(ROOT / "templates" / "page.html", data), encoding="utf-8")
    subject, body = render.email(data, cfg["email"]["page_url"])
    (a.out / "email.html").write_text(body, encoding="utf-8")
    print(subject)

    if a.send:
        from . import emailer
        emailer.send(cfg["email"]["sender_mailbox"], cfg["email"]["to"], subject, body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
