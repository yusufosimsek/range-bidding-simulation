# Range-Bidding Simulation: Statistical Analysis of Round One

Turkish version: [analysis_report_tr.md](analysis_report_tr.md).

## 1. Aim

This report examines the first Monte Carlo round of the range-bidding rules proposed for the Batak and Oh Hell family of trick-taking games. Outcomes are first summarised descriptively; the findings that drive design decisions are then tested formally. All numbers are produced by `analysis/01_statistical_analysis.ipynb` and stored in `reports/stats.json`.

Terminology: in *range bidding* a player bids an interval of tricks [a, b] instead of a single number; *width* g = b − a. The *declarer* is the player who chooses trumps. *Game A* is range-bidding Oh Hell (no auction, the declarer rotates); *Game B* is range-bidding Batak (the declarer is decided by an auction).

## 2. Data and method

**Data.** 36,300 deals were simulated: 28,300 deals and 104,800 bids of Game A and 8,000 deals of Game B, in four experiments:

| Experiment | Content | Deals |
| --- | --- | --- |
| E1 | Forced range width (g = 0–6), 4 and 3 players | 16,800 |
| E2 | Game A, five module sets, free choice and forced g = 1 | 8,000 |
| E3 | Game B, five module sets × declarer multiplier (×1, ×2) | 8,000 |
| E4 | Module 4 blind version, number of tricks k = 1–13 | 3,500 |

**Bots.** Each player estimates its trick distribution by knowing its own hand and dealing the unseen cards at random 40 times. It then bids the range with the highest expected score under that distribution. During play bots aim at their target: below the range they try to win tricks, inside or above it they try to lose them.

**Correcting for dependence.** Players in the same deal share one shuffle, so observations are not independent. Confidence intervals therefore use a cluster bootstrap over deals (2,000 replicates), and regression standard errors are cluster-robust. Chi-square tests are corrected with the Rao-Scott design effect, and multiple comparisons use Holm's method. Significance level α = 0.05.

**Engine validation.** The dealing mechanism is checked against a probability that can be computed exactly (H9), and the trick-play rules are covered by 10 unit tests (`tests/`).

## 3. Descriptive results

![Width choice](figures/en/f1_width_choice.png)

With free choice (Game A, base rules, 3,200 bids), 62.7% of bids had width 3 and 32.6% width 4. Widths 2 and 5 together stayed below 5%, and no point bid was chosen. 96.9% of bids were made, and all four players hit in 88% of deals.

![Width and hit rate](figures/en/f2_width_hit_rate.png)

When players were forced to bid a given width, the 4-player hit rate rose from 49.4% for a point bid to 90.6% at width 2 and 97.8% at width 4. With 3 players the same values were 37.7%, 83.8% and 97.6%.

| Game B (base rules) | ×1 | ×2 |
| --- | --- | --- |
| Declarer failure rate | 21.0% | 19.1% |
| Declarer mean score | +64.2 | +137.7 |
| Opponent mean score | +23.8 | +23.8 |
| All-pass redeals per 100 deals | 7.1 | 6.0 |

## 4. Inferential tests

| | Hypothesis | Test | Result | Decision |
| --- | --- | --- | --- | --- |
| H1 | With free choice widths are not evenly spread; width 3 is the mode | Rao-Scott χ², cluster bootstrap | χ²(3) = 3,340, p < 0.001; p₃ − p₄ 95% CI [27.2, 33.2] points | Supported |
| H1b | The declarer role changes the chosen width | Cluster-robust OLS | β = 0.02 tricks, p = 0.33 | Not supported |
| H2 | Wider ranges are hit more often | Cluster-robust logistic regression | OR = 2.78 per width step [2.71, 2.84], p < 0.001 | Supported |
| H3 | A 0–0 bid is hit more often than other point bids | Fisher's exact test, cluster-robust logit | 85.1% (n = 47) vs 49.0%; OR = 5.57 [2.49, 12.46], p < 0.001 | Supported |
| H4 | In Game A the declarer is at a disadvantage | Paired t, Wilcoxon | Score gap −8.2 [−11.7, −4.7], t(799) = −4.63, p < 0.001; d_z = −0.16; Wilcoxon p = 0.054 | Weakly supported |
| H5 | Module 2 reduces the declarer's tricks | Kruskal-Wallis, Welch t + Holm | H = 37.2, p < 0.001; M2: −0.31 tricks (p_Holm = 0.001); M1: no effect (p_Holm = 0.58) | Supported |
| H6 | A ×2 declarer multiplier changes the failure rate | Logistic regression (module-adjusted) | OR = 1.03 [0.92, 1.15], p = 0.65 | Not supported |
| H7 | Module 2 makes all-pass deals more frequent in Batak | Poisson regression | Rate ratio = 4.08 [3.52, 4.74], p < 0.001 | Supported |
| H8 | In the blind version, fewer tricks mean lower score volatility | Brown-Forsythe, Spearman | W = 37.3, p < 0.001; ρ = 1.00 (7 points) | Supported |
| H9 | The simulated redeal rate matches the exact probability | Binomial test | 4 players: 7.74% [7.35, 8.14] vs exact 7.55%, p = 0.36; 3 players: p = 0.75 | Consistent |

