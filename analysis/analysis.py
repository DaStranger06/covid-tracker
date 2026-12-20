"""Covid 2020-2023: what my 2021 tracker showed, and what it could not explain.

Run after fetch.py: python analysis/analysis.py
Writes the charts to analysis/charts/, the findings to analysis/findings.md
and the dashboard's data to docs/data.json.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
DATA, CHARTS, DOCS = HERE / "data", HERE / "charts", HERE.parent / "docs"
INK, PAPER, MUTED, RED, CYAN, GRID = "#1a0910", "#fae3c2", "#c7a58f", "#ef4a2f", "#85ebe6", "#3a1820"
HOME, AWAY = "Bangladesh", "UK"

plt.rcParams.update({"figure.facecolor": INK, "axes.facecolor": INK, "savefig.facecolor": INK,
                     "text.color": PAPER, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.edgecolor": GRID, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6,
                     "font.size": 12, "axes.spines.top": False, "axes.spines.right": False})


def load():
    totals = pd.read_csv(DATA / "country_totals.csv")
    daily = pd.read_csv(DATA / "daily_cumulative.csv.gz", parse_dates=["date"])
    daily["new"] = daily.groupby("country").cases.diff()
    return totals, daily


def testing_table(totals):
    # Countries under a million people are left out: a few hundred cases swing their rates wildly.
    t = totals[(totals.population > 1e6) & (totals.tests > 0) & (totals.cases > 0)].copy()
    t["tests_per_1k"] = t.tests / t.population * 1e3
    t["cases_per_1k"] = t.cases / t.population * 1e3
    t["deaths_per_1m"] = t.deaths / t.population * 1e6
    t["positivity"] = t.cases / t.tests
    # More cases than tests is impossible: those countries' testing totals are stale or partial.
    return t[t.positivity <= 1], t.loc[t.positivity > 1, "country"].tolist()


def chart_testing(t, r, slope, intercept):
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set(xscale="log", yscale="log", xlabel="Tests per 1,000 people", ylabel="Reported cases per 1,000 people")
    ax.scatter(t.tests_per_1k, t.cases_per_1k, s=26, color=MUTED, alpha=.55, lw=0)
    xs = np.geomspace(t.tests_per_1k.min(), t.tests_per_1k.max(), 50)
    ax.plot(xs, np.exp(intercept) * xs ** slope, color=RED, lw=2)
    for name, dx in ((HOME, 1.25), (AWAY, .55)):
        row = t[t.country == name].iloc[0]
        ax.scatter(row.tests_per_1k, row.cases_per_1k, s=90, color=CYAN, zorder=3)
        ax.annotate(f"{name}\n{row.tests_per_1k:,.0f} tests, {row.cases_per_1k:,.0f} cases",
                    (row.tests_per_1k, row.cases_per_1k), (row.tests_per_1k * dx, row.cases_per_1k * (.35 if name == HOME else 1.9)),
                    color=PAPER, fontsize=11, ha="left" if name == HOME else "right",
                    arrowprops=dict(arrowstyle="-", color=PAPER, lw=.8, shrinkB=6))
    ax.set_title(f"Countries that tested more found more cases (r = {r:.2f}, {len(t)} countries)", loc="left", color=PAPER, fontsize=14, pad=14)
    fig.tight_layout()
    fig.savefig(CHARTS / "tests_vs_cases.png", dpi=150)
    plt.close(fig)


def weekly_per_million(daily, totals):
    pop = totals.set_index("country").population
    d = daily[daily.country.isin(pop.index)].copy()
    # Corrections show up as negative days; treat them as zero rather than as negative cases.
    d["new"] = d.new.clip(lower=0)
    d["avg7"] = d.groupby("country").new.transform(lambda s: s.rolling(7, min_periods=7).mean())
    d["per_m"] = d.avg7 / d.country.map(pop) * 1e6
    return d[d.date.dt.day_of_week == 0].pivot(index="date", columns="country", values="per_m")


def chart_waves(w):
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for name, color in ((AWAY, MUTED), (HOME, CYAN)):
        ax.plot(w.index, w[name], color=color, lw=2, label=name)
        ax.fill_between(w.index, w[name], color=color, alpha=.12)
    ax.set(ylabel="New cases a day per million\n(7-day average)")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Reported waves, 2020-2023: the UK's dwarfs Bangladesh's", loc="left", color=PAPER, fontsize=14, pad=14)
    fig.tight_layout()
    fig.savefig(CHARTS / "waves.png", dpi=150)
    plt.close(fig)


def weekday_index(daily):
    d = daily[daily.new > 0]
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    s = d.groupby(d.date.dt.day_name()).new.sum().reindex(days)
    return s / s.mean()


def chart_weekdays(idx):
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.bar([d[:3] for d in idx.index], idx.values, color=[RED if v < .9 else MUTED for v in idx.values], width=.62)
    ax.axhline(1, color=PAPER, lw=1, ls=(0, (3, 3)))
    ax.set(ylabel="Share of an average day")
    ax.grid(axis="x", visible=False)
    ax.set_title("Weekends report fewer cases: the virus kept working, the offices didn't", loc="left", color=PAPER, fontsize=14, pad=14)
    fig.tight_layout()
    fig.savefig(CHARTS / "weekdays.png", dpi=150)
    plt.close(fig)


def main():
    CHARTS.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    totals, daily = load()
    t, dropped = testing_table(totals)
    lx, ly = np.log(t.tests_per_1k), np.log(t.cases_per_1k)
    r = np.corrcoef(lx, ly)[0, 1]
    slope, intercept = np.polyfit(lx, ly, 1)
    home, away = (t[t.country == c].iloc[0] for c in (HOME, AWAY))
    w = weekly_per_million(daily, totals)
    idx = weekday_index(daily)
    corrections = int((daily.new < 0).sum())

    # Self-check: these must hold for any sane download, or the numbers below mean nothing.
    assert len(t) > 100 and t.positivity.between(0, 1).all(), "unexpected country table"
    assert away.tests_per_1k > home.tests_per_1k and 0.5 < r < 1, "testing link looks wrong"
    assert daily.date.max() == pd.Timestamp("2023-03-09"), "Johns Hopkins series should end on 9 March 2023"

    chart_testing(t, r, slope, intercept)
    chart_waves(w)
    chart_weekdays(idx)

    test_ratio = away.tests_per_1k / home.tests_per_1k
    case_ratio = away.cases_per_1k / home.cases_per_1k
    findings = f"""# Findings

