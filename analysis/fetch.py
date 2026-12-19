"""Download the raw figures from disease.sh and save the two tables the analysis uses.

Run once: python analysis/fetch.py   (about 14 MB comes down; only the trimmed tables are kept)
"""
import json
import urllib.request
from pathlib import Path

import pandas as pd

API = "https://disease.sh/v3/covid-19/"
OUT = Path(__file__).parent / "data"


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "covid-tracker-analysis"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def main():
    OUT.mkdir(exist_ok=True)
    # Totals per country, including tests and population (Worldometers, via disease.sh).
    totals = pd.DataFrame(get("countries"))[["country", "continent", "population", "cases", "deaths", "tests"]]
    totals.to_csv(OUT / "country_totals.csv", index=False)

    # Daily running totals per country (Johns Hopkins, via disease.sh). The series stops on 9 March 2023.
    # Johns Hopkins names a few countries differently from Worldometers.
    rename = {"Burma": "Myanmar", "West Bank and Gaza": "Palestine", "Korea, South": "S. Korea", "Taiwan*": "Taiwan"}
    rows = []
    for e in get("historical?lastdays=all"):
        t = e["timeline"]
        rows.append(pd.DataFrame({"country": rename.get(e["country"], e["country"]), "province": e.get("province") or "",
                                  "date": pd.to_datetime(list(t["cases"]), format="%m/%d/%y"),
                                  "cases": list(t["cases"].values()), "deaths": list(t["deaths"].values())}))
    daily = pd.concat(rows, ignore_index=True)
    # China, Canada and Australia only come split into provinces: add them up. Elsewhere keep the national row.
    national = daily.groupby("country").province.transform(lambda p: (p == "").any())
    daily = daily[~national | (daily.province == "")]
    daily = daily.groupby(["country", "date"], as_index=False)[["cases", "deaths"]].sum()
    daily.to_csv(OUT / "daily_cumulative.csv.gz", index=False)
    print(f"Saved {len(totals)} countries and {len(daily):,} daily rows to {OUT}")


if __name__ == "__main__":
    main()
