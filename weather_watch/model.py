"""Turn meetings + BoM forecasts into dashboard data and alert statuses."""
from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

from .bom import Location


def read_meetings(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def status(values: dict, thresholds: dict) -> str:
    """'high_alert' | 'caution' | 'clear' from the four measures."""
    level = "clear"
    for key, v in values.items():
        if v is None:
            continue
        t = thresholds[key]
        if v >= t["high_alert"]:
            return "high_alert"
        if v >= t["caution"]:
            level = "caution"
    return level


def build(meetings: list[dict], precis: dict[str, Location], town: dict[str, Location],
          venues: dict, thresholds: dict, today: date, window_days: int) -> list[dict]:
    """One record per meeting in the window, shaped for the page and the email."""
    last = today + timedelta(days=window_days - 1)
    week = [(today + timedelta(days=i)).isoformat() for i in range(window_days)]
    out = []
    for m in meetings:
        d = date.fromisoformat(m["date"])
        if not (today <= d <= last):
            continue
        v = venues.get(m["venue"])
        p = precis.get(v["precis"]) if v else None
        w = town.get(v["wind"]) if v else None
        pd = p.days.get(m["date"]) if p else None
        wd = w.days.get(m["date"]) if w else None
        rec = {"d": m["date"], "n": m["meeting"], "s": m.get("session", ""), "t": m.get("type", ""),
               "venue": m["venue"], "src": []}
        if pd:
            wk = round(sum(p.days[x].rain_mm for x in week if x in p.days), 1)
            note = f"Wind from {w.name}" if w and w.name != p.name else ""
            rec["src"].append({
                "n": "BoM", "at": p.name + (f" · wind: {w.name}" if note else ""),
                "max": pd.max_c, "pop": pd.pop, "rd": round(pd.rain_mm, 1), "wk": wk,
                "wind": wd.wind_kmh if wd else None, "wdir": wd.wind_dir if wd else "",
                "c": wd.text if wd and wd.text else pd.precis,
            })
            rec["status"] = status({"heat_c": pd.max_c, "race_day_rain_mm": pd.rain_mm,
                                    "seven_day_rain_mm": wk,
                                    "wind_kmh": wd.wind_kmh if wd else None}, thresholds)
        else:
            rec["status"] = "out_of_range" if v else "unmapped_venue"
        out.append(rec)
    return out
