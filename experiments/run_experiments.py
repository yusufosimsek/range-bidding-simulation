"""First simulation round: all experiments.
Ilk simulasyon turu: tum deneyler.

Run / Calistirma:   python experiments/run_experiments.py
Output / Cikti:     data/game_a.csv, data/game_b.csv

EN: Every experiment runs with a fixed seed, so the same code reproduces the same data.
TR: Her deney sabit bir tohumla calisir; ayni kod ayni veriyi yeniden uretir.
"""
import csv
import os
import random
import sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
from games import game_a, game_b  # noqa: E402

# EN: random deals each player samples to estimate its trick distribution
# TR: her oyuncunun el dagilimini tahmin etmek icin yaptigi rastgele dagitim sayisi
K = 40
MODSETS = [(), ('M1',), ('M2',), ('M1', 'M2'), ('M1', 'M2', 'M3')]


def jobs():
    j, s = [], 100
    # E1 - EN: forced range width -> observed hit rate (4 and 3 players)
    #      TR: zorunlu aralik genisligi -> gercek isabet orani (4 ve 3 kisi)
    for np_ in (4, 3):
        for g in range(0, 7):
            j.append(('A', 'E1', f'{np_}k_g{g}', s, 1200, {'np_': np_, 'force_g': g})); s += 1
    # E2 - EN: Game A, module sets, free choice and forced g = 1
    #      TR: Oyun A, modul bilesimleri, serbest secim ve zorunlu g = 1
    for m in MODSETS:
        name = '+'.join(m) or 'base'
        j.append(('A', 'E2_g1', name, s, 800, {'mods': m, 'force_g': 1})); s += 1
        j.append(('A', 'E2_free', name, s, 800, {'mods': m})); s += 1
    # E3 - EN: Game B, module sets x declarer multiplier
    #      TR: Oyun B, modul bilesimleri x deklaran carpani
    for m in MODSETS:
        name = '+'.join(m) or 'base'
        for mult in (1, 2):
            j.append(('B', 'E3', f'{name}|x{mult}', s, 800, {'mods': m, 'mult': mult})); s += 1
    # E4 - EN: Module 4 blind version, number of tricks k
    #      TR: Modul 4 kor surum, el sayisi k
    for k in (1, 3, 5, 7, 9, 11, 13):
        j.append(('A', 'E4', f'k{k}', s, 500, {'k': k})); s += 1
    return j


def run(job):
    kind, exp, cond, seed, deals, kw = job
    rng = random.Random(seed)
    rows = []
    for d in range(deals):
        if kind == 'A':
            np_ = kw.get('np_', 4)
            for p, r in enumerate(game_a(rng, decl=d % np_, K=K, **kw)):
                r.update(exp=exp, cond=cond, seed=seed, deal=d, player=p)
                rows.append(r)
        else:
            r = game_b(rng, K=K, **kw)
            r['others_pts_mean'] = sum(r.pop('others_pts')) / 3
            r.update(exp=exp, cond=cond, seed=seed, deal=d)
            rows.append(r)
    return kind, rows


def write(path, rows):
    keys = list(rows[0].keys())
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    with Pool() as p:
        out = p.map(run, jobs(), chunksize=1)
    a = [r for kind, rows in out if kind == 'A' for r in rows]
    b = [r for kind, rows in out if kind == 'B' for r in rows]
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    write(os.path.join(ROOT, 'data', 'game_a.csv'), a)
    write(os.path.join(ROOT, 'data', 'game_b.csv'), b)
    print(f'Game A / Oyun A: {len(a)} rows, Game B / Oyun B: {len(b)} rows')
