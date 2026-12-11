"""inferential_tests.ipynb defterini üretir (hücre içerikleri burada tanımlıdır).

    python3 analysis/build_notebook.py
    jupyter nbconvert --to notebook --execute --inplace analysis/inferential_tests.ipynb
"""
import nbformat as nbf

C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# Inferential tests — range-bid Batak bot groups / Çıkarımsal testler — aralıklı batak bot grupları

**EN.** This notebook tests whether bot groups that differ in *what they were trained on* and *how deeply they search* score differently in range-bid Batak (and, in the paired study, in Batak and Oh Hell). Significance level α = 0.05; all intervals are 95 %.

**TR.** Bu defterde, *hangi oyunda eğitildiği* ve *ne kadar derin arama yaptığı* bakımından farklılaşan bot gruplarının aralıklı batakta (eşleştirilmiş çalışmada ayrıca batak ve Oh Hell'de) farklı puan alıp almadığı test edilmektedir. Anlamlılık düzeyi α = 0,05'tir, bütün aralıklar %95'liktir.

| Group / Grup | Play / Oyun | Training / Eğitim |
|---|---|---|
| A | heuristic, 20 % random / sezgisel, %20 rastgele | 20k range-bid Batak / aralıklı batak |
| M | PIMC, 3 worlds / 3 olası dağılım | 40k Batak + 40k Oh Hell |
| EB | PIMC, 16 worlds | 80k Batak |
| EO | PIMC, 16 worlds | 80k Oh Hell |
| E | PIMC, 16 worlds | 80k Batak + 80k Oh Hell |
| Eh | PIMC, 16 worlds | 80k range-bid Batak / aralıklı batak |

**Design / Tasarım.** Each table = 1 focal bot of the tested group + reference opponents (group M). / Her masada incelenen gruptan 1 odak bot ve referans rakipler (M) bulunur.

* **Study A (independent samples / bağımsız örneklem):** range-bid Batak only, each group plays its own 40 000 deals. → t, z (proportions / oranlar), χ², ANOVA, Welch ANOVA, Kruskal–Wallis, ANCOVA, two-way ANOVA, MANOVA, MANCOVA.
* **Study B (paired / eşleştirilmiş):** all groups play the *same* 20 000 deals in all three games. → paired t, repeated-measures ANOVA (one- and two-way), Friedman, Cochran's Q, McNemar.

**Note on N / N hakkında not.** With tens of thousands of hands, very small differences become significant. Effect sizes (η², ω², d, Cramér's V) are therefore reported alongside every p value. / On binlerce elde çok küçük farklar bile anlamlı çıkar. Bu nedenle her p değerinin yanında etki büyüklüğü verilmiştir.
""")

code(r"""
import glob, os, warnings
import numpy as np, pandas as pd
import scipy.stats as st
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.weightstats import ztest
from statsmodels.multivariate.manova import MANOVA
from statsmodels.stats.contingency_tables import mcnemar, cochrans_q
import pingouin as pg
warnings.filterwarnings("ignore")
pd.set_option("display.width", 160, "display.max_columns", 30, "display.precision", 4)

ROOT = os.path.abspath("..") if os.path.basename(os.getcwd()) == "analysis" else os.getcwd()
OUT = os.path.join(ROOT, "out", "stats"); os.makedirs(OUT, exist_ok=True)
GROUPS = ["A", "M", "EB", "EO", "E", "Eh"]
ALPHA = 0.05
RESULTS = []   # rapora aktarılan özet satırlar / summary rows exported to the report

def log(study, n, test, effect, stat, df, p, es_name="", es=np.nan, note=""):
    RESULTS.append(dict(study=study, players=n, test=test, effect=effect, statistic=stat, df=df,
                        p=p, significant=bool(p < ALPHA), effect_size_name=es_name, effect_size=es, note=note))

def prep(path_glob):
    rows = []
    for f in sorted(glob.glob(path_glob)):
        game, n, grp = os.path.basename(f)[:-4].split("_")
        d = pd.read_csv(f)
        d["game"], d["n"] = game, int(n[0])
        opp = d[d.slot != 0].groupby("hand").score
        foc = d[d.slot == 0].copy()
        foc["group"] = grp
        foc["opp_mean"] = foc.hand.map(opp.mean())
        foc["opp_max"] = foc.hand.map(opp.max())
        foc["rel_score"] = foc.score - foc.opp_mean
        foc["win_hand"] = (foc.score >= foc.opp_max).astype(int)          # kazandı / kaybetti (el)
        # 12 ellik maç: odak botun toplamı rakiplerin her birinden yüksek ya da eşitse "kazandı"
        d["match"] = d.hand // 12
        tot = d.groupby(["match", "slot"]).score.sum().unstack()
        mwin = (tot[0] >= tot.drop(columns=0).max(axis=1)).astype(int)
        foc["match_win"] = foc.hand.map(lambda h: mwin.get(h // 12, np.nan))
        foc["width"] = foc.hi - foc.lo
        if game == "hybrid":
            foc["success"] = ((foc.tricks >= foc.lo) & (foc.tricks <= foc.hi)).astype(int)
            foc["miss"] = np.maximum(foc.lo - foc.tricks, 0) + np.maximum(foc.tricks - foc.hi, 0)
        elif game == "ohell":
            foc["success"] = (foc.tricks == foc.lo).astype(int)
            foc["miss"] = (foc.tricks - foc.lo).abs()
        else:
            foc["success"] = np.where(foc.declarer == 1, foc.tricks >= foc.lo, foc.tricks > 0).astype(int)
            foc["miss"] = np.where(foc.declarer == 1, np.maximum(foc.lo - foc.tricks, 0), (foc.tricks == 0).astype(int))
        rows.append(foc)
    out = pd.concat(rows, ignore_index=True)
    out["group"] = pd.Categorical(out.group, GROUPS)
    return out

A = prep(os.path.join(ROOT, "out", "study_a", "*.csv"))
B = prep(os.path.join(ROOT, "out", "study_b", "*.csv"))
print("Study A focal hands:", len(A), "| Study B focal hands:", len(B))
A.groupby(["n", "group"], observed=True).size().unstack()
""")

md(r"""
## 1. Descriptive statistics / Betimsel istatistikler (Study A)
Mean score with 95 % t-interval, success rate (made the range), hand-win and match-win rates. / Ortalama puan ve %95 t-aralığı, ihale başarı oranı (aralığı tutturma), el ve maç kazanma oranları.
""")
code(r"""
def ci_t(x):
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(len(x))
    h = se * st.t.ppf(0.975, len(x) - 1)
    return pd.Series({"mean": m, "ci_low": m - h, "ci_high": m + h})

desc = []
for (n, g), x in A.groupby(["n", "group"], observed=True):
    c = ci_t(x.score)
    desc.append(dict(n=n, group=g, N=len(x), score_mean=c["mean"], ci_low=c.ci_low, ci_high=c.ci_high,
                     score_sd=x.score.std(), rel_score=x.rel_score.mean(), success=x.success.mean(),
                     width=x.width.mean(), win_hand=x.win_hand.mean(), match_win=x.match_win.mean()))
desc = pd.DataFrame(desc); desc.to_csv(os.path.join(OUT, "study_a_descriptives.csv"), index=False)
desc.round(3)
""")

md(r"""
## 2. Assumption checks / Varsayım kontrolleri
* **Levene** (median-centred) for equal variances / varyans homojenliği.
* **Shapiro–Wilk** on a random 5 000-hand subsample per group (the test is not defined for N > 5 000 and would reject trivially) plus skewness and kurtosis. With N = 40 000 per group the sampling distribution of the mean is normal by the central limit theorem, so the parametric tests remain valid; non-parametric and variance-robust versions are reported as well. / Grup başına rastgele 5.000 ellik alt örneklemde Shapiro–Wilk testi uygulanmış, çarpıklık ve basıklık da verilmiştir. Grup başına N = 40.000 olduğundan merkezî limit teoremi gereği ortalamanın örneklem dağılımı normaldir, bu yüzden parametrik testler geçerliliğini korur. Parametrik olmayan ve varyansa dayanıklı sürümler de ayrıca raporlanmıştır.
""")
code(r"""
rng = np.random.default_rng(1)
for n in [4, 3]:
    a = A[A.n == n]
    lev = st.levene(*[a[a.group == g].score for g in GROUPS], center="median")
    log("A", n, "Levene", "variance(score) by group", lev.statistic, "5", lev.pvalue)
    print(f"n={n}  Levene W={lev.statistic:.2f}, p={lev.pvalue:.3g}")
    for g in GROUPS:
        x = a[a.group == g].score.values
        sw = st.shapiro(rng.choice(x, min(5000, len(x)), replace=False))
        print(f"   {g:3s} Shapiro W={sw.statistic:.3f} p={sw.pvalue:.2g}  skew={st.skew(x):.2f}  kurt={st.kurtosis(x):.2f}")
""")

md(r"""
## 3. One-way ANOVA, Welch ANOVA, Kruskal–Wallis / Tek yönlü ANOVA, Welch ANOVA, Kruskal–Wallis
H₀: all six group means of the focal score are equal. / H₀: altı grubun ortalama puanları eşittir.
""")
code(r"""
for n in [4, 3]:
    a = A[A.n == n]
    fit = smf.ols("score ~ C(group)", data=a).fit()
    tab = anova_lm(fit, typ=2)
    ss_b, ss_e, df_b, df_e = tab.sum_sq.iloc[0], tab.sum_sq.iloc[1], tab.df.iloc[0], tab.df.iloc[1]
    eta2 = ss_b / (ss_b + ss_e); msw = ss_e / df_e
    omega2 = (ss_b - df_b * msw) / (ss_b + ss_e + msw)
    log("A", n, "One-way ANOVA", "score ~ group", tab.F.iloc[0], f"{int(df_b)}, {int(df_e)}", tab["PR(>F)"].iloc[0], "eta²", eta2, f"omega²={omega2:.4f}")
    w = pg.welch_anova(data=a, dv="score", between="group")
    log("A", n, "Welch ANOVA", "score ~ group", w.F.iloc[0], f"{w.ddof1.iloc[0]:.0f}, {w.ddof2.iloc[0]:.0f}", w["p_unc"].iloc[0] if "p_unc" in w else w["p-unc"].iloc[0], "eta²", w.np2.iloc[0])
    kw = st.kruskal(*[a[a.group == g].score for g in GROUPS])
    N = len(a); eps2 = (kw.statistic - len(GROUPS) + 1) / (N - len(GROUPS))
    log("A", n, "Kruskal–Wallis", "score ~ group", kw.statistic, "5", kw.pvalue, "epsilon²", eps2)
    print(f"--- {n} players ---"); print(tab); print(f"eta²={eta2:.4f}  omega²={omega2:.4f}"); print(w); print(kw)
""")

md(r"""
## 4. Post-hoc comparisons / Çoklu karşılaştırmalar
Tukey HSD (assumes equal variances) and Games–Howell (does not). / Tukey HSD (eşit varyans varsayar) ve Games–Howell (varsaymaz).
""")
code(r"""
posthoc = []
for n in [4, 3]:
    a = A[A.n == n]
    tk = pairwise_tukeyhsd(a.score, a.group.astype(str), alpha=ALPHA)
    t = pd.DataFrame(tk.summary().data[1:], columns=tk.summary().data[0]); t["n"] = n; t["method"] = "Tukey HSD"
    gh = pg.pairwise_gameshowell(data=a, dv="score", between="group"); gh["n"] = n
    posthoc.append(t)
    print(f"--- {n} players: Tukey HSD ---"); print(t.to_string(index=False))
    print(f"--- {n} players: Games–Howell ---"); print(gh[["A", "B", "diff", "se", "T", "df", "pval", "hedges"]].round(4).to_string(index=False))
    gh.to_csv(os.path.join(OUT, f"study_a_gameshowell_{n}p.csv"), index=False)
pd.concat(posthoc).to_csv(os.path.join(OUT, "study_a_tukey.csv"), index=False)
""")

md(r"""
## 5. Planned contrasts: Welch t-tests and z-tests / Planlı karşılaştırmalar: Welch t ve z testleri
Six theory-driven contrasts, Bonferroni-corrected (α/6 ≈ 0.0083). / Kurama dayalı altı karşılaştırma, Bonferroni düzeltmeli (α/6 ≈ 0,0083).

| Contrast | Question / Soru |
|---|---|
| E vs Eh | transfer vs native training / aktarım mı, doğrudan eğitim mi |
| EB vs EO | which source game transfers better / hangi oyun daha iyi aktarılıyor |
| E vs EB | does adding Oh Hell help / Oh Hell eklemek katkı sağlıyor mu |
| E vs EO | does adding Batak help / batak eklemek katkı sağlıyor mu |
| M vs E | search depth + data / arama derinliği + veri |
| A vs M | amateur (native) vs mid (transfer) / amatör (doğrudan) ve orta (aktarım) |

* **t-test:** Welch two-sample on mean score; Cohen's d; 95 % CI of the difference. / Ortalama puan için Welch iki örneklem testi.
* **z-test (proportions):** two-proportion z on success rate and hand-win rate. / Başarı ve el kazanma oranları için iki oran z testi.

**Why no z-test for means? / Ortalamalar için neden z testi yok?** A z-test for means requires a known population variance. No such variance is known here, so means are compared with t-tests. The z-test is used only for proportions, where the variance is fixed by H₀ (p₀(1 − p₀)/n). / Ortalamalar için z testi, anakütle varyansının bilinmesini gerektirir. Bu çalışmada bilinen bir varyans bulunmadığından ortalamalar t testiyle karşılaştırılmıştır. z testi yalnızca varyansın H₀ tarafından belirlendiği (p₀(1 − p₀)/n) oran testlerinde uygulanmıştır.
""")
code(r"""
CONTRASTS = [("E", "Eh"), ("EB", "EO"), ("E", "EB"), ("E", "EO"), ("M", "E"), ("A", "M")]
BONF = ALPHA / len(CONTRASTS)
rows = []
for n in [4, 3]:
    a = A[A.n == n]
    for g1, g2 in CONTRASTS:
        x, y = a[a.group == g1].score, a[a.group == g2].score
        t = st.ttest_ind(x, y, equal_var=False)
        ci = t.confidence_interval(0.95)
        d = pg.compute_effsize(x, y, eftype="cohen")
        s1, s2 = a[a.group == g1].success, a[a.group == g2].success
        zs, ps = proportions_ztest([s1.sum(), s2.sum()], [len(s1), len(s2)])
        w1, w2 = a[a.group == g1].win_hand, a[a.group == g2].win_hand
        zw, pw = proportions_ztest([w1.sum(), w2.sum()], [len(w1), len(w2)])
        rows.append(dict(n=n, contrast=f"{g1}-{g2}", diff=x.mean() - y.mean(), ci_low=ci.low, ci_high=ci.high,
                         t=t.statistic, df=t.df, p_t=t.pvalue, cohen_d=d,
                         succ_diff=s1.mean() - s2.mean(), z_succ=zs, p_succ=ps,
                         win_diff=w1.mean() - w2.mean(), z_win=zw, p_win=pw))
        log("A", n, "Welch t-test", f"score {g1} vs {g2}", t.statistic, f"{t.df:.0f}", t.pvalue, "Cohen d", d, f"Bonferroni α={BONF:.4f}; sig={t.pvalue < BONF}")
        log("A", n, "z-test (2 proportions)", f"success {g1} vs {g2}", zs, "", ps, "diff", s1.mean() - s2.mean(), f"sig_bonf={ps < BONF}")
        log("A", n, "z-test (2 proportions)", f"hand win {g1} vs {g2}", zw, "", pw, "diff", w1.mean() - w2.mean(), f"sig_bonf={pw < BONF}")
contr = pd.DataFrame(rows); contr["sig_bonf_t"] = contr.p_t < BONF
contr.to_csv(os.path.join(OUT, "study_a_contrasts.csv"), index=False)
contr.round(4)
""")

md(r"""
### 5b. One-sample z-test: hand-win rate vs. fair share / Tek örneklem z testi: el kazanma oranı ile adil pay
H₀: p(win) = 1/n. Ties count as wins, so the fair share is slightly above 1/n in practice; the reference group M (identical to its opponents) shows the empirical baseline. / Beraberlikler kazanç sayıldığından pratikte adil pay 1/n'nin biraz üstündedir. Rakipleriyle aynı olan M grubu, gözlenen taban değeri gösterir.
""")
code(r"""
rows = []
for n in [4, 3]:
    a = A[A.n == n]; base = a[a.group == "M"].win_hand.mean()
    for g in GROUPS:
        w = a[a.group == g].win_hand
        z1, p1 = proportions_ztest(w.sum(), len(w), value=1 / n)
        z2, p2 = proportions_ztest(w.sum(), len(w), value=base)
        rows.append(dict(n=n, group=g, win_rate=w.mean(), z_vs_1_over_n=z1, p_vs_1_over_n=p1, z_vs_M=z2, p_vs_M=p2))
        log("A", n, "z-test (1 proportion)", f"hand win {g} vs 1/n", z1, "", p1, "rate", w.mean())
pd.DataFrame(rows).round(4)
""")

md(r"""
## 6. Chi-square tests of independence / Bağımsızlık için ki-kare testleri
Categorical outcomes × group: **made the bid** (kazandı/kaybetti = tutturdu/tutturamadı), **won the hand**, **won the 12-hand match**, **bid-width class**. Effect size: Cramér's V. Adjusted standardized residuals |r| > 1.96 mark the cells that drive the result. / Kategorik sonuçlar ile grup arasındaki ilişki test edilmiştir. Mutlak değeri 1,96'yı aşan düzeltilmiş standart artıklar, sonucu belirleyen hücreleri gösterir.
""")
code(r"""
def chi_block(a, col, label, n):
    ct = pd.crosstab(a.group, a[col])
    chi2, p, dof, exp = st.chi2_contingency(ct)
    N = ct.values.sum(); k = min(ct.shape) - 1
    V = np.sqrt(chi2 / (N * k))
    rs = ct.sum(1).values[:, None] / N; cs = ct.sum(0).values[None, :] / N
    adj = (ct.values - exp) / np.sqrt(exp * (1 - rs) * (1 - cs))
    log("A", n, "Chi-square", f"{label} × group", chi2, str(dof), p, "Cramér V", V)
    print(f"--- {n}p | {label}: χ²({dof}) = {chi2:.1f}, p = {p:.3g}, V = {V:.3f}")
    print(pd.concat({"count": ct, "adj_resid": pd.DataFrame(adj, index=ct.index, columns=ct.columns).round(1)}, axis=1))

for n in [4, 3]:
    a = A[A.n == n].copy()
    a["width_class"] = pd.cut(a.width, [-1, 2, 3, 99], labels=["g≤2", "g=3", "g≥4"])
    m = a.dropna(subset=["match_win"]).drop_duplicates(subset=["group", "match_win", "hand"])
    mm = a.dropna(subset=["match_win"]).assign(match=lambda d: d.hand // 12).drop_duplicates(["group", "match"])
    chi_block(a, "success", "made bid", n)
    chi_block(a, "win_hand", "won hand", n)
    chi_block(mm, "match_win", "won 12-hand match", n)
    chi_block(a, "width_class", "bid width class", n)
""")

md(r"""
## 7. ANCOVA — controlling for hand strength / El gücü kontrol edilerek ANCOVA
Covariates: high-card points (A=4, K=3, Q=2, J=1) and longest-suit length of the focal hand. Because deals are random, covariates are balanced across groups; their role is to **remove deal-luck variance from the error term** and so tighten the test. / Kovaryatlar: odak elin onör puanı (A=4, K=3, Q=2, J=1) ve en uzun renk uzunluğu. Eller rastgele dağıtıldığından kovaryatlar gruplar arasında dengelidir. İşlevleri, **el şansından gelen varyansı hata teriminden çıkarmak** ve böylece testi keskinleştirmektir.
""")
code(r"""
for n in [4, 3]:
    a = A[A.n == n]
    f0 = smf.ols("score ~ C(group)", data=a).fit()
    f1 = smf.ols("score ~ C(group) + hcp + maxlen", data=a).fit()
    tab = anova_lm(f1, typ=2)
    ss_e = tab.loc["Residual", "sum_sq"]; ss_g = tab.loc["C(group)", "sum_sq"]
    p_eta = ss_g / (ss_g + ss_e)
    red = 1 - f1.mse_resid / f0.mse_resid
    log("A", n, "ANCOVA", "score ~ group + hcp + maxlen", tab.loc["C(group)", "F"], f"5, {int(tab.loc['Residual','df'])}",
        tab.loc["C(group)", "PR(>F)"], "partial eta²", p_eta, f"error variance reduced {red*100:.1f}%")
    for cov in ["hcp", "maxlen"]:
        log("A", n, "ANCOVA covariate", cov, tab.loc[cov, "F"], "1", tab.loc[cov, "PR(>F)"])
    adj = pg.ancova(data=a, dv="score", covar=["hcp", "maxlen"], between="group")
    em = a.groupby("group", observed=True)[["hcp", "maxlen"]].mean()
    grid = pd.DataFrame({"group": GROUPS, "hcp": a.hcp.mean(), "maxlen": a.maxlen.mean()})
    grid["adj_mean"] = f1.predict(grid)
    print(f"--- {n} players --- error variance reduction vs ANOVA: {red*100:.1f}%"); print(tab); print(adj); print(grid)
""")

md(r"""
## 8. Two-way ANOVA: group × table size / İki yönlü ANOVA: grup × masa büyüklüğü
Scores are on different scales for 3 and 4 players (16 vs 13 cards), so the score is z-standardized within table size before the analysis. Consequently the main effect of table size is zero by construction; the tests of interest are the **group** effect and the **group × table size interaction** (does the ranking of groups change between 3 and 4 players?). / 3 ve 4 kişilik masalarda puan ölçekleri farklıdır (16 ve 13 kart). Bu yüzden analizden önce puan, masa büyüklüğü içinde z-standartlaştırılmıştır. Bunun sonucu olarak masa büyüklüğünün ana etkisi tanım gereği sıfırdır. Asıl ilgilenilen testler **grup** etkisi ve **grup × masa büyüklüğü etkileşimidir**: grupların sıralaması 3 ve 4 kişi arasında değişiyor mu?
""")
code(r"""
A["z"] = A.groupby("n").score.transform(lambda s: (s - s.mean()) / s.std())
f = smf.ols("z ~ C(group) * C(n)", data=A).fit()
tab = anova_lm(f, typ=2); sse = tab.loc["Residual", "sum_sq"]
for eff in ["C(group)", "C(n)", "C(group):C(n)"]:
    log("A", "3+4", "Two-way ANOVA", eff.replace("C(", "").replace(")", ""), tab.loc[eff, "F"],
        f"{int(tab.loc[eff,'df'])}, {int(tab.loc['Residual','df'])}", tab.loc[eff, "PR(>F)"], "partial eta²",
        tab.loc[eff, "sum_sq"] / (tab.loc[eff, "sum_sq"] + sse))
tab
""")

md(r"""
## 9. MANOVA and MANCOVA / MANOVA ve MANCOVA
Dependent vectors: **score, bid width, tricks taken, miss distance** (how many tricks outside the range). MANOVA tests whether groups differ on the combination of outcomes, guarding against the inflated error of four separate ANOVAs. MANCOVA adds hand-strength covariates to shrink the error matrix. / Bağımlı değişkenler: **puan, ihale genişliği, alınan el sayısı ve sapma** (aralığın dışında kalan el sayısı). MANOVA, grupların bu sonuçların bileşiminde farklılaşıp farklılaşmadığını test eder ve dört ayrı ANOVA'nın şişirdiği hata riskine karşı korur. MANCOVA buna el gücü kovaryatlarını ekleyerek hata matrisini küçültür.
""")
code(r"""
for n in [4, 3]:
    a = A[A.n == n].copy(); a["grp"] = a.group.astype(str)
    for name, formula in [("MANOVA", "score + width + tricks + miss ~ grp"),
                          ("MANCOVA", "score + width + tricks + miss ~ grp + hcp + maxlen")]:
        res = MANOVA.from_formula(formula, data=a).mv_test()
        t = res.results["grp"]["stat"]
        for stat in ["Pillai's trace", "Wilks' lambda"]:
            log("A", n, name, f"(score,width,tricks,miss) ~ group [{stat}]", t.loc[stat, "F Value"],
                f"{t.loc[stat,'Num DF']:.0f}, {t.loc[stat,'Den DF']:.0f}", t.loc[stat, "Pr > F"], stat, t.loc[stat, "Value"])
        if name == "MANCOVA":
            for cov in ["hcp", "maxlen"]:
                tc = res.results[cov]["stat"]
                log("A", n, "MANCOVA covariate", cov, tc.loc["Pillai's trace", "F Value"], "", tc.loc["Pillai's trace", "Pr > F"], "Pillai", tc.loc["Pillai's trace", "Value"])
        print(f"===== {n} players: {name} ====="); print(t)
""")

md(r"""
---
# Study B — paired observations / Çalışma B — eşleştirilmiş gözlemler
All six groups played the **same 20 000 deals** in each game, so each deal is a *subject* measured under every group (and every game). This removes deal luck from the comparison entirely. Outcome: **relative score** = focal score − mean opponent score (in each game's own units); for the two-way analysis it is z-standardized within game. / Altı grup her oyunda **aynı 20.000 eli** oynamıştır. Bu yüzden her el, bütün grup (ve oyun) koşullarında ölçülen bir *denek* olarak ele alınmıştır. Böylece el şansı karşılaştırmanın dışında kalır. Sonuç değişkeni **göreli puandır**: odak puanı eksi rakiplerin ortalama puanı (her oyunun kendi biriminde). İki yönlü analiz için oyun içinde z-standartlaştırılmıştır.
""")
code(r"""
B["subject"] = B.n.astype(str) + "_" + B.hand.astype(str)
B["zrel"] = B.groupby(["game", "n"]).rel_score.transform(lambda s: s / s.std())
# eşleştirme kontrolü: aynı el her grupta aynı kovaryatlara sahip olmalı / pairing check
chk = B.groupby(["game", "n", "hand"]).hcp.nunique().max()
print("max distinct HCP per (game, deal) across groups (should be 1):", chk)
B.groupby(["game", "n", "group"], observed=True).rel_score.mean().unstack().round(3)
""")

md(r"""
## 10. One-way repeated-measures ANOVA per game / Her oyun için tek yönlü tekrarlı ölçümler ANOVA'sı
With Mauchly's sphericity test and Greenhouse–Geisser correction, plus the Friedman test as the non-parametric counterpart. / Mauchly küresellik testi ve Greenhouse–Geisser düzeltmesiyle birlikte. Parametrik olmayan karşılığı olarak Friedman testi de uygulanmıştır.
""")
code(r"""
for n in [4, 3]:
    for game in ["batak", "ohell", "hybrid"]:
        b = B[(B.n == n) & (B.game == game)]
        r = pg.rm_anova(data=b, dv="rel_score", within="group", subject="subject", correction=True, detailed=False)
        p_gg = r["p_GG_corr"].iloc[0] if "p_GG_corr" in r else r["p-GG-corr"].iloc[0]
        log("B", n, "RM-ANOVA (GG)", f"rel_score ~ group [{game}]", r.F.iloc[0], f"{r.ddof1.iloc[0]}, {r.ddof2.iloc[0]}", p_gg,
            "partial eta²", r.ng2.iloc[0] if "ng2" in r else np.nan, f"eps_GG={r.eps.iloc[0]:.3f}")
        fr = pg.friedman(data=b, dv="rel_score", within="group", subject="subject")
        log("B", n, "Friedman", f"rel_score ~ group [{game}]", fr.Q.iloc[0], str(fr.ddof1.iloc[0]), fr["p_unc"].iloc[0] if "p_unc" in fr else fr["p-unc"].iloc[0], "Kendall W", fr.W.iloc[0])
        print(f"--- {n}p {game} ---"); print(r.round(4).to_string(index=False)); print(fr.round(4).to_string(index=False))
""")

md(r"""
## 11. Two-way repeated-measures ANOVA: group × game / İki yönlü tekrarlı ölçümler ANOVA'sı: grup × oyun
The **interaction** answers: *does the advantage of a group depend on which game is played?* / **Etkileşim** şu soruyu yanıtlar: *bir grubun üstünlüğü hangi oyunun oynandığına bağlı mı?*
""")
code(r"""
for n in [4, 3]:
    b = B[B.n == n][["subject", "group", "game", "zrel"]].copy(); b["group"] = b.group.astype(str)
    r = pg.rm_anova(data=b, dv="zrel", within=["group", "game"], subject="subject", detailed=True)
    for _, row in r.iterrows():
        pcol = "p_GG_corr" if "p_GG_corr" in r else "p-GG-corr"
        p = row[pcol] if pd.notna(row.get(pcol, np.nan)) else row["p_unc" if "p_unc" in r else "p-unc"]
        log("B", n, "Two-way RM-ANOVA", f"zrel ~ {row.Source}", row.F, f"{row.ddof1}, {row.ddof2}", p, "partial eta²", row.ng2 if "ng2" in r else np.nan)
    print(f"--- {n} players ---"); print(r.round(4).to_string(index=False))
""")

md(r"""
## 12. Paired t-tests / Eşleştirilmiş t testleri
The same six contrasts, now on identical deals (range-bid Batak), Bonferroni-corrected. / Aynı altı karşılaştırma bu kez aynı eller üzerinde (aralıklı batak), Bonferroni düzeltmeli.
""")
code(r"""
rows = []
for n in [4, 3]:
    w = B[(B.n == n) & (B.game == "hybrid")].pivot(index="hand", columns="group", values="rel_score")
    for g1, g2 in CONTRASTS:
        dlt = w[g1] - w[g2]
        t = st.ttest_rel(w[g1], w[g2]); ci = t.confidence_interval(0.95)
        dz = dlt.mean() / dlt.std()
        rows.append(dict(n=n, contrast=f"{g1}-{g2}", mean_diff=dlt.mean(), ci_low=ci.low, ci_high=ci.high, t=t.statistic,
                         df=t.df, p_t=t.pvalue, cohen_dz=dz, sig_bonf=t.pvalue < BONF))
        log("B", n, "Paired t-test", f"rel_score {g1} vs {g2} [hybrid]", t.statistic, f"{t.df:.0f}", t.pvalue, "Cohen dz", dz, f"sig_bonf={t.pvalue < BONF}")
pt = pd.DataFrame(rows); pt.to_csv(os.path.join(OUT, "study_b_paired.csv"), index=False); pt.round(4)
""")

md(r"""
## 13. Paired categorical outcomes: Cochran's Q and McNemar / Eşleştirilmiş kategorik sonuçlar: Cochran Q ve McNemar
The ordinary χ² assumes independent observations; for the *same* deals played by every group, Cochran's Q (k groups) and McNemar (2 groups) are the correct tests for "made the bid" (tutturdu/tutturamadı). / Olağan ki-kare testi bağımsız gözlem varsayar. Bütün grupların *aynı* elleri oynadığı durumda "ihaleyi tutturdu/tutturamadı" için doğru testler Cochran Q (k grup) ve McNemar'dır (2 grup).
""")
code(r"""
rows = []
for n in [4, 3]:
    for game in ["batak", "ohell", "hybrid"]:
        w = B[(B.n == n) & (B.game == game)].pivot(index="hand", columns="group", values="success")[GROUPS]
        q = cochrans_q(w.values)
        log("B", n, "Cochran's Q", f"success ~ group [{game}]", q.statistic, str(q.df), q.pvalue, "", np.nan,
            "rates " + ", ".join(f"{g}={w[g].mean():.3f}" for g in GROUPS))
        print(f"{n}p {game}: Q({q.df}) = {q.statistic:.1f}, p = {q.pvalue:.3g} | " + "  ".join(f"{g}:{w[g].mean():.3f}" for g in GROUPS))
    w = B[(B.n == n) & (B.game == "hybrid")].pivot(index="hand", columns="group", values="success")
    for g1, g2 in CONTRASTS:
        tab = pd.crosstab(w[g1], w[g2]).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
        mc = mcnemar(tab.values, exact=False, correction=True)
        log("B", n, "McNemar", f"success {g1} vs {g2} [hybrid]", mc.statistic, "1", mc.pvalue, "diff", w[g1].mean() - w[g2].mean(), f"sig_bonf={mc.pvalue < BONF}")
""")

md(r"""
## 14. Figure: group means with 95 % CI / Şekil: grup ortalamaları ve %95 GA
Relative score (focal − opponents' mean) so that 3- and 4-player tables share one axis. / 3 ve 4 kişilik masaların aynı eksende gösterilebilmesi için göreli puan (odak puanı eksi rakiplerin ortalaması) kullanılmıştır.
""")
code(r"""
import matplotlib; import matplotlib.pyplot as plt
FIG = os.path.join(ROOT, "out", "figures"); os.makedirs(FIG, exist_ok=True)
INK, GRID = "#333333", "#e7e7e7"
fig, ax = plt.subplots(figsize=(4.0, 2.9), dpi=200)
for k, (n, col) in enumerate([(4, "#257de0"), (3, "#f47230")]):
    a = A[A.n == n].groupby("group", observed=True).rel_score
    m, se = a.mean(), a.std() / np.sqrt(a.size())
    x = np.arange(len(GROUPS)) + (k - 0.5) * 0.28
    ax.errorbar(x, m[GROUPS], yerr=1.96 * se[GROUPS], fmt="o", color=col, ms=5, elinewidth=1.2, capsize=2, label=f"{n} players / kişi", zorder=3)
ax.axhline(0, color="#c2c2c2", lw=0.8, zorder=1)
ax.set_xticks(range(len(GROUPS)), GROUPS); ax.set_ylabel("Relative score / Göreli puan")
ax.set_title("Range-bid Batak, Study A: mean ± 95% CI", fontsize=9, color=INK)
ax.yaxis.grid(True, color=GRID, zorder=0); [ax.spines[s_].set_visible(False) for s_ in ["top", "right"]]
ax.legend(frameon=False, fontsize=7.5); fig.tight_layout()
fig.savefig(os.path.join(FIG, "study_a_group_means.png")); plt.show()
""")

md(r"""
## 15. Summary table exported to the report / Rapora aktarılan özet tablo
""")
code(r"""
R = pd.DataFrame(RESULTS)
R.to_csv(os.path.join(OUT, "all_tests.csv"), index=False)
print("tests run:", len(R), "| significant at α=0.05:", int(R.significant.sum()))
R.assign(p=R.p.map(lambda v: f"{v:.3g}")).round(4)
""")

nb = nbf.v4.new_notebook(); nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "analysis/inferential_tests.ipynb")
print("written")
