# rbsim — Range-bid Batak / Batak / Oh Hell bot simulations
# rbsim — Aralıklı batak / Batak / Oh Hell bot simülasyonları

**Reports / Raporlar:** [REPORT.md](REPORT.md) (EN) · [RAPOR.md](RAPOR.md) (TR)
**Statistical tests / İstatistik testleri:** [analysis/inferential_tests.ipynb](analysis/inferential_tests.ipynb)

## Structure / Yapı

| Path / Yol | Content / İçerik |
|---|---|
| `src/ttsim.c` | Game engine, PIMC bots, bidding models (C) / Oyun motoru, PIMC botlar, ihale modelleri |
| `train_all.sh`, `train_specialists.sh` | Bot training → `models/*.bin` / Bot eğitimi |
| `run_all.sh` | 38 match configurations → `out/runs/` / 38 karşılaşma yapılandırması |
| `run_stats_study.sh` | Study A (independent) + Study B (paired) → `out/study_a/`, `out/study_b/` / Çalışma A (bağımsız) ve Çalışma B (eşleştirilmiş) |
| `analysis/analyze.py` | Match-simulation summaries and figures / Karşılaşma özetleri ve grafikler |
| `analysis/build_notebook.py` | Generates the test notebook / Test defterini üretir |
| `analysis/inferential_tests.ipynb` | All inferential tests, executed / Bütün çıkarımsal testler, çalıştırılmış hâliyle |
| `out/stats/all_tests.csv` | 133 test results in one table / 133 testin sonucu tek tabloda |

## Raw data / Ham veriler

Compressed raw outputs are in `data/` (`SHA256SUMS.txt` has the checksums). / Sıkıştırılmış ham çıktılar `data/` klasöründedir (`SHA256SUMS.txt` sağlama değerlerini içerir).

```bash
cd out
tar xzf ../data/round2_match_runs.tar.gz    # -> out/runs/      (Section 4 / Bölüm 4; not reproducible exactly / birebir üretilemez)
tar xzf ../data/round2_study_a_b.tar.gz     # -> out/study_a/, out/study_b/  (Section 5 / Bölüm 5)
```

## Run / Çalıştırma

```bash
gcc -O3 -march=native -o bin/ttsim src/ttsim.c -lm
./train_all.sh && ./train_specialists.sh      # ~20 min on 2 cores / 2 çekirdekte ~20 dk
./run_all.sh                                  # ~25 min
./run_stats_study.sh                          # ~7 min
python3 analysis/analyze.py
pip install statsmodels pingouin nbconvert ipykernel
python3 analysis/build_notebook.py
jupyter nbconvert --to notebook --execute --inplace analysis/inferential_tests.ipynb
```

## Statistical results at a glance / İstatistik sonuçlarına kısa bakış

α = 0.05, 95 % CI. Groups / Gruplar: **A** amateur / amatör · **M** mid / orta · **EB** Batak expert / batak uzmanı · **EO** Oh Hell expert / Oh Hell uzmanı · **E** both / ikisi birden · **Eh** range-bid Batak expert / aralıklı batak uzmanı.

| Test | Result (4 players) / Sonuç (4 kişi) |
|---|---|
| One-way ANOVA (score ~ group) / Tek yönlü ANOVA | F(5, 239,994) = 477.4, p < .001, η² = .010 |
| Welch ANOVA | F = 407.8, p < .001 |
| Kruskal–Wallis | H(5) = 12,406, p < .001, ε² = .052 |
| ANCOVA (+ high-card points, longest suit / + onör puanı, en uzun renk) | F = 485.1, p < .001; error variance −1.4 % / hata varyansı −%1,4 |
| Two-way ANOVA group × players / İki yönlü ANOVA grup × oyuncu sayısı | interaction / etkileşim: F = 10.6, p < .001, partial η² = .0001 |
| MANOVA (score, width, tricks, miss / puan, genişlik, el, sapma) | Pillai = .110, F = 1,361, p < .001 |
| MANCOVA | Pillai = .123, F = 1,521, p < .001 |
| χ² made bid × group / ihaleyi tutturma × grup | χ²(5) = 2,277, p < .001, V = .097 |
| χ² match win × group / maç kazanma × grup | χ²(5) = 726.6, p < .001, V = .191 |
| χ² width class × group / genişlik sınıfı × grup | χ²(10) = 19,894, p < .001, V = .204 |
| Welch t: E vs Eh | t = −5.80, p < .001, d = −0.04 |
| Welch t: A vs M | t = −23.38, p < .001, d = −0.17 |
| RM-ANOVA (paired, range-bid Batak) / Tekrarlı ölçümler ANOVA'sı (eşleştirilmiş, aralıklı batak) | F = 258.2, p < .001 (GG-corrected / GG düzeltmeli) |
| Two-way RM-ANOVA group × game / İki yönlü tekrarlı ölçümler ANOVA'sı grup × oyun | interaction / etkileşim: F(10, 199,990) = 11.5, p < .001 |
| Cochran's Q (made bid, paired / ihaleyi tutturma, eşleştirilmiş) | Q(5) = 1,431, p < .001 |

**EN.**
- Skill level separates the groups in every test: A < M < (EB ≈ EO ≈ E) ≤ Eh. The source of training matters much less.
- Training directly on range-bid Batak gives a small but consistent edge.
- Hand strength barely predicts score, so the game rewards estimation rather than luck.
- Effect sizes are small (η² ≈ .01) because most score variance comes from the cards dealt.

**TR.**
- Beceri düzeyi grupları bütün testlerde ayırmaktadır: A < M < (EB ≈ EO ≈ E) ≤ Eh. Eğitim alınan oyunun etkisi ise çok daha küçüktür.
- Doğrudan aralıklı batakta eğitilmek küçük ama tutarlı bir üstünlük sağlamaktadır.
- El gücü puanı neredeyse hiç yordamadığından oyun, şanstan çok tahmini ödüllendirmektedir.
- Etki büyüklükleri küçüktür (η² ≈ 0,01), çünkü puan varyansının büyük kısmı dağıtılan kartlardan kaynaklanmaktadır.

## Output files / Çıktı dosyaları

| File / Dosya | Content / İçerik |
|---|---|
| `out/summary.csv` | Match simulations: mean score, SD, rate of bids made, width / Karşılaşma simülasyonları: ortalama puan, SD, tutturma oranı, genişlik |
| `out/skill_gaps.csv`, `out/match_wins.csv` | Skill gaps (95 % CI) and match-win rates / Beceri farkları (%95 GA) ve maç kazanma oranları |
| `out/stats/study_a_*.csv` | Descriptives, Tukey, Games–Howell, planned contrasts / Betimsel istatistikler, Tukey, Games–Howell, planlı karşılaştırmalar |
| `out/stats/study_b_paired.csv` | Paired t / z tests / Eşleştirilmiş t ve z testleri |
| `out/stats/all_tests.csv` | All tests: statistic, df, p, effect size / Bütün testler: istatistik, sd, p, etki büyüklüğü |
