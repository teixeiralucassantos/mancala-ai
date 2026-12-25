# mancala-ai

A Mancala (Kalah) AI - built entirely from scratch - picks moves by
minimax search with alpha-beta pruning, correctly handling the two
rules that make Kalah's turn structure unlike most other
two-player games: an extra turn for landing in your own store, and
a capture for landing your last seed in an own empty pit.

## Decisions worth knowing

- **Board layout**: 14 ints - indices 0-5 are player A's pits,
  index 6 is A's store; indices 7-12 are player B's pits, index 13
  is B's store. Sowing skips the opponent's store entirely, a core
  rule of the game.
- **Landing in your own store grants another turn, not
  alternation**: if the last seed sown lands exactly in the sowing
  player's own store, that player moves again - the search tree
  recurses with the same player on that branch instead of switching
  to the opponent.
- **A capture needs the pit to have been empty *before* this
  landing**: checking that the pit holds exactly 1 seed *after*
  placing it is the simplest correct way to detect "this pit was
  empty before", without tracking prior state separately.
- **A wraparound can capture from your own starting pit**: sowing
  enough seeds to circle all the way back past the board can land
  the final seed back in the very pit it started from (now empty
  again, since it was emptied to be sown) - this still correctly
  triggers a capture if the opposite pit has seeds, a genuine rule
  interaction verified by hand during testing.

## Usage

```python
from mancala_ai import best_move, sow

move = best_move(board, "A", depth=6)
board, extra_turn = sow(board, "A", move)
```

## Tests

`pytest` (9 tests, including the wraparound self-capture case and a
seed-conservation check) plus an end-to-end demo: a full self-played
game from the standard starting position, confirming seeds stay
conserved at 48 throughout and the game terminates.

- `test_wrapping_all_the_way_back_to_an_own_now_empty_pit_still_captures`
  is the strongest available correctness check - an initial hand
  calculation for this exact scenario was wrong (it missed that the
  13th seed wraps back into the now-empty starting pit and triggers
  a capture), and this test locks in the corrected, verified
  expectation.

## Known limitations

- Fixed-depth minimax with a simple store-difference heuristic, not
  an opening book or endgame-perfect solver - plays reasonably but
  not optimally in the midgame.
- Does not implement the "Big Mancala" or "no-landing-in-empty-pit"
  variant rules some rulesets use - this is standard Kalah only.
