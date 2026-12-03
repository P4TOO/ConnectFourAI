
from app.game.board import GameState
from app.game.rules import check_winner
from app.ai.minimax import choose_move
from app.ai.difficulty import Difficulty


def test_hard_ai_blocks_human_win():
    game = GameState()

    game.board[5] = [1, 1, 1, 0, 2, 2, 0]
    game.current_player = 2

    column = choose_move(
        game,
        Difficulty.HARD,
        check_winner,
    )

    assert column == 3
