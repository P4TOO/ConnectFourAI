
from app.game.board import ROWS, COLUMNS, EMPTY


# Checks horizontal, vertical, and diagonal wins.
def check_winner(board):
    directions = [(0, 1), (1, 0), (1, 1), (-1, 1)]

    for row in range(ROWS):
        for column in range(COLUMNS):
            player = board[row][column]

            if player == EMPTY:
                continue

            for dr, dc in directions:
                if all(
                    0 <= row + i * dr < ROWS
                    and 0 <= column + i * dc < COLUMNS
                    and board[row + i * dr][column + i * dc] == player
                    for i in range(4)
                ):
                    return player

    return None


# Checks if the board is full with no winner.
def is_draw(board):
    return (
        check_winner(board) is None
        and all(cell != EMPTY for row in board for cell in row)
    )
