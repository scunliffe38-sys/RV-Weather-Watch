import json
from datetime import date
from pathlib import Path

from weather_watch import bom, model

FIX = Path(__file__).parent / "fixtures"
CFG = json.loads((Path(__file__).parent.parent / "config.json").read_text())


def test_parse_wind():
    assert bom.parse_wind("Sunny. Winds southerly 25 to 35 km/h.") == (35, "southerly")
    assert bom.parse_wind("Winds northwesterly 15 to 20 km/h turning west to southwesterly 20 to 30 km/h during the morning.") == (30, "southwesterly")
    assert bom.parse_wind("Sunny. Light winds.") == (10, "light")
    assert bom.parse_wind("Sunny.") == (None, "")


def test_parse_precis_rain_midpoint():
    p = bom.parse_precis((FIX / "IDV10753.xml").read_bytes())
    day = p["VIC_PT203"].days["2026-12-23"]
    assert (day.max_c, day.pop, day.rain_mm) == (25, 90, 11.0)
    assert p["VIC_PT203"].days["2026-12-19"].rain_mm == 0.0


def test_statuses():
    p = bom.parse_precis((FIX / "IDV10753.xml").read_bytes())
    t = bom.parse_town((FIX / "IDV10752.xml").read_bytes())
    ms = model.read_meetings(Path(__file__).parent.parent / "data" / "meetings.csv")
    out = {(m["d"], m["n"]): m["status"] for m in
           model.build(ms, p, t, CFG["venues"], CFG["thresholds"], date(2026, 12, 18), 7)}
    assert out[("2026-12-22", "Sportsbet-Wangaratta")] == "high_alert"       # 39°C
    assert out[("2026-12-23", "Sportsbet Sandown Lakeside")] == "caution"     # 11 mm race day
    assert out[("2026-12-19", "bet365 Colac")] == "clear"
    assert ("2026-12-26", "Nhill") not in out                                # outside the window


def test_status_thresholds():
    th = CFG["thresholds"]
    assert model.status({"heat_c": 38, "race_day_rain_mm": 0, "seven_day_rain_mm": 0, "wind_kmh": None}, th) == "high_alert"
    assert model.status({"heat_c": 30, "race_day_rain_mm": 0, "seven_day_rain_mm": 30, "wind_kmh": 20}, th) == "caution"
    assert model.status({"heat_c": 30, "race_day_rain_mm": 0, "seven_day_rain_mm": 0, "wind_kmh": 20}, th) == "clear"
