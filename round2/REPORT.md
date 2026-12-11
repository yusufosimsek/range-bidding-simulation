# Range-Bid Batak: Pilot Games, Bot Simulations and Inferential Tests

*Türkçe sürüm: [RAPOR.md](RAPOR.md)*

## 1. Purpose

Range-bid Batak is assessed in three steps:

1. **Pilot games:** the scoring problems that came up in pilot games with friends, and the corrections made to fix them.
2. **Bot simulations:** bots of different skill levels compared in Batak, Oh Hell and range-bid Batak.
3. **Inferential tests:** statistical tests of whether the source of a bot's training (Batak, Oh Hell, both, or range-bid Batak itself) changes how well it plays.

All tests use α = 0.05 and report 95 % confidence intervals.

## 2. Pilot games and scoring corrections

### 2.1 Game log

Two hands were played with 4 players in December 2026; a third hand was cancelled because of a misdeal.

**Rules used in the pilot:**

- Everyone bids a range [low, high]. A player who does not bid, or passes, is treated as having bid 5–13 (or the lowest bid). A nil bid (0–0) is allowed.
- Score: S = 10 × (13 − 2g), where g = high − low. Making the range gives +S; missing it gives −S.

The score sheet recorded each player's bid and width (g). A minus sign was written in front of the width when a bid was missed; bids with g ≥ 6 got no sign, because their score is negative in every case.

| Hand | Y | T | F | M |
|---|---|---|---|---|
| Cancelled | 0–0 | — | — | 0–0 |
| 1 | 5–7, missed | 5–13 (pass) | 5–13 (pass) | 5–13 (pass) |
| 2 | 7–8, missed | **8–13, made** | 5–8, missed | 5–8, missed |

Converted to points with S = 10 × (13 − 2g):

| Hand | Y | T | F | M |
|---|---|---|---|---|
| 1 | −90 | −30 | −30 | −30 |
| 2 | −110 | +30 | −70 | −70 |
| **Total** | **−200** | **0** | **−100** | **−100** |

The players got bored after two hands, so the game was stopped without a winner. The sheet shows three things:

- In hand 1, three players passed and received the default 5–13 range. With 13 tricks in total, the three could not all take at least 5, yet each scored the same fixed −30.
- In hand 2, only the player who bid a wide range (8–13) made the bid.
- Only one of the five narrow bids was made, and every total is zero or negative. Bots, by contrast, make more than 90 % of their bids. Narrow ranges therefore seem riskier for human players than for bots. A game that penalizes everyone in this way likely contributed to the players losing interest so quickly.

### 2.2 Problems observed

1. **Extra tricks inside the range earn nothing.** Taking 7 or 8 tricks on a 7–12 bid scores the same. This was kept on purpose rather than treated as a flaw: precision is rewarded through a narrower range, and a player can always take the risk of bidding an exact number. No bonus for extra tricks was added.
2. **Widening the range works as insurance.** Under symmetric scoring the penalty shrinks along with the reward. A player who would have bid 7–8 could bid 8–13 and cut the possible loss from −110 to −30. Widening stops being a costly risk and becomes a simple way to reduce variance.
3. **The score can go negative.** For g ≥ 7, S drops below zero; for example, 5–13 gives S = 10 × (13 − 16) = −30. Flipping the sign on a miss would turn this into +30, so the score was fixed at −30 whatever happened. That made such bids pointless.
4. **The automatic range for passing (5–13) is free insurance.**

### 2.3 Corrections

| Problem | Correction |
|---|---|
| Widening shrinks the penalty | Fixed **−50** on a miss, whatever the width |
| Negative S | Width capped at **g ≤ 6** |
| Free pass | A pass scores **0** if made and **−50** if missed |
| Extra tricks inside the range | Unchanged (deliberate design choice) |

Under the new scoring, S only sets the size of the reward; it no longer changes the penalty. The simulations (Section 4.4) confirm that the old scoring does push players toward wider ranges.

## 3. Method

### 3.1 Rules

| | 4 players | 3 players |
|---|---|---|
| Deck | 52 cards, 13 each | 2s removed, 48 cards, 16 each |
| Minimum Batak bid | 5 | 6 |

