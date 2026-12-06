# Rules

This file summarises the rules used in the simulation. The first-round scoring formula and the formula proposed afterwards are listed separately. Turkish version: [rules_tr.md](rules_tr.md).

Terminology: *Batak* is a Turkish auction-whist game; *King* (Rıfkı) is a Turkish compendium game; the *declarer* (deklaran) is the player who chooses trumps.

## Common rules

- Standard 52-card deck; Ace high, 2 low.
- 4 players: 13 cards each. 3 players: 16 cards each plus a 4-card kitty (gömü) that goes to the declarer.
- If any player holds no Jack, Queen or King, the cards are redealt.
- Players must follow suit and must beat the trick if they can (must-overtake).
- A player void in the led suit must trump; if a trump is already on the table they must overtrump if able, otherwise underruff.

## Game A – Range-bidding Oh Hell

- The declarer rotates every deal and only chooses trumps; there is no auction.
- Starting left of the declarer, every player bids a range [a, b]; the declarer bids last.
- g = b − a (range width), n = number of tricks played.
- **First-round formula:** hit +10 · (n − g), miss −10 · (n − g).
- **Current proposal (after round two):** D = 10 · (n − 2g); hit +D, miss −|D|. Narrow ranges are rewarded and widths of 7 or more score negative even when hit.

## Game B – Range-bidding Batak

- The auction is held in ranges with a minimum lower bound of 5 (8 with 3 players). A narrower range outranks a wider one; at equal width the higher lower bound wins.
- The winner chooses trumps and leads. Other players score +10 per trick.
- Declarer: hit +10 · (n − g), miss −10 · (n − g). A ×2 multiplier was also tested in round one and found unnecessary.

## Modules

| Module | Rule |
| --- | --- |
| M1 | A void player must trump only with a trump that would win the trick (borrowed from Call Break). |
| M2 | On a trump lead, a player who cannot beat the highest trump may play any card. |
| M3 | M2 extended to all suits: a player who cannot beat the led suit need not follow. |
| M4 | The declarer chooses the number of tricks k (1–13); in the blind version before seeing the cards, after which the remaining cards are drawn and exchanged in turn. |
| M5 | Captured cards earn one tenth of King's penalty values as a bonus (K♥ +32, Queen +10, King and Jack +6, other hearts +3). |

## King add-on

Trump deals in King get an auction (minimum 5). The declarer scores +50 × tricks taken if the bid is made, −50 × bid if not.
