import unittest
from random import Random

from app.ai import mcts
from app.game.board import GameState


def position(moves):
    game = GameState()
    for col in moves:
        game.apply_move(col)
    return game


class MctsTests(unittest.TestCase):
    def test_takes_a_win_before_blocking_the_opponent(self):
        game = position([0, 6, 1, 6, 2, 6])
        self.assertEqual(mcts.search(game, 50, Random(3)), (3, 0))

    def test_blocks_when_that_is_the_only_safe_reply(self):
        game = position([0, 6, 1, 6, 2])
        self.assertEqual(mcts.search(game, 50, Random(3)), (3, 0))

    def test_refuses_finished_games(self):
        won = position([0, 1, 0, 1, 0, 1, 0])
        drawn = GameState(board=[[1, 1, 2, 2, 1, 1, 2] if r % 2 == 0 else
                                 [2, 2, 1, 1, 2, 2, 1] for r in range(6)], move_count=42)
        self.assertIsNone(mcts.winner(drawn.board))
        for game in (won, drawn):
            with self.assertRaises(ValueError):
                mcts.choose_move(game, "medium")

    def test_seeded_search_is_repeatable_and_leaves_input_untouched(self):
        game = position([3, 3, 3, 3, 3, 3])
        before = game.clone()
        for budget in mcts.BUDGETS.values():
            result = mcts.search(game, budget, Random(481))
            self.assertEqual(result, mcts.search(game, budget, Random(481)))
            move, used = result
            self.assertIn(move, [0, 1, 2, 4, 5, 6])
            self.assertEqual(used, budget)
            self.assertEqual(game, before)

    def test_diagonal_wins_in_both_directions(self):
        moves = [0, 1, 1, 2, 4, 2, 2, 3, 4, 3, 5, 3, 3]
        for sequence in (moves, [6-m for m in moves]):
            self.assertIsNone(mcts.winner(position(sequence[:-1]).board))
            self.assertEqual(mcts.winner(position(sequence).board), 1)

    def test_endgame_search_finds_a_win_beyond_one_move(self):
        # Eight empty cells. Exhaustive play gives a win from 2 and a loss from 3.
        game = position([5,1,5,5,1,5,0,6,1,0,0,2,3,6,6,3,1,0,3,6,3,5,2,2,0,1,5,4,0,1,6,2,6,3])
        self.assertEqual(mcts.search(game, 400, Random(481)), (2, 400))

    def test_rejects_unknown_difficulty_or_nonpositive_budget(self):
        with self.assertRaises(ValueError):
            mcts.choose_move(GameState(), "expert")
        with self.assertRaises(ValueError):
            mcts.search(GameState(), 0)


if __name__ == "__main__":
    unittest.main()
