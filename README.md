# Range-Bidding Simulation

Monte Carlo simulation and statistical analysis of new rules for trick-taking card games in the Batak and Oh Hell family.

[Türkçe](README.tr.md)

## Question

In classic Oh Hell and Batak, players bid the number of tricks they will take as a single number. This project proposes *range bidding*, where the bid is an interval (e.g. 3–5), and tests:

- Which range widths do players choose, and does that choice keep the game tense?
- How much does range width change the chance of making the bid?
- How do the proposed rule modules (no forced ruff, free discard on a trump lead, blind hand size) change the game?

The full rules are in [`docs/rules_en.md`](docs/rules_en.md).

## Key findings (round one)

36,300 deals (104,800 bids) were simulated with rule-aware bots.

| Finding | Value |
| --- | --- |
| Most common width with free choice | 3 (62.7%, 95% CI [61.2, 64.4]) |
| Share of bids made (current formula) | 96.9%; all four players hit in 88% of deals |
| Increase in odds of hitting per width step | OR = 2.78 [2.71, 2.84] |
| Hit rate of a 0–0 bid on a suitable hand | 85.1% (other point bids 49.0%), p < 0.001 |
| Effect of Module 2 on the declarer's tricks | −0.31 tricks, p_Holm = 0.001 |
| Effect of Module 2 on all-pass deals in Batak | 4.08×, p < 0.001 |
| Effect of a ×2 declarer multiplier on failure | None (OR = 1.03, p = 0.65) |
| Engine validation (redeal probability) | Simulated 7.74%, exact 7.55%, p = 0.36 |

![Width and hit rate](reports/figures/en/f2_width_hit_rate.png)

The current formula turns out to be too generous: players crowd into widths 3–4 and hit almost every time. The full analysis is in [`reports/analysis_report_en.md`](reports/analysis_report_en.md).

## Round two: skill levels, pilot games and inferential tests

Round two ([`round2/`](round2/)) adds a C engine with search-based (PIMC) bots at three skill levels, the first pilot games with human players, and a full set of inferential tests. Report: [`round2/REPORT.md`](round2/REPORT.md) · tests: [`round2/analysis/inferential_tests.ipynb`](round2/analysis/inferential_tests.ipynb).

- **Pilot:** symmetric scoring encouraged wide "insurance" bids and passing. The rules were changed to a fixed −50 for a missed bid, a width cap of g ≤ 6, and 0 / −50 for a pass.
- **Skill:** skill level separates the bot groups in every test (A < M < experts ≤ range-bid expert; ANOVA F = 477, p < .001, η² = .010). Which game a bot learned from (Batak, Oh Hell or both) matters far less.
- **Luck vs. estimation:** hand strength barely predicts score (ANCOVA: error variance −1.4 %). The score depends on how accurately a hand is estimated, not on how strong it is.

![Round two group means](round2/out/figures/study_a_group_means.png)

## Method

- **Bots:** each player knows its own hand, deals the unseen cards at random 40 times to estimate its trick distribution, and bids the range with the highest expected score. During play it tries to win or lose tricks according to its target.
- **Dependence:** players in the same deal are not independent, so confidence intervals use a cluster bootstrap over deals and regression standard errors are cluster-robust.
- **Tests:** Rao-Scott corrected chi-square, cluster-robust logistic and Poisson regression, Fisher's exact test, paired t and Wilcoxon, Kruskal-Wallis, Brown-Forsythe; Holm correction for multiple comparisons.
- **Validation:** 10 unit tests and a comparison with an exactly computed redeal probability.

## Repository layout

```
src/            game engine (engine.py) and games (games.py)
experiments/    every round-one experiment, with fixed seeds
data/           raw results (game_a.csv, game_b.csv)
analysis/       01_statistical_analysis.ipynb, 02_figures.ipynb (comments in English and Turkish)
reports/        reports (EN and TR), stats.json, figures/en and figures/tr
tests/          unit tests for the rules
docs/           rules (EN and TR)
```

## Running

```bash
pip install -r requirements.txt
python experiments/run_experiments.py      # ~6 min on 2 cores, writes data/
cd analysis
jupyter nbconvert --to notebook --execute --inplace 01_statistical_analysis.ipynb   # reports/stats.json
jupyter nbconvert --to notebook --execute --inplace 02_figures.ipynb                # reports/figures/
cd ..
python -m pytest tests
```

The notebooks can also be opened and run cell by cell in Jupyter.

## Limitations

Bots do not try to break their opponents' bids, so hit rates at a real table are expected to be lower. The findings guide design decisions; exact values will be settled by pilot games.

## References

- Parlett, D. (1990). *The Oxford Guide to Card Games*. Oxford University Press.
- Parlett, D. (1991). *A History of Card Games*. Oxford University Press.
- McLeod, J. *Card Game Rules – pagat.com* (Rıfkı, Oh Hell, Exact Bidding Group).

## Author

Yusuf Onur Şimşek · [github.com/yusufosimsek](https://github.com/yusufosimsek)

License: MIT