- **Batak:** The highest bidder chooses trumps. Players must follow suit, must beat the trick when they can, and must trump when void. A declarer who makes the bid scores the number of tricks taken; one who fails scores −bid. A defender who takes no tricks also scores −bid.
- **Oh Hell:** Played with a fixed hand size (13 or 16 cards). Everyone bids an exact number of tricks, and the last bidder may not make the total equal the hand size. A made bid scores 10 + bid; a missed bid scores 0.
- **Range-bid Batak:** Scored with the corrected rules in Section 2.3. The player with the highest lower bound chooses trumps. Play follows Batak's obligations; the exemption rule was not used.

### 3.2 Bots

All bots except group A choose cards with Monte Carlo search (PIMC). Unknown cards are dealt out at random, and each candidate card is played through to the end of the hand. For bidding, each bot learns from its own training games how many tricks it is likely to take, based on features of its hand: trump length, trump honours, and side aces and kings.

| Group | Play | Training |
|---|---|---|
| A (amateur) | heuristic rules, 20 % random moves | 20,000 range-bid Batak hands |
| M (mid) | PIMC, 3 sampled deals | 40,000 Batak + 40,000 Oh Hell |
| EB (Batak expert) | PIMC, 16 sampled deals | 80,000 Batak |
| EO (Oh Hell expert) | PIMC, 16 sampled deals | 80,000 Oh Hell |
| E (expert in both) | PIMC, 16 sampled deals | 80,000 Batak + 80,000 Oh Hell |
| Eh (range-bid expert) | PIMC, 16 sampled deals | 80,000 range-bid Batak |

### 3.3 Data sets

- **Match simulations (Section 4):** 38 configurations of uniform and mixed tables, 40,000 hands each.
- **Study A, independent samples (Section 5):** range-bid Batak only. Each table has one focal bot from the tested group, plus reference opponents from group M. Each group plays its own 40,000 hands, giving 6 groups × 2 table sizes = 480,000 focal hands.
- **Study B, paired (Section 5):** all six groups play **the same 20,000 deals** in each of the three games, giving 6 × 3 × 2 = 720,000 focal hands. The pairing was checked by confirming that each deal has identical covariates across groups.

