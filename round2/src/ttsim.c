/*
 * ttsim — Batak / Oh Hell / Aralıklı Batak (hibrit) simülasyon motoru
 *
 * Kullanım:
 *   ttsim train <game> <n> <level> <hands> <model_out> <seed> [scoring]
 *   ttsim run   <game> <n> <hands> <seed> <scoring> <csv_out> <bot1> ... <botn>
 *
 *   game    : batak | ohell | hybrid
 *   n       : 3 | 4   (4 kişi: 52 kart, 13'er; 3 kişi: 2'ler çıkarılır, 48 kart, 16'şar)
 *   level   : E (uzman) | M (orta) | A (amatör)
 *   scoring : 0 = yeni (başarı 10*(H-2g), başarısızlık -50, g<=6)
 *             1 = eski (simetrik ±10*(H-2g), negatifse sabit; g sınırsız)
 *   bot     : LEVEL:MODELFILE:MODE   (MODE: t = transfer, n = native/hibritte eğitilmiş)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

typedef unsigned long long u64;
#define MAXP 4
#define NT 17
#define NR 5      /* roller: 0 batak-ihaleci, 1 batak-savunma, 2 ohell, 3 hibrit-koz sahibi, 4 hibrit-diğer */
#define NF 288
#define NM 72
#define SM(s) (0x1FFFULL << (13 * (s)))
#define SUIT(c) ((c) / 13)
#define RANK(c) ((c) % 13)
#define G_BATAK 0
#define G_OHELL 1
#define G_HYBRID 2

/* ---------------- RNG ---------------- */
typedef struct { u64 s; } Rng;
static inline u64 rnext(Rng *r) { r->s ^= r->s >> 12; r->s ^= r->s << 25; r->s ^= r->s >> 27; return r->s * 2685821657736338717ULL; }
static inline double runif(Rng *r) { return (rnext(r) >> 11) * (1.0 / 9007199254740992.0); }
static inline int rint_(Rng *r, int n) { return (int)(runif(r) * n); }

static inline int popc(u64 x) { return __builtin_popcountll(x); }
static inline int lowbit(u64 x) { return __builtin_ctzll(x); }
static inline int highbit(u64 x) { return 63 - __builtin_clzll(x); }

/* ---------------- Model ---------------- */
typedef struct {
    int fine[NR][NF][NT];
    int mid[NR][NM][NT];
    int glob[NR][NT];
} Model;

static void feats(u64 h, int tr, int *fi, int *mi) {
    int tl = popc(h & SM(tr)); if (tl > 8) tl = 8;
    int th = (int)((h >> (13 * tr + 12)) & 1) + (int)((h >> (13 * tr + 11)) & 1) + (int)((h >> (13 * tr + 10)) & 1);
    int sa = 0, sk = 0;
    for (int s = 0; s < 4; s++) if (s != tr) { sa += (h >> (13 * s + 12)) & 1; sk += (h >> (13 * s + 11)) & 1; }
    int side = 2 * sa + sk; if (side > 7) side = 7;
    *fi = (tl * 4 + th) * 8 + side;
    *mi = tl * 8 + side;
}

static void model_record(Model *m, int role, u64 h, int tr, int t) {
    int fi, mi; feats(h, tr, &fi, &mi);
    m->fine[role][fi][t]++; m->mid[role][mi][t]++; m->glob[role][t]++;
}

