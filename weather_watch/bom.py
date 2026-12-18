"""Fetch and parse BoM forecast products from the anonymous FTP server.

Two products are used:
  IDV10753  Victorian précis forecasts: max temp, rain chance and amount, 7 days, ~84 locations.
  IDV10752  Victorian town forecasts: full wording incl. wind, 7 days, ~26 towns.
"""
from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from ftplib import FTP
from pathlib import Path


def fetch(product: str, host: str = "ftp.bom.gov.au", directory: str = "/anon/gen/fwo/", timeout: int = 60) -> bytes:
    """Download one product XML over anonymous FTP."""
    buf = io.BytesIO()
    with FTP(host, timeout=timeout) as ftp:
        ftp.login()  # anonymous
        ftp.cwd(directory)
        ftp.retrbinary(f"RETR {product}.xml", buf.write)
    return buf.getvalue()


def load(product: str, source_dir: Path | None, **ftp_kwargs) -> bytes:
    """Read a local copy if source_dir is given (tests, replays), else fetch from BoM."""
    if source_dir:
        return (Path(source_dir) / f"{product}.xml").read_bytes()
    return fetch(product, **ftp_kwargs)


@dataclass
class DayPrecis:
    date: str
    max_c: int | None
    pop: int | None
    rain_lo: float | None
    rain_hi: float | None
    precis: str

    @property
    def rain_mm(self) -> float:
        """Midpoint of BoM's rain range; no range means nil."""
        if self.rain_lo is None or self.rain_hi is None:
            return 0.0
        return (self.rain_lo + self.rain_hi) / 2


@dataclass
class DayTown:
    date: str
    text: str
    wind_kmh: int | None = field(default=None)
    wind_dir: str = ""
    storm: bool = False


@dataclass
class Location:
    aac: str
    name: str
    days: dict = field(default_factory=dict)  # date -> DayPrecis | DayTown


RANGE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*to\s*(\d+(?:\.\d+)?)\s*mm")
WIND_RE = re.compile(r"(?:([a-z]+erly)\s+)?(\d+)\s+to\s+(\d+)\s+km/h", re.I)


def parse_wind(text: str) -> tuple[int | None, str]:
    """Strongest average wind in a BoM town forecast, e.g. 'Winds southerly 25 to 35 km/h' -> (35, 'southerly').

    'Light winds' with no speeds -> (10, 'light'). No wind wording -> (None, '').
    Note: BoM wind forecasts are averages; gusts can be 40 per cent stronger.
    """
    best, best_dir, last_dir = None, "", ""
    for m in WIND_RE.finditer(text):
        if m.group(1):
            last_dir = m.group(1).lower()
        hi = int(m.group(3))
        if best is None or hi > best:
            best, best_dir = hi, (m.group(1) or last_dir).lower()
    if best is None and re.search(r"light winds", text, re.I):
        return 10, "light"
    return best, best_dir


def _date(fp) -> str:
    return fp.get("start-time-local", "")[:10]


def issue_time(xml: bytes) -> str:
    root = ET.fromstring(xml)
    el = root.find(".//amoc/issue-time-local")
    return el.text if el is not None else ""


def parse_precis(xml: bytes) -> dict[str, Location]:
    root = ET.fromstring(xml)
    out = {}
    for area in root.iter("area"):
        if area.get("type") != "location":
            continue
        loc = Location(area.get("aac"), area.get("description"))
        for fp in area.iter("forecast-period"):
            mx = fp.find("element[@type='air_temperature_maximum']")
            pop = fp.find("text[@type='probability_of_precipitation']")
            rng = fp.find("element[@type='precipitation_range']")
            pre = fp.find("text[@type='precis']")
            lo = hi = None
            if rng is not None and rng.text:
                m = RANGE_RE.search(rng.text)
                if m:
                    lo, hi = float(m.group(1)), float(m.group(2))
            loc.days[_date(fp)] = DayPrecis(
                date=_date(fp),
                max_c=int(mx.text) if mx is not None and mx.text else None,
                pop=int(pop.text.rstrip("%")) if pop is not None and pop.text else None,
                rain_lo=lo, rain_hi=hi,
                precis=(pre.text or "").strip() if pre is not None else "",
            )
        out[loc.aac] = loc
    return out


def parse_town(xml: bytes) -> dict[str, Location]:
    root = ET.fromstring(xml)
    out = {}
    for area in root.iter("area"):
        if area.get("type") != "location":
            continue
        loc = Location(area.get("aac"), area.get("description"))
        for fp in area.iter("forecast-period"):
            t = fp.find("text[@type='forecast']")
            text = (t.text or "").strip() if t is not None else ""
            spd, d = parse_wind(text)
            loc.days[_date(fp)] = DayTown(_date(fp), text, spd, d, "thunderstorm" in text.lower())
        out[loc.aac] = loc
    return out
