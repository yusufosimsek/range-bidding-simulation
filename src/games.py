"""Game A (range-bidding Oh Hell) and Game B (range-bidding Batak).
Oyun A (Aralikli Oh Hell) ve Oyun B (Aralikli Batak)."""
import random
from engine import (play, estimate_dist, best_range, all_ranges, choose_trump,
                    has_royal, card_reward, GREEDY)


def deal_until_valid(rng, np_, n, extra):
    redeals = 0
    while True:
        deck = list(range(52))
        rng.shuffle(deck)
        hands = [deck[i * n:(i + 1) * n] for i in range(np_)]
        rest = deck[np_ * n:]
        if all(has_royal(h) for h in hands):
            return hands, rest, redeals
        redeals += 1


def game_a(rng, np_=4, mods=(), K=16, decl=0, k=None, force_g=None, c=1, hook=False, maxg=None):
    """One deal of Game A; k given = Module 4 blind version.
    Bir el Oyun A; k verilirse Modul 4 kor surum."""
    full = 13 if np_ == 4 else 16
    discards = [[] for _ in range(np_)]
    if k is None:
        hands, rest, redeals = deal_until_valid(rng, np_, full, None)
        if np_ == 3:  # gomu deklarana
            h = hands[decl] + rest
            trump = choose_trump(h)
            val = lambda x: x % 13 + (13 if x // 13 == trump else 0)
            h.sort(key=val)
            discards[decl] = h[:4]
            hands[decl] = h[4:]
        else:
            trump = choose_trump(hands[decl])
        n = full
    else:
        hands, pile, redeals = deal_until_valid(rng, np_, k, None)
        n = k
        if np_ == 3:
            h = hands[decl] + pile[:4]
            pile = pile[4:]
            h.sort(key=lambda c: c % 13)
            discards[decl] += h[:4]
            hands[decl] = h[4:]
        p = decl
        while pile:
            card = pile.pop()
            h = hands[p] + [card]
            h.sort(key=lambda x: x % 13)
            discards[p].append(h[0])
            hands[p] = h[1:]
            p = (p + 1) % np_
        trump = choose_trump(hands[decl])
    sizes = [len(h) for h in hands]
    targets, rows = [None] * np_, [None] * np_
    order = [(decl + 1 + j) % np_ for j in range(np_)]  # deklaran en son soyler
    L = U = 0
    for i in order:
        dist = estimate_dist(i, hands[i], discards[i], sizes, trump, decl, mods, K, rng)
        forbid = None
        if hook and i == decl:
            forbid = lambda a, b: L + a <= n <= U + b
        elif maxg is not None:
            forbid = lambda a, b: b - a > maxg
        if force_g is None:
            ev, a, b, P = best_range(dist, n, c=c, forbid=forbid)
        else:
            g = min(force_g, n)
            cand = [(sum(dist[a:a + g + 1]), a) for a in range(0, n - g + 1)]
            P, a = max(cand)
            b, ev = a + g, 0
        targets[i] = (a, b)
        rows[i] = {'a': a, 'b': b, 'P': P, 'ev': ev}
        L += a
        U += b
    taken, captured = play(hands, trump, decl, mods, targets)
    out = []
    for i in range(np_):
        a, b = targets[i]
        g = b - a
        hit = a <= taken[i] <= b
        D = 10 * (n - c * g)
        pts = (D if hit else -abs(D))
        out.append({'game': 'A', 'np': np_, 'mods': '+'.join(mods) or 'base', 'n': n,
                    'decl': i == decl, 'a': a, 'b': b, 'g': g, 'P': rows[i]['P'],
                    'taken': taken[i], 'hit': hit, 'pts': pts,
                    'reward': sum(card_reward(c) for c in captured[i]),
                    'redeals': redeals if i == 0 else 0})
    return out


def rank_of(a, b):
    return (-(b - a), a)


def game_b(rng, mods=(), K=16, mult=1, dealer=0, amin=5):
    """One deal of Game B (4 players). / Bir el Oyun B (4 kisi)."""
    np_, n = 4, 13
    passes = 0
    while True:
        hands, _, _ = deal_until_valid(rng, np_, n, None)
        acc = []
        for i in range(np_):
            t = choose_trump(hands[i])
            dist = estimate_dist(i, hands[i], [], [n] * 4, t, i, mods, K, rng)
            ok = [r for r in all_ranges(dist, n, mult, amin) if r[0] > 0]
            acc.append((t, ok))
        maxr = [max((rank_of(a, b) for _, a, b in ok), default=None) for _, ok in acc]
        bidders = [i for i in range(np_) if maxr[i] is not None]
        if bidders:
            break
        passes += 1
    order = sorted(bidders, key=lambda i: maxr[i], reverse=True)
    w = order[0]
    second = maxr[order[1]] if len(order) > 1 else None
    t, ok = acc[w]
    cand = [r for r in ok if second is None or rank_of(r[1], r[2]) >= second]
    ev, a, b = max(cand)
    targets = [GREEDY] * np_
    targets[w] = (a, b)
    taken, _ = play(hands, t, w, mods, targets)
    g = b - a
    hit = a <= taken[w] <= b
    return {'game': 'B', 'mods': '+'.join(mods) or 'base', 'mult': mult, 'a': a, 'b': b,
            'g': g, 'taken': taken[w], 'hit': hit,
            'pts': mult * 10 * (n - g) * (1 if hit else -1),
            'others_pts': [10 * taken[i] for i in range(np_) if i != w],
            'competing': len(bidders), 'passes': passes}
