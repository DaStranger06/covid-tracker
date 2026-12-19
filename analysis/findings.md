# Findings

Data: disease.sh (Worldometers totals; Johns Hopkins daily series, 22 January 2020 to 9 March 2023). 152 countries with over a million people; 2 more (Algeria, S. Korea) report more cases than tests and are left out.

1. **Testing explains most of the gap.** On a log scale, tests per person and reported cases per person correlate at r = 0.92. Each doubling of testing goes with about 2.0 times the reported cases.
2. **The UK ran 84 times more tests per person than Bangladesh and reported 30 times more cases per person.** Bangladesh's positivity was 13.4% against the UK's 4.8%: Bangladesh was finding a much smaller share of its infections, so its lower count is not proof of a smaller outbreak.
3. **Deaths per person follow testing too (r = 0.80).** Richer countries both test more and have older populations, so this link is not causal either way.
4. **Reporting has a weekly rhythm.** Sundays carry 32% fewer new cases than an average day, and Saturdays 19% fewer.
5. **The raw series needs cleaning.** It has 174 days with negative new cases (counts revised downwards) across 83 countries. They are treated as zero.

What this cannot say: reported cases undercount everywhere, by different amounts. Comparing countries needs testing, positivity and age in the same frame.