/* Hiyerarşik düzleştirme (back-off): ince kova -> orta kova -> genel -> binom önsel */
static void model_dist(const Model *m, int role, u64 h, int tr, int n, int H, double *out) {
    const double a = 8.0;
    double prior[NT], g[NT], md[NT];
    double p = 1.0 / n;
    for (int t = 0; t < NT; t++) prior[t] = 0;
    for (int t = 0; t <= H; t++) {
        double lc = lgamma(H + 1.0) - lgamma(t + 1.0) - lgamma(H - t + 1.0);
        prior[t] = exp(lc + t * log(p) + (H - t) * log(1 - p));
    }
    int fi, mi; feats(h, tr, &fi, &mi);
    double N = 0; for (int t = 0; t < NT; t++) N += m->glob[role][t];
    if (N == 0) { /* bu rol hiç görülmediyse benzer rollere sırayla başvur (aktarım) */
        static const int alt[NR][2] = {{3, 2}, {4, 2}, {4, 1}, {0, 2}, {1, 2}};
        for (int k = 0; k < 2 && N == 0; k++) {
            int r2 = alt[role][k]; double N2 = 0; for (int t = 0; t < NT; t++) N2 += m->glob[r2][t];
            if (N2 > 0) { role = r2; N = N2; }
        }
    }
    for (int t = 0; t < NT; t++) g[t] = (m->glob[role][t] + a * prior[t]) / (N + a);
    N = 0; for (int t = 0; t < NT; t++) N += m->mid[role][mi][t];
    for (int t = 0; t < NT; t++) md[t] = (m->mid[role][mi][t] + a * g[t]) / (N + a);
    N = 0; for (int t = 0; t < NT; t++) N += m->fine[role][fi][t];
    for (int t = 0; t < NT; t++) out[t] = (m->fine[role][fi][t] + a * md[t]) / (N + a);
}

/* ---------------- Oyun durumu ---------------- */
typedef struct {
    int n, H, game, scoring;
    int trump, leader, broken;
    u64 deck;
    u64 hand[MAXP];
    u64 seen;
    int vmask[MAXP];
    int tricks[MAXP];
    int tlo[MAXP], thi[MAXP];   /* rollout hedefleri */
    int lo[MAXP], hi[MAXP];     /* ihaleler (batak: ihaleci için lo=bid) */
    int decl, bid;
    int nt, tc[MAXP], tp[MAXP];
    int played;
} St;

static inline int beats(int c, int w, int tr) {
    if (SUIT(c) == tr && SUIT(w) != tr) return 1;
    return SUIT(c) == SUIT(w) && c > w;
}
static inline int cur_winner_card(const St *s) {
    int w = s->tc[0];
    for (int i = 1; i < s->nt; i++) if (beats(s->tc[i], w, s->trump)) w = s->tc[i];
    return w;
}
static inline u64 above(int w) { return SM(SUIT(w)) & ~((2ULL << w) - 1); }

static u64 legal(const St *s, int p) {
    u64 h = s->hand[p];
    if (s->game == G_OHELL) {
        if (s->nt == 0) return h;
        u64 in = h & SM(SUIT(s->tc[0]));
        return in ? in : h;
    }
    /* batak kuralları (batak + hibrit): renge uy, yükselt, koz çak, üstten koz */
    if (s->nt == 0) {
        u64 nt = h & ~SM(s->trump);
        if (!s->broken && nt) return nt;
        return h;
    }
    int L = SUIT(s->tc[0]);
    int w = cur_winner_card(s);
    u64 in = h & SM(L);
    if (in) {
        if (SUIT(w) == L) { u64 b = in & above(w); if (b) return b; }
        return in;
    }
    u64 tr = h & SM(s->trump);
    if (tr) {
        if (SUIT(w) == s->trump) { u64 b = tr & above(w); if (b) return b; }
        return tr;
    }
    return h;
}

static void apply_card(St *s, int p, int c) {
    s->hand[p] &= ~(1ULL << c);
    s->seen |= 1ULL << c;
    if (s->nt > 0 && SUIT(c) != SUIT(s->tc[0])) s->vmask[p] |= 1 << SUIT(s->tc[0]);
    if (SUIT(c) == s->trump) s->broken = 1;
    s->tc[s->nt] = c; s->tp[s->nt] = p; s->nt++;
    if (s->nt == s->n) {
        int bi = 0;
        for (int i = 1; i < s->n; i++) if (beats(s->tc[i], s->tc[bi], s->trump)) bi = i;
        int wp = s->tp[bi];
        s->tricks[wp]++;
        s->leader = wp;
        s->nt = 0;
        s->played++;
    }
}
static inline int to_play(const St *s) { return (s->leader + s->nt) % s->n; }

