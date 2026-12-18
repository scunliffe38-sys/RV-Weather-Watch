"""Build small BoM-format fixture XML files from a capture of IDV10753 / IDV10752 issued 18 Dec 2026."""
from pathlib import Path
from xml.sax.saxutils import escape

P = {
 "VIC_PT017": ("Cranbourne", "2026-12-18~20~0~~Partly cloudy.|2026-12-19~22~0~~Partly cloudy.|2026-12-20~26~0~~Cloud clearing.|2026-12-21~35~5~~Sunny.|2026-12-22~39~60~0 to 9 mm~Shower or two developing.|2026-12-23~25~90~2 to 20 mm~Showers.|2026-12-24~23~60~0 to 4 mm~Shower or two."),
 "VIC_PT082": ("Yarra Glen", "2026-12-18~22~0~~Cloud clearing.|2026-12-19~25~0~~Partly cloudy.|2026-12-20~30~5~~Cloud clearing.|2026-12-21~36~10~~Sunny.|2026-12-22~39~50~0 to 7 mm~Late shower or two.|2026-12-23~26~90~3 to 25 mm~Showers.|2026-12-24~23~70~0 to 6 mm~Shower or two."),
 "VIC_PT203": ("Dandenong", "2026-12-18~21~0~~Partly cloudy.|2026-12-19~24~0~~Partly cloudy.|2026-12-20~27~0~~Cloud clearing.|2026-12-21~36~5~~Sunny.|2026-12-22~39~60~0 to 9 mm~Shower or two developing.|2026-12-23~25~90~2 to 20 mm~Showers.|2026-12-24~23~60~0 to 4 mm~Shower or two."),
 "VIC_PT014": ("Colac", "2026-12-18~22~0~~Cloud clearing.|2026-12-19~25~0~~Mostly sunny.|2026-12-20~29~0~~Cloud clearing.|2026-12-21~36~5~~Sunny.|2026-12-22~39~80~0 to 15 mm~Showers developing.|2026-12-23~23~80~1 to 15 mm~Showers.|2026-12-24~23~50~0 to 2 mm~Shower or two."),
 "VIC_PT081": ("Wonthaggi", "2026-12-18~19~0~~Partly cloudy.|2026-12-19~21~0~~Partly cloudy.|2026-12-20~22~0~~Cloud clearing.|2026-12-21~30~5~~Sunny.|2026-12-22~37~50~0 to 7 mm~Late shower or two.|2026-12-23~24~90~2 to 20 mm~Showers.|2026-12-24~22~60~0 to 3 mm~Shower or two."),
 "VIC_PT064": ("Sale", "2026-12-18~23~0~~Cloud clearing.|2026-12-19~26~0~~Sunny.|2026-12-20~27~0~~Cloud clearing.|2026-12-21~32~10~~Mostly sunny.|2026-12-22~40~40~0 to 1 mm~Possible shower developing.|2026-12-23~28~90~2 to 15 mm~Showers.|2026-12-24~25~50~0 to 3 mm~Shower or two."),
 "VIC_PT029": ("Horsham", "2026-12-18~28~0~~Sunny.|2026-12-19~31~0~~Sunny.|2026-12-20~34~0~~Sunny.|2026-12-21~40~5~~Sunny.|2026-12-22~40~80~0 to 10 mm~Showers developing.|2026-12-23~25~60~0 to 7 mm~Shower or two.|2026-12-24~25~30~0 to 1 mm~Partly cloudy."),
 "VIC_PT075": ("Wangaratta", "2026-12-18~33~0~~Sunny.|2026-12-19~34~0~~Mostly sunny.|2026-12-20~35~5~~Sunny.|2026-12-21~38~5~~Sunny.|2026-12-22~39~30~0 to 1 mm~Mostly sunny.|2026-12-23~30~90~2 to 20 mm~Showers.|2026-12-24~29~30~0 to 1 mm~Partly cloudy."),
 "VIC_PT037": ("Laverton", "2026-12-18~20~0~~Partly cloudy.|2026-12-19~22~0~~Partly cloudy.|2026-12-20~24~0~~Cloud clearing.|2026-12-21~32~5~~Sunny.|2026-12-22~39~60~0 to 8 mm~Shower or two developing.|2026-12-23~25~80~1 to 15 mm~Showers.|2026-12-24~22~60~0 to 4 mm~Shower or two."),
}
W = {
 "VIC_PT023": ("Frankston", ["Partly cloudy. Winds southerly 20 to 30 km/h.", "Partly cloudy. Winds southerly 15 to 20 km/h becoming light before dawn then becoming southerly 15 to 25 km/h in the middle of the day.", "Cloud clearing. Light winds becoming southerly 15 to 20 km/h during the afternoon then becoming light during the evening.", "Sunny. Light winds becoming east to southeasterly 15 to 20 km/h during the evening.", "Sunny morning. Medium chance of showers later in the day. The chance of a thunderstorm later in the day. Winds north to northwesterly 20 to 30 km/h.", "Partly cloudy. Very high chance of showers. The chance of a thunderstorm. Winds west to northwesterly 20 to 30 km/h turning southwesterly during the day.", "Partly cloudy. Medium chance of showers. Winds southwesterly 20 to 25 km/h tending southerly 15 to 25 km/h during the day."]),
 "VIC_PT047": ("Mount Dandenong", ["Partly cloudy. Winds southerly 20 to 30 km/h.", "Partly cloudy. Winds southerly 15 to 20 km/h becoming light before dawn then becoming southerly 15 to 20 km/h in the early afternoon.", "Cloud clearing. Light winds.", "Sunny. Light winds.", "Sunny morning. Medium chance of showers later in the day. The chance of a thunderstorm later in the day. Light winds becoming northerly 15 to 25 km/h during the morning.", "Partly cloudy. Very high chance of showers. The chance of a thunderstorm. Winds north to northwesterly 15 to 20 km/h turning west to southwesterly during the day.", "Partly cloudy. High chance of showers. Light winds becoming southerly 15 to 20 km/h during the day."]),
 "VIC_PT042": ("Melbourne", ["Partly cloudy. Winds southerly 25 to 35 km/h.", "Partly cloudy. Winds southerly 20 to 30 km/h.", "Cloud clearing. Light winds becoming southerly 15 to 20 km/h during the afternoon then tending southwesterly 15 to 25 km/h during the evening.", "Sunny. Light winds becoming south to southwesterly 15 to 20 km/h during the afternoon then becoming light during the evening.", "Sunny morning. Medium chance of showers later in the day. The chance of a thunderstorm later in the day. Winds northerly 15 to 25 km/h.", "Partly cloudy. Very high chance of showers. The chance of a thunderstorm. Winds northwesterly 15 to 20 km/h turning west to southwesterly 20 to 30 km/h during the morning.", "Partly cloudy. Medium chance of showers. Winds southwesterly 20 to 25 km/h tending southerly 20 to 30 km/h during the morning."]),
 "VIC_PT014": ("Colac", ["Partly cloudy. Winds southerly 15 to 25 km/h becoming light in the late evening.", "Mostly sunny. Light winds becoming southeasterly 15 to 20 km/h in the early afternoon then tending southerly in the evening.", "The chance of morning fog. Sunny afternoon. Light winds.", "Sunny. Light winds.", "Sunny morning. High chance of showers later in the day. The chance of a thunderstorm later in the day. Winds north to northwesterly 20 to 30 km/h turning west to southwesterly 15 to 20 km/h later.", "Partly cloudy. High chance of showers. The chance of a thunderstorm. Winds westerly 20 to 30 km/h tending southwesterly during the day.", "Partly cloudy. Medium chance of showers. Winds southwesterly 15 to 20 km/h tending southerly 15 to 25 km/h during the morning."]),
 "VIC_PT081": ("Wonthaggi", ["Partly cloudy. Winds southerly 15 to 25 km/h becoming light in the late evening.", "Partly cloudy. Light winds becoming southwesterly 15 to 20 km/h in the morning then tending southerly in the middle of the day.", "Cloud clearing. Light winds.", "Sunny. Light winds becoming east to northeasterly 15 to 20 km/h during the evening.", "Mostly sunny day. Medium chance of showers later in the day. The chance of a thunderstorm later in the day. Winds northeasterly 15 to 20 km/h turning north to northwesterly 20 to 30 km/h during the morning.", "Partly cloudy. Very high chance of showers. Winds northwesterly 15 to 25 km/h turning west to southwesterly 25 to 35 km/h during the morning.", "Partly cloudy. Medium chance of showers. Winds southwesterly 20 to 30 km/h tending southerly 20 to 25 km/h during the day."]),
 "VIC_PT064": ("Sale", ["Partly cloudy. Light winds becoming south to southeasterly 15 to 20 km/h in the early afternoon then becoming light in the evening.", "The chance of fog in the early morning. Sunny day. Light winds becoming southeasterly 15 to 20 km/h in the late afternoon then becoming light in the evening.", "The chance of morning fog. Sunny afternoon. Light winds becoming southeasterly 15 to 20 km/h during the afternoon then tending easterly during the evening.", "The chance of morning fog. Mostly sunny day. Light winds becoming southeasterly 15 to 20 km/h during the afternoon then tending easterly during the evening.", "Sunny morning. Medium chance of showers later in the day. The chance of a thunderstorm later in the day. Winds northwest to northeasterly 15 to 20 km/h tending northeasterly later.", "Partly cloudy. Very high chance of showers. The chance of a thunderstorm. Winds northwesterly 15 to 20 km/h turning west to southwesterly 20 to 30 km/h during the day.", "Partly cloudy. Medium chance of showers. Winds west to southwesterly 15 to 20 km/h tending south to southwesterly 15 to 25 km/h during the morning."]),
 "VIC_PT029": ("Horsham", ["Sunny. Winds southerly 25 to 35 km/h.", "Sunny. Winds southerly 15 to 20 km/h tending southeasterly 20 to 30 km/h in the morning.", "Sunny. Winds southerly 15 to 20 km/h becoming light during the morning then becoming southeasterly 15 to 20 km/h during the evening.", "Sunny. Light winds becoming northeasterly 15 to 20 km/h during the morning then tending northwest to northeasterly during the day.", "Sunny morning. High chance of showers later in the day. The chance of a thunderstorm. Winds northerly 25 to 35 km/h turning west to northwesterly 15 to 20 km/h later.", "Partly cloudy. Medium chance of showers, most likely during the morning. The chance of a thunderstorm. Winds westerly 20 to 30 km/h tending southwesterly 25 to 35 km/h during the day.", "Partly cloudy. Slight chance of a shower. Winds southwesterly 15 to 20 km/h tending southerly 20 to 30 km/h during the morning."]),
 "VIC_PT075": ("Wangaratta", ["Sunny. Winds southerly 20 to 30 km/h.", "Mostly sunny. Light winds becoming southerly 15 to 20 km/h in the evening then becoming light in the late evening.", "Sunny. Light winds.", "Sunny. Light winds.", "Sunny morning. Slight chance of a shower later in the day. The chance of a thunderstorm later in the day. Light winds becoming northerly 15 to 25 km/h during the morning.", "Partly cloudy. Very high chance of showers. The chance of a thunderstorm. Winds north to northwesterly 15 to 20 km/h turning west to southwesterly 20 to 30 km/h during the day.", "Partly cloudy. Slight chance of a shower. The chance of a thunderstorm. Winds southwesterly 15 to 25 km/h tending southerly 15 to 20 km/h later."]),
}
DATES = [f"2026-12-{d}" for d in range(18, 25)]


