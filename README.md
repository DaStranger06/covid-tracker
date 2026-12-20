# Covid tracker: what the numbers could not tell you

In 2021 I built an Android app that showed Covid figures by country. It showed Bangladesh with a fraction of the UK's cases per person, but it couldn't say why. This project goes back to the data and answers that question.

**[Open the interactive dashboard](https://dastranger06.github.io/covid-tracker/)**

![Tests per person against reported cases per person for 152 countries, on log scales](analysis/charts/tests_vs_cases.png)

## Findings

1. **Testing explains most of the gap.** Across 152 countries, tests per person and reported cases per person correlate at r = 0.92 on a log scale. Each doubling of testing goes with about 2.0 times the reported cases.
2. **The UK ran 84 times more tests per person than Bangladesh** (7,628 against 91 per 1,000 people) and reported 30 times more cases per person. Bangladesh's positivity rate was 13.4% against the UK's 4.8%, so it was finding a much smaller share of its infections. Its low count was not proof of a smaller outbreak.
3. **Deaths per person follow testing too (r = 0.80).** Richer countries test more and have older populations, so this link is not causal either way.
4. **Reporting has a weekly rhythm.** Sundays carry 32% fewer new cases than an average day, and Saturdays 19% fewer.
5. **The raw series needs cleaning.** It has 174 days of negative new cases (counts revised downwards) across 83 countries. They are treated as zero.

The full write-up is in [analysis/findings.md](analysis/findings.md).

![Reported new cases a day per million, UK against Bangladesh, 2020 to 2023](analysis/charts/waves.png)

## Method

- **Data:** [disease.sh](https://disease.sh): Worldometers totals for tests, cases and deaths, and the Johns Hopkins daily series from 22 January 2020 to 9 March 2023.
- **Cleaning:** country names matched across the two sources; provinces summed for countries with no national row (China, Canada, Australia); countries under a million people dropped; Algeria and South Korea dropped because they report more cases than tests; negative daily counts set to zero.
- **Analysis:** per-person rates, log-log correlation and regression, positivity, a day-of-week profile and weekly 7-day averages. The script checks its own results with asserts.
- **Dashboard:** plain JavaScript and SVG, no libraries. Search any country, hover for its figures, compare up to six waves, switch to a log scale and replay the waves over time. It works on phones.

## Run it

```
pip install pandas matplotlib
python analysis/fetch.py      # downloads about 14 MB, keeps two small tables in analysis/data/
python analysis/analysis.py   # writes the charts, findings.md and docs/data.json
```

Then open `docs/index.html` through any local web server.

## Limits

Reported cases undercount everywhere, by different amounts. A fair comparison between countries needs testing, positivity and age structure in the same frame. These figures describe what was reported, not how many people were infected.

## The original app

The `app/` folder is the 2021 Android app (Java, Retrofit, Glide, EazeGraph). It opens on Bangladesh and lets you search other countries, with a pie chart of the totals. Its data address now points at disease.sh, because the old one stopped working. Open the folder in Android Studio to run it. It uses 2021 build tools, so Android Studio will probably ask to upgrade them.

Built with help from Claude.