static int score_of(const St *s, int p) {
    int t = s->tricks[p];
    if (s->game == G_BATAK) {
        if (p == s->decl) return t >= s->bid ? t : -s->bid;
        return t > 0 ? t : -s->bid;
    }
    if (s->game == G_OHELL) return t == s->lo[p] ? 10 + t : 0;
    int g = s->hi[p] - s->lo[p];
    int S = 10 * (s->H - 2 * g);
    int ok = (t >= s->lo[p] && t <= s->hi[p]);
    if (s->scoring == 0) return ok ? S : -50;
    if (S > 0) return ok ? S : -S;
    return S;
}

/* ---------------- Sezgisel oyuncu ---------------- */
static inline int key_low(int c, int tr) { return RANK(c) + (SUIT(c) == tr ? 100 : 0); }

static int pick_min(u64 m, int tr) { int best = -1, bk = 1 << 30; while (m) { int c = lowbit(m); m &= m - 1; int k = key_low(c, tr); if (k < bk) { bk = k; best = c; } } return best; }
static int pick_max(u64 m, int tr) { int best = -1, bk = -1; while (m) { int c = lowbit(m); m &= m - 1; int k = key_low(c, tr); if (k > bk) { bk = k; best = c; } } return best; }

static u64 masters(const St *s, int p) {
    u64 unk = s->deck & ~s->seen & ~s->hand[p];
    u64 r = 0;
    for (int su = 0; su < 4; su++) {
        u64 mine = s->hand[p] & SM(su);
        if (!mine) continue;
        u64 o = unk & SM(su);
        if (!o) r |= mine; else r |= mine & above(highbit(o));
    }
    return r;
}

static int heuristic(const St *s, int p, u64 lg, double eps, Rng *rng) {
    int k = popc(lg);
    if (k == 1) return lowbit(lg);
    if (eps > 0 && runif(rng) < eps) {
        int j = rint_(rng, k); u64 m = lg; while (j--) m &= m - 1; return lowbit(m);
    }
    int t = s->tricks[p];
    int mode = t < s->tlo[p] ? 1 : (t >= s->thi[p] ? -1 : 0); /* 1 iste, -1 kaçın, 0 nötr */
    int tr = s->trump;
    if (s->nt == 0) {
        if (mode == 1) {
            u64 ms = lg & masters(s, p);
            u64 mn = ms & ~SM(tr);
            if (mn) return pick_max(mn, tr);
            if (ms) return pick_max(ms, tr);
            /* en uzun koz-dışı rengin en küçüğü */
            int bs = -1, bl = 0;
            for (int su = 0; su < 4; su++) if (su != tr) { int l = popc(lg & SM(su)); if (l > bl) { bl = l; bs = su; } }
            if (bs >= 0) return lowbit(lg & SM(bs));
            return pick_min(lg, tr);
        }
        return pick_min(lg, tr);
    }
    int w = cur_winner_card(s);
    u64 win = 0, m = lg;
    while (m) { int c = lowbit(m); m &= m - 1; if (beats(c, w, tr)) win |= 1ULL << c; }
    int last = (s->nt == s->n - 1);
    if (mode == 1) {
        if (win) return last ? pick_min(win, tr) : pick_max(win, tr);
        return pick_min(lg, tr);
    }
    if (mode == -1) {
        u64 lose = lg & ~win;
        if (lose) return pick_max(lose, tr);
        return pick_max(lg, tr);
    }
    u64 lose = lg & ~win;
    if (lose) return pick_min(lose, tr);
    return pick_min(lg, tr);
}

