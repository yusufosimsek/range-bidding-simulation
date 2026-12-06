"""Range-bidding Oh Hell / Batak - Monte Carlo engine.
Aralikli Oh Hell / Aralikli Batak - Monte Carlo motoru.

Cards 0..51 / Kartlar 0..51: suit (renk) = c // 13, rank (deger) = c % 13 (0 = 2, 12 = Ace/As).
Modules / Moduller:
  M1 - EN: no forced ruff if your trump cannot win   TR: gecemiyorsan koz kesmeme
  M2 - EN: free discard on a trump lead you cannot beat   TR: koz acilisinda serbest atis
  M3 - EN: M2 extended to plain suits   TR: serbest atisin duz renklere genisletilmesi
"""
import random

N_DECK = 52


def suit(c):
    return c // 13


def rank(c):
    return c % 13


def beats(c, wc, trump):
    """c, o an eli alan wc kartini gecer mi?"""
    sc, sw = c // 13, wc // 13
    if sc == sw:
        return c % 13 > wc % 13
    return sc == trump


def legal_moves(hand, trick, trump, mods):
    if not trick:
        return hand
    lead = trick[0] // 13
    wc = trick[0]
    for c in trick[1:]:
        if beats(c, wc, trump):
            wc = c
    same = [c for c in hand if c // 13 == lead]
    if lead == trump:
        if same:
            w = [c for c in same if beats(c, wc, trump)]
            if w:
                return w
            if 'M2' in mods or 'M3' in mods:
                return hand
            return same
        return hand
    # duz renk acildi
    if same:
        w = [c for c in same if beats(c, wc, trump)]
        if w:
            return w
        if 'M3' in mods:
            return hand
        return same
    trumps = [c for c in hand if c // 13 == trump]
    if not trumps:
        return hand
    tw = [c for c in trumps if beats(c, wc, trump)]
    if tw:
        return tw
    if 'M1' in mods or 'M3' in mods:
        return hand
    return trumps  # alttan koz zorunlu


def choose(legal, trick, trump, want, last):
    def val(c):
        return c % 13 + (13 if c // 13 == trump else 0)
    if not trick:
        if want:
            return max(legal, key=lambda c: (c % 13, c // 13 != trump))
        return min(legal, key=lambda c: (c % 13, c // 13 == trump))
    wc = trick[0]
    for c in trick[1:]:
        if beats(c, wc, trump):
            wc = c
    winners = [c for c in legal if beats(c, wc, trump)]
    if want:
        if winners:
            return min(winners, key=val) if last else max(winners, key=val)
        return min(legal, key=val)
    losers = [c for c in legal if not beats(c, wc, trump)]
    if losers:
        return max(losers, key=val)
    return max(legal, key=val) if last else min(legal, key=val)


def play(hands, trump, leader, mods, targets):
    """targets[i] = (a, b): a'dan az el varsa almaya, b'ye ulastiysa kacmaya calisir.
    Aralik icindeyken kacar. (99, 99) = hep almaya calisan oyuncu."""
    np_ = len(hands)
    hands = [list(h) for h in hands]
    taken = [0] * np_
    captured = [[] for _ in range(np_)]
    n = len(hands[0])
    for _ in range(n):
        trick = []
        order = [(leader + j) % np_ for j in range(np_)]
        for j, p in enumerate(order):
            lg = legal_moves(hands[p], trick, trump, mods)
            a, b = targets[p]
            want = taken[p] < a
            c = choose(lg, trick, trump, want, j == np_ - 1)
            hands[p].remove(c)
            trick.append(c)
        wi = 0
        wc = trick[0]
        for j in range(1, np_):
            if beats(trick[j], wc, trump):
                wi, wc = j, trick[j]
        winner = order[wi]
        taken[winner] += 1
        captured[winner].extend(trick)
        leader = winner
    return taken, captured


GREEDY = (99, 99)


def estimate_dist(me, my_hand, known_out, sizes, trump, leader, mods, K, rng):
    """Kendi elini bilen oyuncunun, kalan kartlari rastgele dagitip herkes
    acgozlu oynarken kac el alacaginin dagilimi."""
    n = len(my_hand)
    seen = set(my_hand) | set(known_out)
    pool = [c for c in range(N_DECK) if c not in seen]
    counts = [0] * (n + 1)
    np_ = len(sizes)
    for _ in range(K):
        rng.shuffle(pool)
        hands = []
        pos = 0
        for p in range(np_):
            if p == me:
                hands.append(list(my_hand))
            else:
                hands.append(pool[pos:pos + sizes[p]])
                pos += sizes[p]
        taken, _ = play(hands, trump, leader, mods, [GREEDY] * np_)
        counts[taken[me]] += 1
    # yumusatma: komsu degerlere biraz olasilik ver
    sm = []
    for t in range(n + 1):
        v = counts[t] * 0.6
        if t > 0:
            v += counts[t - 1] * 0.2
        if t < n:
            v += counts[t + 1] * 0.2
        sm.append(v + 0.02)
    s = sum(sm)
    return [v / s for v in sm]


def best_range(p, n, mult=1, amin=0, c=1, forbid=None):
    """Beklenen puani en yuksek araligi sec. Puan = +-mult*10*(n-c*g).
    forbid(a, b) True ise o aralik yasak (kanca kurali)."""
    cum = [0.0]
    for v in p:
        cum.append(cum[-1] + v)
    best = None
    for a in range(amin, n + 1):
        for b in range(a, n + 1):
            if forbid is not None and forbid(a, b):
                continue
            P = cum[b + 1] - cum[a]
            D = mult * 10 * (n - c * (b - a))
            ev = D * (2 * P - 1) if D > 0 else D  # D<=0: tutsa da tutmasa da D
            if best is None or ev > best[0]:
                best = (ev, a, b, P)
    return best


def all_ranges(p, n, mult, amin):
    cum = [0.0]
    for v in p:
        cum.append(cum[-1] + v)
    out = []
    for a in range(amin, n + 1):
        for b in range(a, n + 1):
            P = cum[b + 1] - cum[a]
            out.append((mult * 10 * (n - (b - a)) * (2 * P - 1), a, b))
    return out


def choose_trump(hand):
    best, bs = None, -1
    for s in range(4):
        cs = [c for c in hand if c // 13 == s]
        score = len(cs) + 0.5 * sum(1 for c in cs if c % 13 >= 9)
        if score > bs:
            best, bs = s, score
    return best


def has_royal(hand):
    return any(9 <= c % 13 <= 11 for c in hand)


# Modul 5: King cezalari / 10, odul olarak
def card_reward(c):
    s, r = c // 13, c % 13
    if s == 2 and r == 11:      # kupa papazi (renk 2 = kupa)
        return 32
    if r == 10:                 # kiz
        return 10
    if r in (9, 11):            # vale, papaz
        return 6
    if s == 2:
        return 3
    return 0
