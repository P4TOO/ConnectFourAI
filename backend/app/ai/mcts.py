"""Monte Carlo Tree Search for the team's Connect Four GameState."""
from dataclasses import dataclass, field
from math import log, sqrt
from random import Random

from app.game.board import COLUMNS, EMPTY, ROWS, GameState

# Number of simulated games when the move is not forced.
BUDGETS = {"easy": 50, "medium": 150, "hard": 400}
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


def won_at(board, row, col):
    """Only four lines through the last piece can contain a new win."""
    piece = board[row][col]
    if piece == EMPTY:
        return False
    for dr, dc in DIRECTIONS:
        length = 1
        for sign in (-1, 1):
            r, c = row + sign * dr, col + sign * dc
            while 0 <= r < ROWS and 0 <= c < COLUMNS and board[r][c] == piece:
                length += 1
                r, c = r + sign * dr, c + sign * dc
        if length >= 4:
            return True
    return False


def winner(board):
    """Full-board check for an input position with no known last move."""
    for r, row in enumerate(board):
        for c, piece in enumerate(row):
            if piece != EMPTY and won_at(board, r, c):
                return piece
    return None


@dataclass
class Node:
    move: int | None
    player: int  # player who made the incoming move; unused on the root
    untried: list[int]
    children: list["Node"] = field(default_factory=list)
    visits: int = 0
    points: float = 0.0


def play(game, column):
    player = game.current_player
    row = game.apply_move(column)
    return player if won_at(game.board, row, column) else None


def candidate_moves(game, legal):
    """Take a win now; otherwise avoid giving up a win in one reply if possible."""
    wins, safe = [], []
    for col in legal:
        child = game.clone()
        if play(child, col) is not None:
            wins.append(col)
        elif not any(play(child.clone(), reply) is not None for reply in child.get_valid_moves()):
            safe.append(col)
    return wins, safe or legal


def search(game: GameState, simulations: int, rng: Random | None = None) -> tuple[int, int]:
    """Return a zero-based column and number of rollouts actually run."""
    if type(simulations) is not int or simulations < 1:
        raise ValueError("simulations must be a positive integer")
    legal = game.get_valid_moves()
    if not legal or winner(game.board) is not None:
        raise ValueError("Game is already over.")
    rng = rng if rng is not None else Random()
    wins, candidates = candidate_moves(game, legal)
    if wins or len(candidates) == 1:
        return rng.choice(wins or candidates), 0
    root = Node(None, EMPTY, candidates.copy())

    for _ in range(simulations):
        state, node, path = game.clone(), root, []
        result = None
        # Selection: balance a child's average return against how little we have tried it.
        while not node.untried and node.children:
            parent_visits = node.visits
            node = max(node.children, key=lambda c: c.points / c.visits
                       + sqrt(2 * log(parent_visits) / c.visits))
            result = play(state, node.move)
            path.append(node)

        # Expansion: add one legal child before simulating the rest of the game.
        if result is None and node.untried:
            move = node.untried.pop(rng.randrange(len(node.untried)))
            player = state.current_player
            result = play(state, move)
            child = Node(move, player, state.get_valid_moves() if result is None else [])
            node.children.append(child)
            path.append(child)

        # Simulation: both players make random legal moves until a win or draw.
        while result is None:
            moves = state.get_valid_moves()
            if not moves:
                break
            result = play(state, rng.choice(moves))

        # Each child records the outcome for the player who chose that move.
        root.visits += 1
        for visited in path:
            visited.visits += 1
            visited.points += 0.5 if result is None else float(visited.player == result)

    most_visits = max(child.visits for child in root.children)
    return rng.choice([c.move for c in root.children if c.visits == most_visits]), simulations


def choose_move(game: GameState, difficulty: str, *, rng: Random | None = None) -> int:
    """Selector compatible with the backend's (game, difficulty) interface."""
    key = difficulty.strip().lower()
    if key not in BUDGETS:
        raise ValueError("Difficulty must be easy, medium, or hard.")
    return search(game, BUDGETS[key], rng)[0]
