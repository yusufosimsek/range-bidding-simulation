"""Unit tests for trick-play rules and scoring.
El oynama kurallari ve puanlama icin birim testleri.

Run / Calistirma: python -m pytest tests
"""
import os
import random
import sys
from math import comb

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))
from engine import legal_moves, best_range, card_reward  # noqa: E402
from games import game_a, game_b  # noqa: E402

SPADES, DIAMONDS, HEARTS, CLUBS = 0, 1, 2, 3


def card(suit, rank):
    """rank 2..14 (Ace = 14) / deger 2..14 (As = 14)"""
    return suit * 13 + (rank - 2)


def test_void_must_underruff():
    """EN: void in the led suit -> must play a trump, even a losing one.
    TR: acilan renk yoksa kaybeden koz da olsa koz atmak zorunludur."""
    hand = [card(DIAMONDS, 9), card(HEARTS, 3), card(CLUBS, 4)]
    trick = [card(SPADES, 5), card(DIAMONDS, 10)]
    assert legal_moves(hand, trick, DIAMONDS, ()) == [card(DIAMONDS, 9)]


def test_m1_no_ruff_when_trump_cannot_win():
    """EN: Module 1 frees the player when their trump cannot win.
    TR: Modul 1, kozu eli alamayan oyuncuyu serbest birakir."""
    hand = [card(DIAMONDS, 9), card(HEARTS, 3), card(CLUBS, 4)]
    trick = [card(SPADES, 5), card(DIAMONDS, 10)]
    assert set(legal_moves(hand, trick, DIAMONDS, ('M1',))) == set(hand)


def test_m2_free_discard_on_trump_lead():
    """EN: Module 2 - a trump lead you cannot beat need not be followed.
    TR: Modul 2 - gecilemeyen koz acilisinda renk izlemek gerekmez."""
    hand = [card(DIAMONDS, 9), card(HEARTS, 3)]
    assert legal_moves(hand, [card(DIAMONDS, 14)], DIAMONDS, ()) == [card(DIAMONDS, 9)]
    assert set(legal_moves(hand, [card(DIAMONDS, 14)], DIAMONDS, ('M2',))) == set(hand)


def test_must_overtake_when_able():
    """EN: a player who can beat the trick must do so.  TR: gecebilen gecmek zorundadir."""
    hand = [card(SPADES, 3), card(SPADES, 9), card(HEARTS, 3)]
    assert legal_moves(hand, [card(SPADES, 7)], DIAMONDS, ()) == [card(SPADES, 9)]


def test_m2_plain_suit_unchanged_m3_frees():
    """EN: Module 2 leaves plain suits alone; Module 3 frees them too.
    TR: Modul 2 duz renkleri etkilemez; Modul 3 onlari da serbest birakir."""
    hand = [card(SPADES, 3), card(HEARTS, 3)]
    assert legal_moves(hand, [card(SPADES, 7)], DIAMONDS, ('M2',)) == [card(SPADES, 3)]
    assert set(legal_moves(hand, [card(SPADES, 7)], DIAMONDS, ('M3',))) == set(hand)


def test_card_rewards_total_144():
    """EN: Module 5 rewards sum to 144 per deal.  TR: Modul 5 odulleri el basina 144 eder."""
    assert sum(card_reward(c) for c in range(52)) == 144


def test_certain_distribution_gives_point_bid():
    """EN: with a certain outcome the best range is a point bid.
    TR: sonuc kesinse en iyi aralik nokta tahminidir."""
    p = [0.0] * 14
    p[5] = 1.0
    ev, a, b, P = best_range(p, 13)
    assert (a, b) == (5, 5) and ev == 130


def test_wide_range_penalty_cannot_be_exploited():
    """EN: with c = 2, very wide ranges score negative whether hit or not.
    TR: c = 2 iken cok genis araliklar tutsa da tutmasa da eksi yazar."""
    p = [1 / 14] * 14
    ev, a, b, P = best_range(p, 13, c=2)
    assert b - a < 7


def test_tricks_sum_to_hand_size():
    """EN: tricks taken always add up to the number of tricks played.
    TR: alinan eller toplami her zaman oynanan el sayisina esittir."""
    rng = random.Random(0)
    for i in range(20):
        assert sum(r['taken'] for r in game_a(rng, decl=i % 4, K=8)) == 13
        assert sum(r['taken'] for r in game_a(rng, np_=3, decl=i % 3, K=8)) == 16
    assert 0 <= game_b(rng, K=8)['taken'] <= 13


def test_redeal_probability_exact():
    """EN: exact probability that some hand has no J/Q/K (inclusion-exclusion).
    TR: bir elde hic vale/kiz/papaz olmamasinin kesin olasiligi (icerme-dislama)."""
    exact = sum((-1) ** (j + 1) * comb(4, j) * comb(40, 13 * j) / comb(52, 13 * j) for j in range(1, 4))
    assert abs(exact - 0.0755) < 0.001