static void rollout(St *s, Rng *rng) {
    while (s->played < s->H) {
        int p = to_play(s);
        u64 lg = legal(s, p);
        apply_card(s, p, heuristic(s, p, lg, 0.0, rng));
    }
}

/* Oyuncu p'nin bakış açısından bilinmeyen kartları diğer ellere dağıt */
static int sample_world(const St *s, int p, St *w, Rng *rng) {
    int cards[64], nc = 0;
    u64 unk = s->deck & ~s->seen & ~s->hand[p];
    while (unk) { cards[nc++] = lowbit(unk); unk &= unk - 1; }
    int need[MAXP];
    for (int attempt = 0; attempt < 30; attempt++) {
        *w = *s;
        for (int q = 0; q < s->n; q++) { need[q] = popc(s->hand[q]); if (q != p) w->hand[q] = 0; }
        for (int i = nc - 1; i > 0; i--) { int j = rint_(rng, i + 1); int t = cards[i]; cards[i] = cards[j]; cards[j] = t; }
        int ok = 1;
        for (int i = 0; i < nc && ok; i++) {
            int c = cards[i], su = SUIT(c);
            int tot = 0, cand[MAXP], wt[MAXP], kc = 0;
            for (int q = 0; q < s->n; q++) {
                if (q == p || need[q] == 0) continue;
                if (attempt < 25 && (s->vmask[q] >> su & 1)) continue;
                cand[kc] = q; wt[kc] = need[q]; tot += need[q]; kc++;
            }
            if (!kc) { ok = 0; break; }
            int r = rint_(rng, tot), q = cand[0];
            for (int j = 0; j < kc; j++) { if (r < wt[j]) { q = cand[j]; break; } r -= wt[j]; }
            w->hand[q] |= 1ULL << c; need[q]--;
        }
        if (ok) return 1;
    }
    return 0;
}

static int pimc(const St *s, int p, int K, Rng *rng) {
    u64 lg = legal(s, p);
    if (popc(lg) == 1) return lowbit(lg);
    double sum[64]; memset(sum, 0, sizeof(sum));
    St w, x;
    for (int k = 0; k < K; k++) {
        if (!sample_world(s, p, &w, rng)) continue;
        u64 m = lg;
        while (m) {
            int c = lowbit(m); m &= m - 1;
            x = w;
            apply_card(&x, p, c);
            rollout(&x, rng);
            sum[c] += score_of(&x, p);
        }
    }
    int best = -1; double bv = -1e18;
    u64 m = lg;
    while (m) { int c = lowbit(m); m &= m - 1; if (sum[c] > bv) { bv = sum[c]; best = c; } }
    return best;
}

/* ---------------- Botlar ---------------- */
typedef struct {
    int level;    /* 0 A, 1 M, 2 E */
    int K; double eps;
    Model *m;
    int native;
    char name[8];
} Bot;

static void bot_init(Bot *b, char lv, Model *m, int native) {
    b->m = m; b->native = native;
    if (lv == 'E') { b->level = 2; b->K = 16; b->eps = 0; }
    else if (lv == 'M') { b->level = 1; b->K = 3; b->eps = 0; }
    else { b->level = 0; b->K = 0; b->eps = 0.20; }
    snprintf(b->name, sizeof(b->name), "%c%s", lv, native ? "h" : "");
}

static int bot_play(Bot *b, const St *s, int p, Rng *rng) {
    if (b->K > 0) return pimc(s, p, b->K, rng);
    return heuristic(s, p, legal(s, p), b->eps, rng);
}

static int best_suit(u64 h) {
    int bs = 0, bv = -1;
    for (int su = 0; su < 4; su++) {
        u64 x = h & SM(su);
        int v = popc(x) * 10;
        for (int r = 9; r < 13; r++) if (x >> (13 * su + r) & 1) v += r - 8;
        if (v > bv) { bv = v; bs = su; }
    }
    return bs;
}

