"""Run from backend: python r03_benchmark.py --pairs 10 --seed 481 --difficulty easy"""
import argparse
import csv
from itertools import combinations
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import median
from time import perf_counter_ns

from app.ai import mcts, minimax
from app.ai.evaluation import evaluate_board
from app.game.board import GameState
from r03_scenarios import TACTICS, position

DEPTH = {"easy": 2, "medium": 4, "hard": 6}
# Reachable, nonterminal positions. Columns numbered 0-6.
POSITIONS = {"empty": [], "center": [3, 2, 3, 2], "edge": [0, 1, 0, 1, 2, 3],
             "must_block": [0, 6, 1, 6, 2], "can_win": [3, 0, 3, 0, 2, 0, 5]}


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def random_move(game, rng):
    """Choose a column on the active board with the tournament's seeded RNG."""
    legal = game.get_valid_moves()
    if not legal:
        raise ValueError("No available moves.")
    return rng.choice(legal)


def game_result(first, second, difficulty, seed):
    """Same seed is reused for the return leg; each strategy has its own RNG."""
    rng = {"mcts": Random(2 * seed), "random": Random(2 * seed + 1)}
    game, history = GameState(), []
    elapsed, decisions = [0, 0], [0, 0]
    while True:
        i = game.current_player - 1
        agent = (first, second)[i]
        start = perf_counter_ns()
        if agent == "random":
            col = random_move(game, rng[agent])
        elif agent == "mcts":
            col = mcts.choose_move(game, difficulty, rng=rng[agent])
        else:
            col = minimax.choose_move(game, DEPTH[difficulty], mcts.winner)
        elapsed[i] += perf_counter_ns() - start
        decisions[i] += 1
        history.append(str(col))
        result = mcts.play(game, col)
        if result or not game.get_valid_moves():
            break
    return dict(seed=seed, difficulty=difficulty, first=first, second=second,
                winner=(first, second)[result-1] if result else "draw",
                first_moves=decisions[0], second_moves=decisions[1],
                first_total_ms=round(elapsed[0]/1e6, 4), second_total_ms=round(elapsed[1]/1e6, 4),
                columns_0_to_6=" ".join(history))


def pruning_comparison(depth=3):
    # Benchmark-only: use Diego's reference directly. The game never imports tests.
    reference = run_path(str(Path(__file__).parent / "tests" / "test_alpha_beta.py"))["reference_minimax"]
    rows = []
    for name, moves in POSITIONS.items():
        game = GameState()
        for col in moves:
            assert mcts.play(game, col) is None
        timings = {"unpruned": [], "alpha_beta": []}
        counts, scores = {}, {}
        for rep in range(4):
            for agent in (list(timings) if rep % 2 == 0 else reversed(list(timings))):
                nodes = 0
                def counted(board):
                    nonlocal nodes
                    nodes += 1
                    return mcts.winner(board)
                args = (game, depth, game.current_player, counted)
                start = perf_counter_ns()
                score = (reference(*args) if agent == "unpruned"
                         else minimax.minimax(*args, float("-inf"), float("inf")))
                timings[agent].append((perf_counter_ns() - start) / 1e6)
                counts[agent], scores[agent] = nodes, score
        if scores["alpha_beta"] != scores["unpruned"]:
            raise AssertionError(f"Different minimax scores for {name}: {scores}")
        rows.append(dict(position=name, depth=depth, score=scores["alpha_beta"],
                         unpruned_nodes=counts["unpruned"], alpha_beta_nodes=counts["alpha_beta"],
                         unpruned_median_ms=round(median(timings["unpruned"]), 3),
                         alpha_beta_median_ms=round(median(timings["alpha_beta"]), 3)))
    return rows


def tactical_comparison():
    rows = []
    for name, history, expected in TACTICS:
        game = position(history)
        scores = {}
        for col in game.get_valid_moves():
            child = game.clone()
            child.apply_move(col)
            scores[col] = evaluate_board(child, game.current_player)
        best = max(scores.values())
        rows.append(dict(
            scenario=name, moves=" ".join(map(str, history)), expected=expected,
            static_best_columns=" ".join(str(c) for c in scores if scores[c] == best),
            static_best_score=best, static_expected_score=scores[expected],
            minimax_depth2=minimax.choose_move(game, 2, mcts.winner),
            minimax_depth4=minimax.choose_move(game, 4, mcts.winner),
        ))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pairs", type=int, default=10, help="seed pairs per matchup")
    parser.add_argument("--seed", type=int, default=481)
    parser.add_argument("--difficulty", choices=DEPTH, default="easy")
    parser.add_argument("--out", type=Path, default=Path("results/r03"))
    parser.add_argument("--tactics-only", action="store_true",
                        help="write tactics.csv for fixed boards without playing a tournament")
    args = parser.parse_args()
    if args.pairs < 1:
        parser.error("--pairs must be positive")
    args.out.mkdir(parents=True, exist_ok=True)
    if args.tactics_only:
        write_rows(args.out / "tactics.csv", tactical_comparison())
        print("Saved tactics.csv to", args.out)
        return
    games, summary = [], []
    for a, b in combinations(("mcts", "minimax", "random"), 2):
        matches = []
        for seed in range(args.seed, args.seed + args.pairs):
            for x, y in ((a, b), (b, a)):
                matches.append(game_result(x, y, args.difficulty, seed))
        games.extend(matches)
        for agent, opponent in ((a, b), (b, a)):
            elapsed = moves = 0
            for g in matches:
                side = "first" if g["first"] == agent else "second"
                elapsed += g[f"{side}_total_ms"]
                moves += g[f"{side}_moves"]
            row = dict(strategy=agent, opponent=opponent, difficulty=args.difficulty,
                       wins=sum(g["winner"] == agent for g in matches),
                       losses=sum(g["winner"] == opponent for g in matches),
                       draws=sum(g["winner"] == "draw" for g in matches),
                       mean_ms_per_move=round(elapsed / moves, 3))
            summary.append(row)
            print(agent, "vs", opponent, "W/L/D:", row["wins"], row["losses"], row["draws"],
                  "| ms/move:", row["mean_ms_per_move"])
    write_rows(args.out / "games.csv", games)
    write_rows(args.out / "summary.csv", summary)
    write_rows(args.out / "pruning.csv", pruning_comparison())
    print("Saved games.csv, summary.csv and pruning.csv to", args.out)


if __name__ == "__main__":
    main()
