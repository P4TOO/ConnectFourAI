# MCTS and AI Evaluation (R03)

Adds the Monte Carlo Tree Search (MCTS) opponent, unit tests, benchmark scripts, and evaluation results for Connect Four. Run all commands below from the `backend` folder.

## Running Tests and Benchmarks

    python -m unittest discover -s tests -p test_mcts.py -v
    python -m pytest -q
    python r03_benchmark.py --difficulty easy --pairs 10 --seed 481 --out results/easy
    python r03_benchmark.py --difficulty medium --pairs 10 --seed 481 --out results/medium

`test_mcts.py` only uses the Python standard library. The full test suite and benchmark script use the existing packages in `backend/requirements.txt`. Each benchmark run outputs `games.csv` (per-game outcomes and move history), `summary.csv` (win/loss/draw totals and mean move time), and `pruning.csv` (unpruned vs. alpha-beta node counts on five fixed positions).

## MCTS Implementation

`app.ai.mcts.choose_move(game, difficulty)` returns a 0-based column index without mutating the input `GameState`. Simulation budgets are set to 50 (easy), 150 (medium), and 400 (hard). Before searching, the AI checks for an immediate win and filters out moves that would let the opponent win on the next turn, if a safe alternative exists. If it can win immediately or only one candidate remains, `search` returns a column without running any simulations. A seeded `random.Random` instance can be passed in for reproducible benchmarks.

Each iteration copies the board, selects down the tree using UCB1, expands one untried move, runs a random legal playout to a terminal state, and backpropagates rewards (`1.0` win, `0.5` draw, `0.0` loss) from the perspective of the player who made each move. After the simulation budget finishes, the most-visited root child is returned (breaking ties randomly).

## Benchmark Summary

See [Tournament results and tactical checks](evaluation.md) for the report text, a worked board example, and commands to reproduce the checks.

![Wins, losses, and draws for each matchup](match-results.svg)

| Matchup (first-listed perspective) | Easy W/L/D | Medium W/L/D |
|---|---:|---:|
| MCTS vs random | 19 / 1 / 0 | 20 / 0 / 0 |
| MCTS vs alpha-beta minimax | 0 / 20 / 0 | 3 / 16 / 1 |
| Alpha-beta minimax vs random | 20 / 0 / 0 | 20 / 0 / 0 |

Setup: 120 total games across 10 seed pairs (481-490), swapping who moves first in every pair, across three matchups and two difficulty tiers (Easy: minimax depth 2 vs. 50 MCTS simulations; Medium: minimax depth 4 vs. 150 simulations).

Across both difficulty settings, MCTS won 39 of 40 games against random play, and minimax won all 40. Head-to-head, minimax won 36 of 40 games, MCTS won 3, and 1 ended in a draw. In Medium head-to-head matches, MCTS averaged 6.71 ms/move and alpha-beta minimax averaged 30.80 ms/move (Python backend only; excludes network/UI overhead).

For the pruning check, the existing unpruned reference in `tests/test_alpha_beta.py` and the alpha-beta minimax function were run on five nonterminal boards at depth 3. Both returned identical evaluation scores on every position. On an empty board, unpruned minimax visited 400 nodes versus 219 nodes with alpha-beta pruning.

Raw CSV outputs are stored in `backend/experiments/r03-easy/` and `backend/experiments/r03-medium/`. Hard difficulty (depth 6 vs. 400 simulations) can be run with `--difficulty hard`.

## Integration Notes

- **Backend (Diego):** Wire `app.ai.mcts.choose_move(game, difficulty)` into the shared AI selector. To collect rollout counts alongside the move, call `mcts.search(game, mcts.BUDGETS[difficulty])` once and time that call. The win-detection helper in `mcts.py` can be swapped for a shared board win checker once merged.
- **Frontend (April):** Send the selected algorithm (`"minimax"` or `"mcts"`) and difficulty with each AI move request. Once the backend returns move metrics, import `MatchStats` from `./components/MatchStats` in `App.jsx`, pass them to `<MatchStats strategy={selectedAlgorithm} game={game} metrics={lastAiMetrics} />`, and clear `lastAiMetrics` when a new game starts.
- None of the shared routes, schemas, or existing `App.jsx` files were modified on this branch.