/* hibritte koz sahibi değilken dağılım: 4 renk üzerinden ortalama */
static void def_dist(const Bot *b, u64 h, int n, int H, double *out) {
    double tmp[NT];
    for (int t = 0; t < NT; t++) out[t] = 0;
    for (int su = 0; su < 4; su++) {
        if (b->native) {
            model_dist(b->m, 4, h, su, n, H, tmp);
            for (int t = 0; t < NT; t++) out[t] += tmp[t] / 4;
        } else {
            model_dist(b->m, 1, h, su, n, H, tmp);
            for (int t = 0; t < NT; t++) out[t] += 0.5 * tmp[t] / 4;
            model_dist(b->m, 2, h, su, n, H, tmp);
            for (int t = 0; t < NT; t++) out[t] += 0.5 * tmp[t] / 4;
        }
    }
}

/* ---------------- Bir el ---------------- */
typedef struct {
    int lo[MAXP], hi[MAXP], tricks[MAXP], score[MAXP], decl;
    int hcp[MAXP], maxlen[MAXP], tlen[MAXP];
} HandRes;

static void deal(St *s, Rng *rng) {
    int cards[52], nc = 0;
    for (int c = 0; c < 52; c++) if (s->n == 4 || RANK(c) != 0) cards[nc++] = c;
    for (int i = nc - 1; i > 0; i--) { int j = rint_(rng, i + 1); int t = cards[i]; cards[i] = cards[j]; cards[j] = t; }
    s->deck = 0;
    for (int i = 0; i < nc; i++) s->deck |= 1ULL << cards[i];
    for (int q = 0; q < s->n; q++) { s->hand[q] = 0; for (int i = 0; i < s->H; i++) s->hand[q] |= 1ULL << cards[q * s->H + i]; }
}

