# Connect Four: tournament results and tactical checks

We compared Monte Carlo Tree Search (MCTS) with alpha-beta minimax and a player that picks a random legal column. Each of the three matchups started from an empty board and used ten seeds (481–490). We played twice per seed, swapping the starting player. That gave us 20 games per matchup on easy and another 20 on medium: 120 games altogether. Easy used up to 50 MCTS simulations or minimax depth 2; medium used up to 150 simulations or depth 4. MCTS could return early for an immediate win or a single safe reply.

## Which opponent played better?

| Matchup | Easy: wins / losses / draws | Medium: wins / losses / draws |
|---|---:|---:|
| MCTS vs. random | 19 / 1 / 0 | 20 / 0 / 0 |
| MCTS vs. minimax | 0 / 20 / 0 | 3 / 16 / 1 |
| Minimax vs. random | 20 / 0 / 0 | 20 / 0 / 0 |

The counts are from the first player named in each row, regardless of who moved first. Against random play, MCTS won 39 of 40 games and minimax won all 40. Playing each other was a better test of the difference: minimax won all 20 games on easy and 16 of 20 on medium. On medium it won eight games from each starting position. Starting order alone does not explain that result.

The timing comparison changed with difficulty. In their direct matches, minimax was faster on easy (1.67 ms per move versus 2.68 ms for MCTS). On medium, MCTS was faster (6.71 ms versus 30.80 ms for minimax) but won fewer games. We timed each Python move decision, including early returns, and divided the total time by the number of moves that strategy made. These values exclude browser and network time. Search depths and simulation budgets are different units of work. This experiment compares the game's difficulty settings; it does not compare the algorithms at equal time budgets. We did not run a hard tournament.

## What did looking ahead change?

We checked four scripted positions. For each legal move, we scored the resulting board from the moving player's perspective using the existing evaluation function. We compared the highest-scoring move with the expected tactical move and the actual choices at minimax depths 2 and 4. Column numbers below run from 0 to 6.

| Position | Expected column | Static score favors | Minimax depth 2 | Minimax depth 4 |
|---|---:|---:|---:|---:|
| Win immediately instead of blocking | 3 | 3 | 3 | 3 |
| Block a horizontal three | 3 | 3 | 3 | 3 |
| Create two winning threats | 3 | 3 | 3 | 3 |
| Block instead of building an attack | 1 | 4 | 1 | 1 |

The last row shows why the distinction matters. Play columns **1, 3, 1, 5, 1** from an empty board. Player 1 now has three pieces stacked in column 1. For Player 2 the scoring function rates an attack in column 4 at **92**, above the block in column 1 at **26**. But column 4 lets Player 1 win on the very next turn. Both minimax depths see that reply and block. MCTS also blocks because its immediate-safety check leaves only one candidate. We kept the position as a regression test. No change to the scoring weights was needed for the tested search depths.

In a separate pruning check, we compared Diego's unpruned minimax reference with his alpha-beta implementation at depth 3 on five nonterminal boards. The two searches returned identical scores in all five. On the empty board the unpruned search visited 400 nodes; alpha-beta visited 219, a reduction of 181 nodes (45.25%). These counts measure the pruning effect on that position, not the strength of the heuristic.

## Reproducing the results

The tournament data comes from the implementation recorded at commit `521e158`. The original game histories, summary tables, and pruning counts are in [easy](../../backend/experiments/r03-easy/) and [medium](../../backend/experiments/r03-medium/). The follow-up [tactical results](../../backend/experiments/r03-tactics/tactics.csv) record the four positions above. Run these commands from `backend` with the project requirements installed. They write new results under `results/`, leaving the recorded CSVs intact.

```sh
python -m pytest -q
python r03_benchmark.py --tactics-only --out results/tactics
python r03_benchmark.py --difficulty easy --pairs 10 --seed 481 --out results/easy
python r03_benchmark.py --difficulty medium --pairs 10 --seed 481 --out results/medium
```

We reran the tournament and tactical checks on the integrated build (`d7d4480`) using the same settings and seeds (481–490). All 120 games reproduced the original move sequences and outcomes. The four tactical checks and the pruning scores and node counts also matched. The timing figures above are from the original run; elapsed time varies by machine.

**Team contributions:** Jose Hidalgo (MCTS and evaluation); Diego Salas (minimax, alpha-beta pruning and the unpruned reference); April Perez (frontend board). The tournament calls the backend algorithms directly.
