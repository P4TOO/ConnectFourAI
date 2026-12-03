from collections.abc import Callable
from uuid import uuid4
from time import perf_counter

from app.ai.difficulty import parse_difficulty
from app.ai.algorithm import AlgorithmId, parse_algorithm
from app.ai.minimax import choose_move, SearchStats
from app.game.board import GameState, PLAYER_ONE, PLAYER_TWO
from app.game.rules import check_winner, is_draw
from app.ai.metrics import AIMetrics, AIDecision

# In-memory storage for active games.
games: dict[str, GameState] = {}


# Creates a new board and assigns a unique ID

def create_game(mode: str = "human-ai") -> tuple[str, GameState]:
    """Create and store a new Connect Four game."""
    game_id = str(uuid4())
    game = GameState(mode=mode)

    games[game_id] = game

    return game_id, game.clone()


# Finds a game using its ID
def get_game(game_id: str) -> GameState | None:
    """Return an independent copy of an existing game."""
    game = games.get(game_id)

    if game is None:
        return None

    return game.clone()


# Saves move in the authoritative Python game state, returns clone of the updated board and the row where the piece landed


def apply_player_move(game_id: str, column: int) -> tuple[GameState, int]:
    """Apply a human move to a stored game."""

    game = games.get(game_id)

    if game is None:
        raise KeyError("Game not found")

    if check_winner(game.board) is not None or is_draw(game.board):
        raise ValueError("Game is already over.")

    if game.mode == "human-ai" and game.current_player != PLAYER_ONE:
        raise ValueError("It is not the human player's turn.")

    row = game.apply_move(column)

    return game.clone(), row


def get_ai_move(
    game_id: str,
    algorithm: str,
    difficulty: str,
    check_winner: Callable,
    mcts_selector: Callable | None = None,
) -> AIDecision:
    clone_game = get_game(game_id)
    validate_ai_game(clone_game)

    if check_winner(clone_game.board) is not None:
        raise ValueError("Game is already over.")

    selected_algorithm = parse_algorithm(algorithm)

    work_count = None
    work_unit = None

    if selected_algorithm == AlgorithmId.MINIMAX:
        selected_difficulty = parse_difficulty(difficulty)

        # Prepare the AI's independent game state
        ai_game = clone_game.clone()

        stats = SearchStats()

        start_time = perf_counter()
        column = choose_move(ai_game, selected_difficulty, check_winner, stats)

        # Stop measuring after the AI finishes
        elapsed_ms = (perf_counter() - start_time) * 1000

        work_count = stats.nodes_visited
        work_unit = "nodes"
    elif selected_algorithm == AlgorithmId.MCTS:
        if mcts_selector is None:
            raise NotImplementedError("MCTS is not integrated yet.")

        ai_game = clone_game.clone()

        start_time = perf_counter()
        column = mcts_selector(ai_game, difficulty)
        elapsed_ms = (perf_counter() - start_time) * 1000
    else:
        raise ValueError("Invalid algorithm.")

    # Shared validation for all algorithms
    validate_ai_move(clone_game, column)

    return AIDecision(
        column=column,
        metrics=AIMetrics(
            decision_time_ms=elapsed_ms,
            work_count=work_count,
            work_unit=work_unit,
        ),
    )


def validate_ai_game(game: GameState | None) -> None:
    if game is None:
        raise KeyError("Game couldn't be found")

    if game.current_player != PLAYER_TWO:
        raise ValueError("It is not the AI player's turn")

    if not game.get_valid_moves():
        raise ValueError("No available moves.")


def validate_ai_move(game: GameState, column: int) -> None:
    if type(column) is not int:
        raise ValueError("Invalid data type selected by AI.")
    if column not in game.get_valid_moves():
        raise ValueError("Invalid Column Selected by AI.")


# Applies the AI's selected move to the actual game board.
def apply_ai_move(game_id: str, column: int) -> tuple[GameState, int]:
    game = games.get(game_id)

    validate_ai_game(game)

    if check_winner(game.board) is not None or is_draw(game.board):
        raise ValueError("Game is already over.")

    validate_ai_move(game, column)

    row = game.apply_move(column)

    return game.clone(), row