### 4.1 Width choice (H1)

The null hypothesis of equal shares is clearly rejected. The share of width 3 (62.7%, CI [61.2, 64.4]) is significantly higher than that of width 4 (32.6%, CI [31.0, 34.2]); together they account for 95.3% of bids. The declarer's mean width (3.32) does not differ from the other players' (3.30). Under the current formula, 10 · (n − g), the extra reward for a narrower range does not make up for the lost hit probability.

### 4.2 Width and hit rate (H2)

In the logistic model every additional step of width multiplies the odds of hitting by 2.78. Hitting is 1.62 times as likely in odds terms with 4 players as with 3 (CI [1.54, 1.71]). The declarer role has no effect on hitting in this experiment (OR = 1.00, p = 0.91). A model with width as a category fits better than the linear-logit model (LR χ²(5) = 54.2, p < 0.001), so the per-width rates in Section 3 are the primary result.

### 4.3 The 0–0 bid (H3)

In the 47 cases where a suitable hand bid 0–0, the hit rate was 85.1% (Clopper-Pearson CI [71.7, 93.8]), against 49.0% for other point bids. The difference holds despite the must-overtake rule. Because 0–0 is only chosen when the hand suits it, the finding should be read as "0–0 on a suitable hand is reliable", not "taking zero tricks is easy".

### 4.4 The declarer's position (H4)

In Game A the declarer trails by 8.2 points per deal on average. The effect is small (d_z = −0.16) and borderline under the distribution-free Wilcoxon test (p = 0.054). The declarer takes 2.05 more tricks than the others, but the spread of its trick count is not wider (SD 1.82 vs 1.84, Brown-Forsythe p = 0.27). 48 of the declarer's 49 misses came from exceeding the upper bound. The disadvantage therefore comes not from uncertainty but from the fact that a player holding the trumps cannot avoid extra tricks.

### 4.5 Module effects (H5)

![Modules](figures/en/f3_module_declarer_tricks.png)

The module sets changed the declarer's tricks significantly. Relative to the base rules, Module 2 lowered them by 0.31, and by 0.39 together with Module 1 (Holm-adjusted p = 0.001 and < 0.001). Module 1 alone had no effect. With Module 3 added, the declarer's tricks returned to the base level (+0.10, p_Holm = 0.58), while the hit rate fell the most in this set (OR = 0.32, p < 0.001). Module 2 weakens trump-drawing; Module 3 makes the game less predictable.

### 4.6 Game B: multiplier and all-pass deals (H6, H7)

Doubling the declarer's score changed neither the failure rate (OR = 1.03, p = 0.65) nor the chosen width (Mann-Whitney p = 0.45). It only enlarges the declarer's share: even at ×1 the declarer scores 2.79 times as much as an opponent. ×1 is therefore kept.

With Module 2, all-pass deals became 4.08 times as frequent (from 6.6 to 26.5 per 100 deals). The apparent reducing effect of Module 3 (rate ratio 0.38) cannot be interpreted on its own, since in this design Module 3 only appears together with Module 2.

### 4.7 Blind hand size (H8)

![Blind version](figures/en/f4_blind_k_volatility.png)

The standard deviation of a player's score rose from 6.1 at k = 1 to 37.1 at k = 13, and equality of variances is rejected (Brown-Forsythe p < 0.001). The prediction that a leading player can protect the lead by choosing short hands is confirmed. Relative to the maximum score (10k) the relation is not monotone (0.61 at k = 1, 0.20 at k = 9, 0.29 at k = 13): short hands have low absolute but high relative volatility.

### 4.8 Engine validation (H9)

The probability that some player holds no Jack, Queen or King was computed exactly by inclusion–exclusion: 7.55% with 4 players and 1.82% with 3. The simulated rates (7.74% and 1.77%) cannot be distinguished from these values (p = 0.36 and 0.75), so the dealing mechanism is taken to work correctly.

## 5. Conclusion

Round one shows statistically that the current range formula is too generous: players crowd into widths 3–4 and hit almost every time. A narrowness factor needs to be added to the formula; this correction was tested in round two. Module 2 was confirmed to weaken trump-drawing but was found to stall the Batak auction. A ×2 declarer multiplier was found unnecessary.

## 6. Limitations

- Bots play towards their own targets but do not try to break opponents' bids. Hit rates at a real table are expected to be lower.
- Trick estimates assume everyone plays to win tricks, which makes low bids (especially 0–0) rarely chosen.
- Trump choice, card exchange and auction strategies follow simple rules.
- The findings guide design decisions; exact values will be settled by pilot games.
