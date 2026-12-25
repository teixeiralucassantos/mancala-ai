"""A Mancala (Kalah) AI - built from scratch - picks moves by
minimax search with alpha-beta pruning, correctly handling the two
rules that make Kalah's turn structure unlike most other
two-player games: an extra turn for landing in your own store, and
a capture for landing your last seed in an own empty pit.

## Board layout

The board is 14 ints: indices 0-5 are player A's 6 pits, index 6 is
A's store; indices 7-12 are player B's 6 pits, index 13 is B's
store. Sowing distributes one seed per pit moving around this
circular layout, *skipping the opponent's store entirely* - a core
Mancala rule that a sowed seed never lands in the other player's
store.

## Why landing in your own store grants another turn, not a
turn-alternation

If the very last seed sown lands exactly in the sowing player's own
store, that player immediately moves again, with the turn never
passing to the opponent - this is why `sow` reports whether an
extra turn was earned, and why the search tree recurses with the
*same* player on that branch instead of switching to the opponent,
unlike the strict strict-alternation most other turn-based games
follow.

## Why a capture requires the pit to have been empty before landing

If the last seed sown lands in one of the sowing player's own pits
and that pit held *zero* seeds right before this seed (so it now
holds exactly 1), the player captures every seed in that pit plus
every seed in the directly opposite pit, both going to their store.
Checking the count equals exactly 1 *after* placing the seed is the
simplest correct way to detect "this pit was empty before" without
needing to track prior state separately.
"""

from __future__ import annotations

__all__ = ["legal_moves", "sow", "best_move"]


def _own_pits(player):
    return range(0, 6) if player == "A" else range(7, 13)


def _own_store(player):
    return 6 if player == "A" else 13


def _opponent_store(player):
    return 13 if player == "A" else 6


def _opponent(player):
    return "B" if player == "A" else "A"


def legal_moves(board, player):
    """Returns the list of pit indices `player` may sow from."""
    return [pit for pit in _own_pits(player) if board[pit] > 0]


def sow(board, player, pit):
    """Sows the seeds in `pit` (owned by `player`), skipping the
    opponent's store, applying the capture rule where it applies.
    Returns `(new_board, earned_extra_turn)`."""
    new_board = list(board)
    seeds = new_board[pit]
    new_board[pit] = 0
    opponent_store = _opponent_store(player)

    index = pit
    while seeds > 0:
        index = (index + 1) % 14
        if index == opponent_store:
            continue
        new_board[index] += 1
        seeds -= 1
    last_index = index

    if last_index == _own_store(player):
        return new_board, True

    if last_index in _own_pits(player) and new_board[last_index] == 1:
        opposite_index = 12 - last_index
        captured = new_board[opposite_index] + new_board[last_index]
        new_board[opposite_index] = 0
        new_board[last_index] = 0
        new_board[_own_store(player)] += captured

    return new_board, False


def _evaluate(board, perspective):
    return board[_own_store(perspective)] - board[_opponent_store(perspective)]


def _game_over(board):
    return not legal_moves(board, "A") or not legal_moves(board, "B")


def _minimax(board, player, perspective, depth, alpha, beta):
    if depth == 0 or _game_over(board):
        return _evaluate(board, perspective)

    moves = legal_moves(board, player)
    is_maximizing = player == perspective
    best = float("-inf") if is_maximizing else float("inf")

    for pit in moves:
        new_board, extra_turn = sow(board, player, pit)
        next_player = player if extra_turn else _opponent(player)
        score = _minimax(new_board, next_player, perspective, depth - 1, alpha, beta)

        if is_maximizing:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)
        if alpha >= beta:
            break

    return best


def best_move(board, player, depth=6):
    """Returns the best pit index for `player` to sow from,
    searched `depth` plies ahead, or `None` if no move is legal."""
    moves = legal_moves(board, player)
    if not moves:
        return None

    best_score = float("-inf")
    chosen = moves[0]

    for pit in moves:
        new_board, extra_turn = sow(board, player, pit)
        next_player = player if extra_turn else _opponent(player)
        score = _minimax(new_board, next_player, player, depth - 1, float("-inf"), float("inf"))
        if score > best_score:
            best_score = score
            chosen = pit

    return chosen
