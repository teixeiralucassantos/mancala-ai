from mancala_ai import best_move, legal_moves, sow

START = [4, 4, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4, 0]


class TestLegalMoves:
    def test_lists_only_players_own_nonempty_pits(self):
        assert legal_moves(START, "A") == [0, 1, 2, 3, 4, 5]


class TestSowBasics:
    def test_landing_the_last_seed_in_own_store_earns_an_extra_turn(self):
        board, extra = sow(START, "A", 2)
        assert extra is True
        assert board[6] == 1

    def test_landing_in_opponent_territory_does_not_earn_an_extra_turn(self):
        board, extra = sow(START, "A", 5)
        assert extra is False

    def test_sowing_never_places_a_seed_in_the_opponents_store(self):
        big_board = [13, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        board, _ = sow(big_board, "A", 0)
        assert board[13] == 0


class TestCapture:
    def test_landing_in_an_own_empty_pit_captures_it_plus_the_opposite_pit(self):
        board = [1, 0, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4, 0]
        result, extra = sow(board, "A", 0)
        assert extra is False
        assert result[1] == 0
        assert result[11] == 0
        assert result[6] == 5

    def test_seed_count_is_conserved_through_a_capture(self):
        board = [1, 0, 4, 4, 4, 4, 0, 4, 4, 4, 4, 4, 4, 0]
        result, _ = sow(board, "A", 0)
        assert sum(result) == sum(board)

    def test_wrapping_all_the_way_back_to_an_own_now_empty_pit_still_captures(self):
        """Sowing 13 seeds from pit 0 wraps past the skipped
        opponent store and lands the final seed back in pit 0
        itself (empty again after being picked up) - still a valid
        capture trigger, taking pit 0 plus the opposite pit 12."""
        big_board = [13, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        result, _ = sow(big_board, "A", 0)
        assert result[0] == 0
        assert result[12] == 0
        assert result[6] == 3
        assert sum(result) == 13


class TestBestMove:
    def test_always_returns_a_legal_move(self):
        move = best_move(START, "A", depth=4)
        assert move in legal_moves(START, "A")

    def test_returns_none_when_no_move_is_legal(self):
        empty_side = [0, 0, 0, 0, 0, 0, 10, 4, 4, 4, 4, 4, 4, 10]
        assert best_move(empty_side, "A", depth=4) is None
