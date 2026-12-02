"""Scripted Connect Four positions for tests and benchmarks. Columns are 0–6."""
from app.game.board import GameState

WIN_BEFORE_BLOCK = (0, 6, 1, 6, 2, 6)
MUST_BLOCK = (0, 6, 1, 6, 2)
BUILD_FORK = (1, 6, 2, 6)
ATTACK_OR_BLOCK = (1, 3, 1, 5, 1)
FULL_CENTER = (3,) * 6

# A completed game from the medium tournament; prefixes are also legal positions.
DRAW = (1, 3, 5, 3, 2, 2, 5, 1, 5, 5, 2, 3, 3, 4,
        4, 0, 0, 4, 4, 1, 1, 2, 3, 0, 0, 4, 1, 0,
        1, 3, 4, 0, 5, 5, 2, 2, 6, 6, 6, 6, 6, 6)

# Position, move history, and expected column from the Connect Four tactics.
TACTICS = (
    ("win before blocking", WIN_BEFORE_BLOCK, 3),
    ("block a horizontal three", MUST_BLOCK, 3),
    ("make two winning threats", BUILD_FORK, 3),
    ("block instead of attacking", ATTACK_OR_BLOCK, 1),
)


def position(moves):
    """Return a fresh board each time so agents can share a move history."""
    game = GameState()
    for column in moves:
        game.apply_move(column)
    return game