static void play_hand(int game, int n, int scoring, Bot **seat, Rng *rng, HandRes *res, Model *rec, Rng *drng) {
    St s; memset(&s, 0, sizeof(s));
    s.n = n; s.H = (n == 4) ? 13 : 16; s.game = game; s.scoring = scoring;
    if (!drng) drng = rng;
    deal(&s, drng);
    int deal_trump = rint_(drng, 4);
    int H = s.H;
    int order[MAXP]; for (int i = 0; i < n; i++) order[i] = (1 + i) % n; /* dağıtan = koltuk 0 */
    double D[NT], E[NT];

    if (game == G_BATAK) {
        int minbid = (n == 4) ? 5 : 6;
        int mx[MAXP];
        for (int q = 0; q < n; q++) {
            Bot *b = seat[q];
            int su = best_suit(s.hand[q]);
            model_dist(b->m, 0, s.hand[q], su, n, H, D);
            double tail = 0; mx[q] = -1;
            for (int t = H; t >= minbid; t--) { tail += D[t]; if (tail >= 0.5) { mx[q] = t; break; } }
        }
        int win = -1, wv = -1, sec = -1;
        for (int i = 0; i < n; i++) { int q = order[i]; if (mx[q] > wv) { sec = wv; wv = mx[q]; win = q; } else if (mx[q] > sec) sec = mx[q]; }
        if (wv < 0) { win = order[0]; s.bid = minbid; }
        else { int b = sec + 1; if (b < minbid) b = minbid; if (b > wv) b = wv; s.bid = b; }
        s.decl = win; s.trump = best_suit(s.hand[win]); s.leader = win;
        for (int q = 0; q < n; q++) { s.tlo[q] = H; s.thi[q] = H; s.lo[q] = (q == win) ? s.bid : 0; s.hi[q] = H; }
    } else if (game == G_OHELL) {
        s.trump = deal_trump; s.decl = -1; s.leader = order[0];
        int sum = 0;
        for (int i = 0; i < n; i++) {
            int q = order[i];
            model_dist(seat[q]->m, 2, s.hand[q], s.trump, n, H, D);
            int forb = (i == n - 1) ? H - sum : -1;
            int bb = 0; double bv = -1;
            for (int t = 0; t <= H; t++) { if (t == forb) continue; double v = D[t] * (10 + t); if (v > bv) { bv = v; bb = t; } }
            s.lo[q] = s.hi[q] = bb; s.tlo[q] = s.thi[q] = bb; sum += bb;
        }
    } else {
        int gmax = (scoring == 0) ? 6 : H;
        int maxlo = -1;
        for (int i = 0; i < n; i++) {
            int q = order[i]; Bot *b = seat[q];
            int su = best_suit(s.hand[q]);
            model_dist(b->m, b->native ? 3 : 0, s.hand[q], su, n, H, D);
            def_dist(b, s.hand[q], n, H, E);
            double cD[NT + 1], cE[NT + 1]; cD[0] = cE[0] = 0;
            for (int t = 0; t < NT; t++) { cD[t + 1] = cD[t] + D[t]; cE[t + 1] = cE[t] + E[t]; }
            double pdecl_if_top = pow(0.6, n - 1 - i);
            int bl = 0, bh = 0; double bv = -1e18;
            for (int lo = 0; lo <= H; lo++) for (int hi = lo; hi <= H && hi - lo <= gmax; hi++) {
                int g = hi - lo; double S = 10.0 * (H - 2 * g);
                double PD = cD[hi + 1] - cD[lo], PE = cE[hi + 1] - cE[lo];
                double vD, vE;
                if (scoring == 0) { vD = PD * S - (1 - PD) * 50; vE = PE * S - (1 - PE) * 50; }
                else if (S > 0) { vD = (2 * PD - 1) * S; vE = (2 * PE - 1) * S; }
                else { vD = vE = S; }
                double pd = (lo > maxlo) ? pdecl_if_top : 0;
                double v = pd * vD + (1 - pd) * vE;
                if (v > bv + 1e-9) { bv = v; bl = lo; bh = hi; }
            }
            s.lo[q] = bl; s.hi[q] = bh; s.tlo[q] = bl; s.thi[q] = bh;
            if (bl > maxlo) maxlo = bl;
        }
        int d = order[0];
        for (int i = 1; i < n; i++) {
            int q = order[i];
            if (s.lo[q] > s.lo[d] || (s.lo[q] == s.lo[d] && (s.hi[q] - s.lo[q]) < (s.hi[d] - s.lo[d]))) d = q;
        }
        s.decl = d; s.trump = best_suit(s.hand[d]); s.leader = d;
    }

    u64 h0[MAXP]; for (int q = 0; q < n; q++) h0[q] = s.hand[q];
    while (s.played < H) {
        int p = to_play(&s);
        int c = bot_play(seat[p], &s, p, rng);
        apply_card(&s, p, c);
    }
    for (int q = 0; q < n; q++) {
        res->lo[q] = s.lo[q]; res->hi[q] = s.hi[q]; res->tricks[q] = s.tricks[q]; res->score[q] = score_of(&s, q);
    }
    res->decl = s.decl;
    for (int q = 0; q < n; q++) {
        int hc = 0, ml = 0;
        for (int su = 0; su < 4; su++) {
            u64 x = h0[q] & SM(su); int l = popc(x); if (l > ml) ml = l;
            for (int r = 9; r < 13; r++) if (x >> (13 * su + r) & 1) hc += r - 8;
        }
        res->hcp[q] = hc; res->maxlen[q] = ml; res->tlen[q] = popc(h0[q] & SM(s.trump));
    }
    if (rec) {
        for (int q = 0; q < n; q++) {
            int role;
            if (game == G_BATAK) role = (q == s.decl) ? 0 : 1;
            else if (game == G_OHELL) role = 2;
            else role = (q == s.decl) ? 3 : 4;
            model_record(rec, role, h0[q], s.trump, s.tricks[q]);
        }
    }
}

