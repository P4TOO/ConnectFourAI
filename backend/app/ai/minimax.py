from collections.abc import Callable

from app.game.board import GameState

from app.ai.evaluation import evaluate_board

from dataclasses import dataclass


@dataclass
class SearchStats:
    nodes_visited: int = 0


# Evaluate score of gamestate (Rewarding & Punishment) called in both player and AI turn
def minimax(
    simulated_game: GameState,
    depth: int,
    ai_player: int,
    check_winner: Callable,
    alpha: float,
    beta: float,
    stats: SearchStats | None = None,
) -> int:
    if stats is not None:
        stats.nodes_visited += 1
    
    winner = check_winner(simulated_game.board)

    if winner is not None:
        # AI wins
        if winner == ai_player:
            return 1_000_000 + depth
        # Player wins
        elif winner != ai_player:
            return -1_000_000 - depth

    # Get available columns
    available_columns = simulated_game.get_valid_moves()

    # All columns are full
    if len(available_columns) == 0:
        return 0

    # Depth reaches zero
    if depth == 0:
        return evaluate_board(simulated_game, ai_player)

    if simulated_game.current_player == ai_player:
        best_score = float("-inf")
    else:
        best_score = float("inf")

    # Select available column
    for column in available_columns:
        # Create copy of game
        clone_game = simulated_game.clone()

        # Simulate move
        clone_game.apply_move(column)

        score = minimax(clone_game, depth - 1, ai_player, check_winner, alpha, beta, stats)

        if simulated_game.current_player == ai_player:
            best_score = max(score, best_score)
            alpha = max(alpha, best_score)
        else:
            best_score = min(score, best_score)
            beta = min(beta, best_score)

        if alpha >= beta:
            break

    return best_score


# Find the best move the AI can make (Called only during AI turn)
def choose_move(
    game: GameState,
    depth: int,
    check_winner: Callable,
    stats: SearchStats | None = None,
) -> int:
    winner = check_winner(game.board)

    if winner is not None:
        raise ValueError("Game is already over.")

    # Get all available columns
    available_columns = game.get_valid_moves()

    if len(available_columns) == 0:
        raise ValueError("No available moves.")

    if depth <= 0:
        raise ValueError("Depth must be greater than zero.")

    best_score = float("-inf")
    best_column = -1
    ai_player = game.current_player
    alpha = float("-inf")
    beta = float("inf")

    for column in available_columns:
        # Create copy of game
        clone_game = game.clone()

        # Simulate move
        clone_game.apply_move(column)

        score = minimax(clone_game, depth - 1, ai_player, check_winner, alpha, beta, stats)

        if score > best_score:
            best_column = column
            best_score = score
            alpha = score

    return best_column
