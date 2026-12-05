from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException

from app.ai.mcts import choose_move as choose_mcts_move
from app.api.schemas import (
    AIMoveRequest,
    GameCreateRequest,
    GameStateResponse,
    MoveInfo,
    MoveRequest,
)
from app.game.rules import check_winner, is_draw
from app.services.game_service import (
    apply_ai_move,
    apply_player_move,
    create_game,
    get_ai_move,
    get_game,
)

router = APIRouter(prefix="/api/games", tags=["Games"])


def get_winner_checker() -> Callable:
    return check_winner


def get_mcts_selector() -> Callable | None:
    """Return the MCTS implementation."""
    return choose_mcts_move


def build_response(game_id, game):
    """Convert a GameState into an API response."""
    winner = check_winner(game.board)

    if winner is not None:
        status = "win"
    elif is_draw(game.board):
        status = "draw"
    else:
        status = "ongoing"

    return GameStateResponse(
        game_id=game_id,
        board=game.board,
        current_player=game.current_player,
        status=status,
        winner=winner,
        last_move=None,
    )


@router.post("", response_model=GameStateResponse, status_code=201)
def create_game_endpoint(request: GameCreateRequest | None = None):
    mode = request.mode if request else "human-ai"
    game_id, game = create_game(mode)
    return build_response(game_id, game)


@router.get("/{game_id}", response_model=GameStateResponse)
def get_game_endpoint(game_id: str):
    game = get_game(game_id)

    if game is None:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        )

    return build_response(game_id, game)


@router.post(
    "/{game_id}/moves",
    response_model=GameStateResponse,
)
def player_move_endpoint(game_id: str, request: MoveRequest):
    try:
        game, row = apply_player_move(game_id, request.column)

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        ) from None

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from None

    response = build_response(game_id, game)

    response.last_move = MoveInfo(
        row=row,
        column=request.column,
        player=game.board[row][request.column],
    )
    return response


@router.post("/{game_id}/ai-move")
def ai_move_endpoint(
    game_id: str,
    request: AIMoveRequest,
    check_winner: Callable = Depends(get_winner_checker),
    mcts_selector: Callable | None = Depends(get_mcts_selector),
):
    try:
        decision = get_ai_move(
            game_id,
            request.algorithm,
            request.difficulty,
            check_winner,
            mcts_selector=mcts_selector,
        )

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        ) from None

    except NotImplementedError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from None

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from None

    return {
        "column": decision.column,
        "metrics": {
            "decision_time_ms": decision.metrics.decision_time_ms,
            "work_count": decision.metrics.work_count,
            "work_unit": decision.metrics.work_unit,
        },
    }


@router.post("/{game_id}/ai-turn")
def ai_turn_endpoint(
    game_id: str,
    request: AIMoveRequest,
    check_winner: Callable = Depends(get_winner_checker),
    mcts_selector: Callable | None = Depends(get_mcts_selector),
):
    try:
        decision = get_ai_move(
            game_id,
            request.algorithm,
            request.difficulty,
            check_winner,
            mcts_selector=mcts_selector,
        )

        game, row = apply_ai_move(game_id, decision.column)

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Game not found",
        ) from None

    except NotImplementedError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from None

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from None

    response = build_response(game_id, game)

    response.last_move = MoveInfo(
        row=row,
        column=decision.column,
        player=2,
    )

    return {
        **response.model_dump(),
        "metrics": {
            "decision_time_ms": decision.metrics.decision_time_ms,
            "work_count": decision.metrics.work_count,
            "work_unit": decision.metrics.work_unit,
        },
    }