def period(i, date, inner):
    nxt = f"2026-12-{int(date[-2:]) + 1:02d}"
    return (f'<forecast-period index="{i}" start-time-local="{date}T00:00:00+11:00" '
            f'end-time-local="{nxt}T00:00:00+11:00">{inner}</forecast-period>')


def doc(ident, issued, areas):
    return (f'<?xml version="1.0"?><product version="1.7"><amoc><identifier>{ident}</identifier>'
            f'<issue-time-local>{issued}</issue-time-local></amoc><forecast>'
            '<area aac="VIC_FA001" description="Victoria" type="region"/>' + areas + '</forecast></product>')


def main(out=Path(__file__).parent / "fixtures"):
    areas = ""
    for aac, (name, s) in P.items():
        ps = ""
        for i, day in enumerate(s.split("|")):
            d, mx, pop, rng, pre = day.split("~")
            inner = f'<element type="air_temperature_maximum" units="Celsius">{mx}</element>'
            inner += f'<text type="precis">{escape(pre)}</text><text type="probability_of_precipitation">{pop}%</text>'
            if rng:
                inner += f'<element type="precipitation_range">{rng}</element>'
            ps += period(i, d, inner)
        areas += f'<area aac="{aac}" description="{name}" type="location">{ps}</area>'
    (out / "IDV10753.xml").write_text(doc("IDV10753", "2026-12-18T10:13:33+11:00", areas))
    areas = ""
    for aac, (name, texts) in W.items():
        ps = "".join(period(i, d, f'<text type="forecast">{escape(t)}</text>') for i, (d, t) in enumerate(zip(DATES, texts)))
        areas += f'<area aac="{aac}" description="{name}" type="location">{ps}</area>'
    (out / "IDV10752.xml").write_text(doc("IDV10752", "2026-12-18T10:26:36+11:00", areas))


if __name__ == "__main__":
    main()
