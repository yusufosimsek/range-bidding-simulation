"""Karşılaşma simülasyonlarının analizi.

Girdi : out/runs/*.csv  (ttsim run çıktıları)
Çıktı : out/summary.csv, out/skill_gaps.csv, out/match_wins.csv, out/widths.csv, out/figures/*.png
"""
import glob
import os
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "out", "runs")
OUT = os.path.join(ROOT, "out")
MATCH_LEN = 12  # 3 ve 4'e bölünür: her slot her koltuğa eşit sayıda oturur
LEVEL = {"E": "uzman", "M": "orta", "Ah": "amatör", "Eh": "uzman-hibrit"}


def load():
    frames = []
    for f in sorted(glob.glob(os.path.join(RUNS, "*.csv"))):
        name = os.path.basename(f)[:-4]
        game, n, tag = name.split("_", 2)
        d = pd.read_csv(f)
        d["game"], d["n"], d["tag"] = game, int(n[0]), tag
        d["config"] = name
        frames.append(d)
    d = pd.concat(frames, ignore_index=True)
    d["width"] = d.hi - d.lo
    d["success"] = np.select(
        [d.game == "ohell", d.game == "hybrid", (d.game == "batak") & (d.declarer == 1)],
        [d.tricks == d.lo, (d.tricks >= d.lo) & (d.tricks <= d.hi), d.tricks >= d.lo],
        default=d.tricks > 0,  # batak savunması: batmamak
    )
    return d


def summary(d):
    s = (d.groupby(["game", "n", "tag", "bot"])
          .agg(hands=("hand", "nunique"), score_mean=("score", "mean"), score_sd=("score", "std"),
               success=("success", "mean"), declarer_share=("declarer", "mean"),
               tricks=("tricks", "mean"), width_mean=("width", "mean"))
          .reset_index())
    dec = (d[(d.game == "batak") & (d.declarer == 1)].groupby(["game", "n", "tag", "bot"])
           .agg(declarer_success=("success", "mean"), bid_mean=("lo", "mean")).reset_index())
    s = s.merge(dec, how="left")
    s.loc[s.game != "hybrid", "width_mean"] = np.nan
    return s


def gaps(d):
    rows = []
    for cfg, g in d.groupby("config"):
        bots = set(g.bot)
        sd = g.score.std()
        per = g.groupby(["hand", "bot"]).score.mean().unstack()
        for a, b in [("E", "Ah"), ("E", "M"), ("M", "Ah"), ("E", "Eh"), ("Eh", "M")]:
            if a in bots and b in bots:
                diff = per[a] - per[b]
                m, se = diff.mean(), diff.std() / np.sqrt(len(diff))
                rows.append(dict(config=cfg, game=g.game.iat[0], n=g.n.iat[0], tag=g.tag.iat[0],
                                 pair=f"{a}-{b}", gap=m, ci_low=m - 1.96 * se, ci_high=m + 1.96 * se,
                                 gap_sd_units=m / sd, ci_low_sd=(m - 1.96 * se) / sd, ci_high_sd=(m + 1.96 * se) / sd))
    return pd.DataFrame(rows)