static int parse_game(const char *g) {
    if (!strcmp(g, "batak")) return G_BATAK;
    if (!strcmp(g, "ohell")) return G_OHELL;
    if (!strcmp(g, "hybrid")) return G_HYBRID;
    fprintf(stderr, "bilinmeyen oyun %s\n", g); exit(1);
}

static Model *load_model(const char *path) {
    Model *m = calloc(1, sizeof(Model));
    FILE *f = fopen(path, "rb");
    if (f) { if (fread(m, sizeof(Model), 1, f) != 1) { fprintf(stderr, "model okunamadi %s\n", path); exit(1); } fclose(f); }
    return m;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "kullanim: bkz. kaynak\n"); return 1; }
    if (!strcmp(argv[1], "train")) {
        if (argc < 8) return 1;
        int game = parse_game(argv[2]); int n = atoi(argv[3]); char lv = argv[4][0];
        long hands = atol(argv[5]); const char *out = argv[6];
        Rng rng = { (u64)atoll(argv[7]) * 0x9E3779B97F4A7C15ULL + 1 };
        int scoring = argc > 8 ? atoi(argv[8]) : 0;
        Model *m = load_model(out); /* var olan modelin üzerine devam (uzman: önce batak sonra ohell) */
        Bot b[MAXP]; Bot *seat[MAXP];
        for (int q = 0; q < n; q++) { bot_init(&b[q], lv, m, game == G_HYBRID); seat[q] = &b[q]; }
        HandRes r;
        for (long i = 0; i < hands; i++) play_hand(game, n, scoring, seat, &rng, &r, m, NULL);
        FILE *f = fopen(out, "wb"); fwrite(m, sizeof(Model), 1, f); fclose(f);
        return 0;
    }
    if (!strcmp(argv[1], "run")) {
        if (argc < 8) return 1;
        int game = parse_game(argv[2]); int n = atoi(argv[3]); long hands = atol(argv[4]);
        Rng rng = { (u64)atoll(argv[5]) * 0x9E3779B97F4A7C15ULL + 7 };
        int scoring = atoi(argv[6]); const char *csv = argv[7];
        if (argc < 8 + n) { fprintf(stderr, "bot sayisi eksik\n"); return 1; }
        Bot b[MAXP];
        for (int j = 0; j < n; j++) {
            char spec[512]; strncpy(spec, argv[8 + j], 511); spec[511] = 0;
            char *lv = strtok(spec, ":"); char *mp = strtok(NULL, ":"); char *md = strtok(NULL, ":");
            char *nm = strtok(NULL, ":");
            bot_init(&b[j], lv[0], load_model(mp), md && md[0] == 'n');
            if (nm) snprintf(b[j].name, sizeof(b[j].name), "%s", nm);
        }
        const char *ds = getenv("DEALSEED");
        u64 dseed = ds ? (u64)atoll(ds) : 0;
        FILE *f = fopen(csv, "w");
        fprintf(f, "hand,slot,bot,seat,declarer,lo,hi,tricks,score,hcp,maxlen,tlen\n");
        HandRes r; Bot *seat[MAXP]; int slot_of_seat[MAXP];
        for (long i = 0; i < hands; i++) {
            for (int j = 0; j < n; j++) { int st = (int)((j + i) % n); seat[st] = &b[j]; slot_of_seat[st] = j; }
            Rng dr = { (dseed ^ ((u64)i * 0xD1B54A32D192ED03ULL)) * 0x9E3779B97F4A7C15ULL + 12345 };
            for (int z = 0; z < 4; z++) rnext(&dr);
            play_hand(game, n, scoring, seat, &rng, &r, NULL, ds ? &dr : NULL);
            for (int st = 0; st < n; st++) {
                int j = slot_of_seat[st];
                fprintf(f, "%ld,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d\n", i, j, b[j].name, st, r.decl == st, r.lo[st], r.hi[st], r.tricks[st], r.score[st], r.hcp[st], r.maxlen[st], r.tlen[st]);
            }
        }
        fclose(f);
        return 0;
    }
    return 1;
}
