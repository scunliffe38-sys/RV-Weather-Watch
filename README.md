# Race meeting weather watch (proof of concept)

Daily job that checks Bureau of Meteorology forecasts for every Victorian race meeting in the
next 7 days and flags heat, rain and wind risk. Outputs a self-contained web page and an email.

## How it works

1. Reads meetings from `data/meetings.csv` (from *Inside Racing* for the POC; the RV data platform in production).
2. Downloads two BoM products from the anonymous FTP server (`ftp.bom.gov.au/anon/gen/fwo/`):
   - `IDV10753` Victorian précis forecasts: max temperature, rain chance and amount, 7 days, about 84 locations.
   - `IDV10752` Victorian town forecasts: full wording including wind, 7 days, about 26 towns.
3. Maps each venue to its nearest BoM précis location and wind town (`config.json` > `venues`).
4. Applies thresholds (`config.json` > `thresholds`) to four measures: race day max temperature,
   race day rain, 7 day rain, race day wind (strongest forecast average).
5. Writes `out/index.html` (dashboard), `out/email.html` and `out/data.json`; with `--send` it emails
   the distribution list from the shared mailbox via Microsoft Graph.

## GitHub (POC hosting)

`.github/workflows/daily.yml` runs the job every morning at about 6am Melbourne time, and on every push to `main`. It publishes `out/index.html` to GitHub Pages. One-off setup: repo Settings > Pages > Source: **GitHub Actions**. Note that a GitHub Pages site is public unless the account is on GitHub Enterprise. If BoM cannot be reached, the run fails and the previous day's page stays up.

## Run

```
python -m weather_watch                              # live BoM data, today's date
python -m weather_watch --source-dir tests/fixtures --today 2026-12-18   # offline replay
python -m weather_watch --send                       # also send the email (needs Graph variables)
python -m pytest -q tests
```

Python 3.10+, standard library only.

## Rules worth knowing

- Rain ranges count at their midpoint ("2 to 20 mm" counts as 11 mm); no range counts as nil.
- Wind is the strongest average speed in the town forecast wording; "Light winds" shows as Light.
  BoM notes gusts can be 40 per cent stronger.
- A venue with no BoM location in `config.json` shows as "Venue not mapped"; meetings past the
  7 day forecast show as out of range.
- If BoM cannot be reached the job exits with code 2 and sends nothing, so no stale report goes out.

## Open items

- Thresholds are placeholders until set from RV policy.
- `config.json` > `email` holds placeholders for the shared mailbox, distribution list and page URL.
- Licence: BoM's free products are not licensed for commercial use. Permission is being sought from BoM,
  with Legal reviewing in parallel. Run as a POC until that is settled.