**Dependent variables:** score; relative score (focal score minus the opponents' mean score); made / missed the bid; won the hand; won the 12-hand match; bid width; and miss distance (number of tricks outside the range).

**Covariates:** high-card points (A=4, K=3, Q=2, J=1) and longest-suit length.

## 4. Results I: Match simulations

### 4.1 Skill matters most in Oh Hell

![Skill gap](out/figures/skill_gap_by_game.png)

| Expert − amateur gap (SD units) | Batak | Oh Hell | Range-bid Batak |
|---|---|---|---|
| 4 players (E-M-A-A) | 0.18 | 0.32 | 0.23 |
| 3 players (E-M-A) | 0.28 | 0.52 | 0.14 |

### 4.2 Batak's obligations limit the value of deeper search

In Batak there is no difference between experts and mid-level bots (between −0.01 and +0.02 SD at 4 players). In Oh Hell, experts lead mid-level bots by 0.13–0.16 SD. Batak's rules leave few legal choices, so deeper search gains little. This is a good reason to test the exemption rule next.

### 4.3 Transfer vs. native training

In range-bid Batak, the expert trained on the game itself (Eh) beats the expert that transfers knowledge from Batak and Oh Hell (E). The difference is small but significant:

- **Match-win rate (4 players):** 0.30 for Eh vs. 0.20 for E.
- **Bid width:** Eh bids narrower ranges (mean g 2.15 vs. 2.53).

### 4.4 Scoring

![Bid width](out/figures/hybrid_width_old_vs_new.png)

| 4 experts | Mean g | Share of g ≥ 4 | Bids made |
|---|---|---|---|
| New scoring (−50) | 2.54 | 3.9 % | 92.8 % |
| Old scoring (symmetric) | 2.97 | 14.3 % | 95.2 % |

The old scoring roughly quadruples the share of wide bids, which confirms the insurance behaviour seen in the pilot. Under the new scoring, more than 95 % of bids fall at g = 2–3 and over 90 % of bids are made. The 10 × (H − 2g) curve does not reward narrow ranges enough.

## 5. Results II: Inferential tests

All tests are in `analysis/inferential_tests.ipynb`. All 133 results are exported to `out/stats/all_tests.csv`.

> **Note on sample size:** with 20,000–40,000 hands per group, even very small differences are significant. Every result is therefore read together with its effect size.

![Group means](out/figures/study_a_group_means.png)

### 5.1 Descriptive statistics (Study A, range-bid Batak)

| Group | 4 pl.: score [95 % CI] | Made | Mean g | 3 pl.: score [95 % CI] | Made | Mean g |
|---|---|---|---|---|---|---|
| A | 59.3 [58.8, 59.8] | 0.849 | 2.54 | 74.1 [73.5, 74.6] | 0.833 | 3.04 |
| M | 66.5 [66.1, 66.9] | 0.904 | 2.55 | 80.5 [80.0, 80.9] | 0.891 | 3.18 |
| EB | 70.7 [70.4, 71.1] | 0.933 | 2.52 | 86.1 [85.7, 86.5] | 0.928 | 3.17 |
| EO | 69.6 [69.2, 70.1] | 0.873 | 2.14 | 86.8 [86.3, 87.4] | 0.861 | 2.54 |
| E | 69.8 [69.4, 70.1] | 0.929 | 2.54 | 85.4 [85.0, 85.9] | 0.911 | 3.07 |
| Eh | **71.4** [71.0, 71.8] | 0.888 | 2.15 | **89.1** [88.6, 89.7] | 0.861 | 2.42 |

### 5.2 Assumption checks

- **Levene:** variances are not equal across groups (4 players W = 320.4; 3 players W = 925.7; p < .001). Welch ANOVA and Games–Howell are therefore reported as well.
- **Shapiro–Wilk:** normality is rejected on 5,000-hand subsamples. This is expected, because scores take only a few distinct values. With N = 40,000 per group, however, the sampling distribution of each mean is normal by the central limit theorem. The non-parametric Kruskal–Wallis test is also reported.

### 5.3 One-way ANOVA, Welch ANOVA and Kruskal–Wallis

| Test | 4 players | 3 players |
|---|---|---|
| ANOVA | F(5, 239,994) = 477.4, p < .001, η² = .010, ω² = .010 | F = 474.5, p < .001, η² = .010 |
| Welch ANOVA | F(5, 111,678) = 407.8, p < .001 | F(5, 111,585) = 408.6, p < .001 |
| Kruskal–Wallis | H(5) = 12,406, p < .001, ε² = .052 | H(5) = 23,979, p < .001, ε² = .100 |

Every test finds a significant difference between groups, but group explains only about 1 % of score variance. Most of the variance comes from the cards dealt. The effect is larger in the rank-based test, which shows that the difference lies in typical hands rather than in extreme ones.

**Post-hoc comparisons (Games–Howell):** 13 of the 15 pairs differ significantly at each table size. The pairs that do not differ are EB–Eh and EO–E at 4 players, and EB–EO and EB–E at 3 players. Tukey HSD gives the same picture (`out/stats/study_a_tukey.csv`).

### 5.4 Planned contrasts: Welch t and two-proportion z tests

Contrasts are Bonferroni-corrected (α/6 = .0083). d is Cohen's effect size.

| Contrast | 4 pl.: t (d) | 3 pl.: t (d) | Difference in bids made (4 / 3 pl.) |
|---|---|---|---|
| E − Eh | −5.80*** (−0.04) | −10.34*** (−0.07) | +0.041*** / +0.050*** |
| EB − EO | 3.81*** (0.03) | −2.10, n.s. (−0.01) | +0.060*** / +0.067*** |
| E − EB | −3.85*** (−0.03) | −2.28, n.s. (−0.02) | −0.004, n.s. / −0.017*** |
| E − EO | 0.57, n.s. | −3.89*** (−0.03) | +0.056*** / +0.050*** |
| M − E | −12.49*** (−0.09) | −15.49*** (−0.11) | −0.025*** / −0.020*** |
| A − M | −23.38*** (−0.17) | −17.47*** (−0.12) | −0.055*** / −0.058*** |

\*\*\* p < .001 after Bonferroni correction.

A z-test for means requires a known population variance. No such variance is known here, so means are compared with t-tests. The z-test is used only for proportions, where the variance is fixed by H₀ (p₀(1 − p₀)/n).

**One-sample z-test:** every group's hand-win rate is significantly above 1/n (p < .001). This happens because ties count as wins (players who make the same range can earn the same score). The relevant baseline is therefore the rate for group M (0.498 at 4 players).

### 5.5 Chi-square tests of independence

| Categorical outcome × group | 4 players | 3 players |
|---|---|---|
| Made / missed the bid | χ²(5) = 2,277, V = .097 | χ²(5) = 2,400, V = .100 |
| Won / lost the hand | χ²(5) = 10,422, V = .208 | χ²(5) = 2,934, V = .111 |
| Won / lost the 12-hand match | χ²(5) = 726.6, V = .191 | χ²(5) = 689.5, V = .186 |
| Bid-width class (≤2 / 3 / ≥4) | χ²(10) = 19,894, V = .204 | χ²(10) = 63,946, V = .365 |

All p < .001. Bid width shows the strongest association with group, a medium-to-large effect. The adjusted standardized residuals show that Eh and EO bid narrow ranges (g ≤ 2), while A, M, EB and E bid g = 3 and wider.

### 5.6 ANCOVA: controlling for hand strength

| | 4 players | 3 players |
|---|---|---|
| Group effect | F(5, 239,992) = 485.1, p < .001, partial η² = .010 | F = 482.0, p < .001, partial η² = .010 |
| High-card points | F = 1.12, p = .289, n.s. | F = 1,363, p < .001 |
| Longest suit | F = 3,479, p < .001 | F = 3,089, p < .001 |
| Reduction in error variance | 1.4 % | 1.8 % |

The covariates reduce error variance by only 1.4–1.8 %. At 4 players, high-card points do not predict score at all. This matters for game design: because players set their bid to fit their hand, strong cards do not translate into a high score. **What decides the score is not how strong the hand is, but how accurately that strength is estimated.**

### 5.7 Two-way ANOVA: group × table size

After standardizing scores within each table size, the group effect is F(5, 479,988) = 941.3 (p < .001, partial η² = .010). The interaction is significant, F(5, 479,988) = 10.6 (p < .001), but negligible in size (partial η² = .0001). The ranking of groups is largely the same at 3 and 4 players, although EO moves up at 3 players.

### 5.8 MANOVA and MANCOVA

The dependent variables are score, bid width, tricks taken and miss distance.

| | 4 pl.: Pillai (F) | Wilks λ | 3 pl.: Pillai (F) | Wilks λ |
|---|---|---|---|---|
| MANOVA | .110 (F = 1,361) | .891 | .218 (F = 2,765) | .785 |
| MANCOVA (+ high-card points, longest suit) | .123 (F = 1,521) | .879 | .241 (F = 3,073) | .764 |

All p < .001. The groups' outcome profiles separate much more clearly than the single ANOVAs suggest (Pillai .11–.24). The separation comes from playing style, not just score: narrow, risky bidding versus wide, safe bidding. Adding the covariates shrinks the error matrix and strengthens the group effect. High-card points strongly predict the multivariate profile (Pillai .37–.41), because they drive the number of tricks taken.

### 5.9 Paired observations (Study B)

**One-way repeated-measures ANOVA** (Greenhouse–Geisser corrected; ε = .95–1.00) and **Friedman test:**

| Game | 4 pl.: F (partial η²) | Friedman W | 3 pl.: F (partial η²) | Friedman W |
|---|---|---|---|---|
| Batak | 293.4 (.006) | .013 | 567.5 (.013) | .033 |
| Oh Hell | 254.1 (.010) | .009 | 483.1 (.019) | .020 |
| Range-bid Batak | 258.2 (.008) | .041 | 204.3 (.006) | .101 |

All p < .001.

**Two-way repeated-measures ANOVA (group × game):**

- Group effect: F = 759.9 at 4 players and F = 1,111.4 at 3 players (p < .001).
- **Interaction:** F(10, 199,990) = 11.5 at 4 players (p < .001, partial η² = .0002); F = 64.7 at 3 players (p < .001, partial η² = .0013).

How much a group leads by depends on the game. Mean relative scores at 4 players:

| | A | M | EB | EO | E | Eh |
|---|---|---|---|---|---|---|
| Batak | −0.55 | 0.00 | 0.23 | 0.37 | 0.15 | 0.43 |
| Oh Hell | −1.07 | 0.02 | 1.06 | 0.86 | 0.86 | 1.04 |
| Range-bid Batak | −7.59 | −0.11 | 3.88 | 3.27 | 3.14 | 4.27 |

**Paired t-tests (range-bid Batak, Bonferroni):**

| Contrast | 4 pl.: t (dz) | 3 pl.: t (dz) |
|---|---|---|
| E − Eh | −2.89* (−0.02) | −5.77*** (−0.04) |
| EB − EO | 1.50, n.s. | −3.32** (−0.02) |
| E − EB | −2.23, n.s. | −2.91* (−0.02) |
| E − EO | −0.32, n.s. | −5.78*** (−0.04) |
| M − E | −9.18*** (−0.06) | −10.09*** (−0.07) |
| A − M | −18.00*** (−0.13) | −10.75*** (−0.08) |

\* p < .0083; \*\* p < .001; \*\*\* p < .0001.

**Cochran's Q and McNemar (made / missed the bid):** the rate of bids made differs across the six groups in every game (Q(5) = 1,292–2,473, p < .001). In the McNemar tests, E and EB differ only at 3 players; at 4 players their difference is not significant (p = .39). All other pairs differ significantly.

### 5.10 What the tests show together

1. **Skill level is the main separator.** The order A < M < (EB ≈ EO ≈ E) ≤ Eh holds in every design. The biggest step is from amateur to mid (d ≈ 0.12–0.17), followed by mid to expert (d ≈ 0.06–0.11).
2. **The training source matters much less.** Differences among EB, EO and E are either not significant or at d ≈ 0.02–0.04. Training on both games (E) did not beat the single-game experts. A likely reason is that the bidding model is simple and averages what it learns from the two sources.
3. **Direct experience with range-bid Batak gives a small but consistent edge.** Eh beats E in every design (d ≈ 0.02–0.07). It does so with narrower ranges and a lower rate of bids made, so what it learns from this game in particular is when taking a risk pays off.
4. **EB and EO reach the same score by different routes.** EO bids narrow and takes risks (87 % of bids made); EB bids wide and plays safe (93 % made). Chi-square and MANOVA both show this difference in style clearly.
5. **Hand strength barely decides the score** (ANCOVA). Range-bid Batak works more as a game of estimation than a game of luck.

## 6. Overall conclusion

The findings suggest that range-bid Batak is easy to pick up for players experienced in Batak, Oh Hell or both. Expert bots playing with knowledge transferred from those games had never played range-bid Batak, yet they clearly beat the amateur and mid-level bots and trailed the expert trained on the game itself by only a small margin. Hand strength barely predicts score: being dealt good cards gives no advantage, and the score depends on how accurately the hand is estimated. In this respect the game rests on reasoning and estimation and rewards experience. Its luck comes not from being dealt good cards but from uncertainty about how the cards will fall at the table, so differences in skill show up over long matches rather than in a single hand. Because these findings come from bots, they still need to be tested with human players in pilot games.

## 7. Next steps

1. Test scoring curves that reward narrow ranges more generously, such as 10·H/(g + 1). A target of 60–75 % bids made could be set.
2. Test the exemption rule with the same design, and check whether the gap between experts and mid-level bots grows.
3. Add the pilot score sheets and compare human players' range widths with the bots'.

## 8. Limitations

- Bots are not models of human behaviour. Because of information-set problems, PIMC does not fully reproduce real experts.
- The bidding model relies on simple features. This may make the training source look less important than it is.
- Seeds were not fixed for the match simulations in Section 4. They are fixed for Section 5 onward.
- The pilot observations come from two hands, which is not enough for quantitative inference.
- The raw data are stored, compressed, in `data/`. The Section 4 data (`round2_match_runs.tar.gz`) were generated without fixed seeds, so this archive is the only source for them. The Section 5 data (`round2_study_a_b.tar.gz`) can also be regenerated with the same seeds using `run_stats_study.sh`.