def match_wins(d):
    rows = []
    for cfg, g in d.groupby("config"):
        if g.bot.nunique() < 2:
            continue
        n = g.n.iat[0]
        g = g.assign(match=g.hand // MATCH_LEN)
        full = g.groupby("match").hand.nunique() == MATCH_LEN
        g = g[g.match.isin(full[full].index)]
        tot = g.groupby(["match", "slot", "bot"]).score.sum().reset_index()
        tot["best"] = tot.groupby("match").score.transform("max")
        tot["win"] = (tot.score == tot.best).astype(float)
        tot["win"] /= tot.groupby("match").win.transform("sum")
        w = tot.groupby("bot").agg(win_rate_per_bot=("win", "mean")).reset_index()
        w["fair_share"] = 1 / n
        w["matches"] = tot.match.nunique()
        w["config"], w["game"], w["n"], w["tag"] = cfg, g.game.iat[0], n, g.tag.iat[0]
        rows.append(w)
    return pd.concat(rows, ignore_index=True)


def widths(d):
    h = d[d.game == "hybrid"]
    t = (h.groupby(["config", "bot", "width"]).size() / h.groupby(["config", "bot"]).size()).rename("share").reset_index()
    succ = h.groupby(["config", "bot", "width"]).success.mean().rename("success").reset_index()
    return t.merge(succ)


def figures(g, w):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
    BLUE, ORANGE, GRID, AXIS, INK = "#257de0", "#f47230", "#e7e7e7", "#c2c2c2", "#333333"
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK,
                         "xtick.color": INK, "ytick.color": INK, "font.family": "DejaVu Sans"})

    # 1) Uzman-amatör farkı, oyuna göre (karışık masalar, SD birimi)
    sel = g[(g.pair == "E-Ah") & (g.tag.isin(["EMAA", "EMA"]))]
    games = ["batak", "ohell", "hybrid"]
    labels = {"batak": "Batak", "ohell": "Oh Hell", "hybrid": "Aralıklı batak"}
    fig, ax = plt.subplots(figsize=(4.0, 2.8), dpi=200)
    x = np.arange(3); wbar = 0.36
    for k, (n, col) in enumerate([(4, BLUE), (3, ORANGE)]):
        r = sel[sel.n == n].set_index("game").reindex(games)
        ax.bar(x + (k - 0.5) * wbar, r.gap_sd_units, wbar - 0.03, color=col, label=f"{n} kişi", zorder=3)
        ax.errorbar(x + (k - 0.5) * wbar, r.gap_sd_units,
                    yerr=[r.gap_sd_units - r.ci_low_sd, r.ci_high_sd - r.gap_sd_units],
                    fmt="none", ecolor=INK, elinewidth=0.8, capsize=2, zorder=4)
    ax.set_xticks(x, [labels[x_] for x_ in games])
    ax.set_ylabel("El başına fark (SD birimi)")
    ax.set_title("Uzman − amatör puan farkı (E-M-A-A / E-M-A masaları)", fontsize=9, color=INK)
    ax.yaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.text(0.01, 0.01, "Hata çubukları: %95 GA. Her yapılandırma 40.000 el.", fontsize=6.5, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(OUT, "figures", "skill_gap_by_game.png")); plt.close(fig)

    # 2) Hibrit ihale genişliği dağılımı: yeni vs eski puanlama (4 uzman)
    fig, ax = plt.subplots(figsize=(4.0, 2.8), dpi=200)
    for k, (cfg, col, lab) in enumerate([("hybrid_4p_EEEE", BLUE, "Yeni (başarısızlık −50)"),
                                          ("hybrid_4p_EEEE-old", ORANGE, "Eski (simetrik ±)")]):
        r = w[(w.config == cfg) & (w.bot == "E")].set_index("width").share.reindex(range(0, 14), fill_value=0)
        ax.bar(np.arange(14) + (k - 0.5) * 0.4, r.values * 100, 0.37, color=col, label=lab, zorder=3)
    ax.set_xlabel("Aralık genişliği g (üst − alt)")
    ax.set_ylabel("İhalelerin yüzdesi")
    ax.set_title("4 uzman, aralıklı batak: ihale genişliği", fontsize=9, color=INK)
    ax.set_xticks(range(0, 14))
    ax.yaxis.grid(True, color=GRID, zorder=0); ax.set_axisbelow(True)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "figures", "hybrid_width_old_vs_new.png")); plt.close(fig)


if __name__ == "__main__":
    d = load()
    s = summary(d); s.to_csv(os.path.join(OUT, "summary.csv"), index=False)
    g = gaps(d); g.to_csv(os.path.join(OUT, "skill_gaps.csv"), index=False)
    m = match_wins(d); m.to_csv(os.path.join(OUT, "match_wins.csv"), index=False)
    w = widths(d); w.to_csv(os.path.join(OUT, "widths.csv"), index=False)
    figures(g, w)
    pd.set_option("display.width", 200, "display.max_rows", 500)
    print(s.round(3).to_string()); print(g.round(3).to_string()); print(m.round(3).to_string())