Data: disease.sh (Worldometers totals; Johns Hopkins daily series, 22 January 2020 to 9 March 2023). {len(t)} countries with over a million people; {len(dropped)} more ({', '.join(dropped)}) report more cases than tests and are left out.

1. **Testing explains most of the gap.** On a log scale, tests per person and reported cases per person correlate at r = {r:.2f}. Each doubling of testing goes with about {2 ** slope:.1f} times the reported cases.
2. **The UK ran {test_ratio:.0f} times more tests per person than Bangladesh and reported {case_ratio:.0f} times more cases per person.** Bangladesh's positivity was {home.positivity:.1%} against the UK's {away.positivity:.1%}: Bangladesh was finding a much smaller share of its infections, so its lower count is not proof of a smaller outbreak.
3. **Deaths per person follow testing too (r = {np.corrcoef(lx, np.log(t.deaths_per_1m.clip(lower=1)))[0, 1]:.2f}).** Richer countries both test more and have older populations, so this link is not causal either way.
4. **Reporting has a weekly rhythm.** Sundays carry {1 - idx['Sunday']:.0%} fewer new cases than an average day, and Saturdays {1 - idx['Saturday']:.0%} fewer.
5. **The raw series needs cleaning.** It has {corrections} days with negative new cases (counts revised downwards) across {daily[daily.new < 0].country.nunique()} countries. They are treated as zero.

What this cannot say: reported cases undercount everywhere, by different amounts. Comparing countries needs testing, positivity and age in the same frame.
"""
    (HERE / "findings.md").write_text(findings, encoding="utf-8")

    keep = t.sort_values("population", ascending=False)
    weeks = w.reindex(columns=keep.country).round(1)
    data = {"weeks": [d.strftime("%Y-%m-%d") for d in weeks.index],
            "countries": [{"name": row.country, "continent": row.continent, "population": int(row.population),
                           "tests": round(row.tests_per_1k, 1), "cases": round(row.cases_per_1k, 2),
                           "deaths": round(row.deaths_per_1m), "positivity": round(row.positivity, 4),
                           "weekly": [None if pd.isna(v) else v for v in weeks[row.country]]} for row in keep.itertuples()],
            "fit": {"slope": round(slope, 4), "intercept": round(intercept, 4), "r": round(r, 3)}}
    (DOCS / "data.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(findings)


if __name__ == "__main__":
    main()
