import unittest
from random import Random

from app.ai import mcts, minimax
from r03_benchmark import random_move
from r03_scenarios import ATTACK_OR_BLOCK, BUILD_FORK, DRAW, FULL_CENTER, position


class BaselineTests(unittest.TestCase):
    def test_seeded_random_moves_stay_legal_through_a_game(self):
        # Replay different board shapes, including the final position with one gap.
        first, repeat = Random(481), Random(481)
        game = position(())
        for col in DRAW:
            legal = game.get_valid_moves()
            self.assertIsNone(mcts.winner(game.board))
            original = game.clone()
            move = random_move(game, first)
            self.assertIn(move, legal)
            self.assertEqual(move, random_move(game, repeat))
            self.assertEqual(game, original)
            game.apply_move(col)
        self.assertIsNone(mcts.winner(game.board))
        self.assertEqual(game.get_valid_moves(), [])
        with self.assertRaises(ValueError):
            random_move(game, first)

    def test_full_column_cannot_be_selected_or_played(self):
        game = position(FULL_CENTER)
        for seed in range(32):
            self.assertNotEqual(random_move(game, Random(seed)), 3)
        for illegal in (3, -1, 7):
            with self.subTest(illegal=illegal), self.assertRaises(ValueError):
                game.apply_move(illegal)


class TacticalTests(unittest.TestCase):
    def test_both_agents_block_instead_of_building_their_own_threat(self):
        game = position(ATTACK_OR_BLOCK)
        self.assertEqual(minimax.choose_move(game, 2, mcts.winner), 1)
        self.assertEqual(mcts.choose_move(game, "easy", rng=Random(481)), 1)
        # The tempting attack in 4 loses immediately to a vertical four in 1.
        self.assertIsNone(mcts.play(game, 4))
        self.assertEqual(mcts.play(game, 1), 1)

    def test_fork_leaves_a_winning_reply_against_every_defense(self):
        game = position(BUILD_FORK)
        self.assertIsNone(mcts.play(game, 3))
        for col in game.get_valid_moves():
            defense = game.clone()
            self.assertIsNone(mcts.play(defense, col))
            self.assertTrue(any(mcts.play(defense.clone(), c) == 1
                                for c in (0, 4)))


if __name__ == "__main__":
    unittest.main()
