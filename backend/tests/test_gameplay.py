from fastapi.testclient import TestClient

from app.ai.difficulty import Difficulty
from app.ai.minimax import choose_move
from app.game.board import GameState
from app.game.rules import check_winner
from app.main import app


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


def test_human_vs_human_turns():
    with TestClient(app) as client:
        game = client.post("/api/games", json={"mode": "human-human"}).json()

        game_id = game["game_id"]

        first = client.post(f"/api/games/{game_id}/moves", json={"column": 0})

        assert first.status_code == 200
        assert first.json()["current_player"] == 2

        second = client.post(f"/api/games/{game_id}/moves", json={"column": 1})

        assert second.status_code == 200
        assert second.json()["current_player"] == 1
        assert second.json()["board"][5][0] == 1
        assert second.json()["board"][5][1] == 2


def test_automatic_ai_turn():
    with TestClient(app) as client:
        game = client.post("/api/games").json()
        game_id = game["game_id"]

        human = client.post(f"/api/games/{game_id}/moves", json={"column": 3})

        assert human.status_code == 200

        ai = client.post(f"/api/games/{game_id}/ai-turn", json={"difficulty": "easy"})

        assert ai.status_code == 200
        assert ai.json()["current_player"] == 1
        assert ai.json()["last_move"]["player"] == 2
        assert ai.json()["metrics"]["decision_time_ms"] >= 0


def test_automatic_mcts_turn():
    with TestClient(app) as client:
        game = client.post("/api/games").json()
        game_id = game["game_id"]

        # Human makes the opening move.
        human = client.post(
            f"/api/games/{game_id}/moves",
            json={"column": 3},
        )
        assert human.status_code == 200

        # Real MCTS selects and applies its move.
        ai = client.post(
            f"/api/games/{game_id}/ai-turn",
            json={
                "algorithm": "mcts",
                "difficulty": "easy",
            },
        )

        assert ai.status_code == 200

        data = ai.json()

        assert data["current_player"] == 1
        assert data["last_move"]["player"] == 2
        assert 0 <= data["last_move"]["column"] <= 6
        assert data["metrics"]["decision_time_ms"] >= 0

        # Both players should have exactly one piece.
        cells = [cell for row in data["board"] for cell in row]

        assert cells.count(1) == 1
        assert cells.count(2) == 1


def test_no_moves_after_win():
    with TestClient(app) as client:
        game = client.post("/api/games", json={"mode": "human-human"}).json()

        game_id = game["game_id"]

        for column in [0, 1, 0, 1, 0, 1, 0]:
            response = client.post(
                f"/api/games/{game_id}/moves", json={"column": column}
            )
            assert response.status_code == 200

        assert response.json()["status"] == "win"
        assert response.json()["winner"] == 1

        extra_move = client.post(f"/api/games/{game_id}/moves", json={"column": 2})

        assert extra_move.status_code == 400


def test_full_column_rejected():
    with TestClient(app) as client:
        game = client.post("/api/games", json={"mode": "human-human"}).json()

        game_id = game["game_id"]

        for _ in range(6):
            response = client.post(f"/api/games/{game_id}/moves", json={"column": 0})
            assert response.status_code == 200

        response = client.post(f"/api/games/{game_id}/moves", json={"column": 0})

        assert response.status_code == 400


def test_draw_detection():
    from app.game.rules import is_draw

    board = [
        [1, 1, 2, 2, 1, 1, 2],
        [2, 2, 1, 1, 2, 2, 1],
        [1, 1, 2, 2, 1, 1, 2],
        [2, 2, 1, 1, 2, 2, 1],
        [1, 1, 2, 2, 1, 1, 2],
        [2, 2, 1, 1, 2, 2, 1],
    ]

    assert check_winner(board) is None
    assert is_draw(board)
