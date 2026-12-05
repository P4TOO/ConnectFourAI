
import { useEffect, useRef, useState } from "react";
import {
  createGame,
  getGame,
  makePlayerMove,
  makeAiMove,
} from "./services/api";

function App() {
  const [game, setGame] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const requestPending = useRef(false);
  const [aiEnabled, setAiEnabled] = useState(true);
  const [aiThinking, setAiThinking] = useState(false);
  const [aiMetrics, setAiMetrics] = useState(null);
  const [difficulty, setDifficulty] = useState("medium");
  const [matchDifficulty, setMatchDifficulty] = useState("medium");
  const [algorithm, setAlgorithm] = useState("minimax");
  const [matchAlgorithm, setMatchAlgorithm] = useState("minimax");
  const [gameMode, setGameMode] = useState("human-ai");
  const [matchMode, setMatchMode] = useState("human-ai");


  useEffect(() => {
    let active = true;


    createGame()
      .then((data) => {
        if (active) setGame(data);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);
  useEffect(() => {
    if (
      !aiEnabled ||
      !game ||
      game.current_player !== 2 ||
      game.status !== "ongoing" ||
      requestPending.current
    ) {
      return;
    }

    let cancelled = false;

    async function playAiTurn() {
      requestPending.current = true;
      setAiThinking(true);
      setError("");

      try {
        const updatedGame = await makeAiMove(
          game.game_id,
          matchDifficulty,
          matchAlgorithm
        );

        if (!cancelled) {
          setGame(updatedGame);
          setAiMetrics(updatedGame.metrics ?? null);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        requestPending.current = false;

        if (!cancelled) {
          setAiThinking(false);
        }
      }
    }

    playAiTurn();

    return () => {
      cancelled = true;
    };
  }, [game, aiEnabled, matchDifficulty, matchAlgorithm]);

  async function handleColumnClick(column) {
    if (
      !game ||
      (matchMode === "human-ai" && game.current_player !== 1) ||
      game.status !== "ongoing" ||
      requestPending.current
    ) {
      return;
    }

    requestPending.current = true;
    setLoading(true);
    setError("");

    try {
      const updatedGame = await makePlayerMove(
        game.game_id,
        column
      );
      setGame(updatedGame);
    } catch (err) {
      setError(err.message);
    } finally {
      requestPending.current = false;
      setLoading(false);
    }
  }

  async function handleNewGame() {
    if (requestPending.current) return;

    requestPending.current = true;
    setLoading(true);
    setError("");

    try {
      const newGame = await createGame(gameMode);
      setGame(newGame);
      setAiMetrics(null);
      setMatchDifficulty(difficulty);
      setMatchAlgorithm(algorithm);
      setMatchMode(gameMode);
      setAiEnabled(gameMode === "human-ai");
    } catch (err) {
      setError(err.message);
    } finally {
      requestPending.current = false;
      setLoading(false);
    }
  }

  async function handleRefresh() {
    if (!game || requestPending.current) return;

    requestPending.current = true;
    setLoading(true);
    setError("");

    try {
      const updatedGame = await getGame(game.game_id);
      setGame(updatedGame);
    } catch (err) {
      setError(err.message);
    } finally {
      requestPending.current = false;
      setLoading(false);
    }
  }

  return (
    <main style={{ padding: "2rem", textAlign: "center" }}>
      <h1>ConnectFourAI</h1>
      <p>Connect Four — Human vs. AI</p>
      <p>Drop four pieces in a row to win!</p>

      <div style={{ margin: "20px auto" }}>
        <label htmlFor="gameMode">Game Mode: </label>

        <select
          id="gameMode"
          value={gameMode}
          onChange={(event) => setGameMode(event.target.value)}
          style={{
            padding: "8px 12px",
            borderRadius: "8px",
            marginLeft: "10px",
            fontSize: "16px",
            cursor: "pointer",
          }}
        >
          <option value="human-ai">Human vs. AI</option>
          <option value="human-human">Human vs. Human</option>
        </select>
      </div>

      <div style={{ margin: "20px auto" }}>
        <label htmlFor="algorithm">AI Algorithm: </label>

        <select
          id="algorithm"
          value={algorithm}
          onChange={(event) => setAlgorithm(event.target.value)}
        >
          <option value="minimax">Minimax (Alpha-Beta)</option>
          <option value="mcts">Monte Carlo Tree Search (MCTS)</option>
        </select>
      </div>

      <div style={{ margin: "20px auto" }}>
        <label htmlFor="difficulty">
          AI Difficulty:{" "}
        </label>

        <select
          id="difficulty"
          value={difficulty}
          onChange={(event) => setDifficulty(event.target.value)}
          style={{
            padding: "8px 12px",
            borderRadius: "8px",
            marginLeft: "10px",
            fontSize: "16px",
            cursor: "pointer",
          }}
        >
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
      </div>

      <p style={{ marginBottom: "15px", color: "#a5b4fc" }}>
        Selected difficulty: {difficulty.charAt(0).toUpperCase() + difficulty.slice(1)}
      </p>

      <p style={{ color: "#a5b4fc" }}>
        Current match difficulty: {matchDifficulty.charAt(0).toUpperCase() + matchDifficulty.slice(1)}
      </p>


      <button
        type="button"
        onClick={handleNewGame}
        disabled={loading || aiThinking}
        style={{
          padding: "10px 20px",
          borderRadius: "8px",
          backgroundColor: "#2563eb",
          color: "white",
          border: "none",
          cursor: loading ? "not-allowed" : "pointer",
          fontSize: "16px",
          marginBottom: "15px",
        }}
      >
        New Game
      </button>


      {error && <p style={{ color: "red" }}>{error}</p>}




      {game && (
        <>
          <p>Game ID: {game.game_id}</p>

          <div role="status" aria-live="polite" aria-atomic="true">
            <p>


              {game.status === "ongoing"
                ? matchMode === "human-human"
                  ? `Player ${game.current_player}'s turn!`
                  : game.current_player === 1
                    ? "Your turn! Choose a column."
                    : "AI's turn. Please wait..."
                : game.winner
                  ? matchMode === "human-human"
                    ? `Player ${game.winner} wins!`
                    : game.winner === 1
                      ? "You win!"
                      : "AI wins!"
                  : "Game over! It's a draw."}


            </p>
          </div>



          <div
            data-game-board
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(7, minmax(0, 1fr))",
              gap: "clamp(3px, 1vw, 8px)",
              justifyContent: "center",
              margin: "20px auto",
              padding: "clamp(6px, 2vw, 15px)",
              backgroundColor: "#2563eb",
              borderRadius: "15px",
              width: "100%",
              maxWidth: "550px",
              boxSizing: "border-box",
              boxShadow: "0 8px 20px rgba(0,0,0,0.3)",
            }}
          >

            {game.board.flatMap((row, rowIndex) =>
              row.map((cell, colIndex) => (
                <button
                  key={`${rowIndex}-${colIndex}`}
                  aria-label={`Row ${rowIndex + 1}, column ${colIndex + 1}: ${cell === 1
                    ? "Red piece"
                    : cell === 2
                      ? "Yellow piece"
                      : "Empty"
                    }. Activate to drop a piece in column ${colIndex + 1}`} tabIndex={rowIndex === 0 ? 0 : -1}
                  onKeyDown={(event) => {
                    if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
                      event.preventDefault();

                      const direction = event.key === "ArrowRight" ? 1 : -1;
                      const nextColumn = (colIndex + direction + 7) % 7;

                      const nextButton = event.currentTarget
                        .closest("[data-game-board]")
                        ?.querySelector(
                          `[data-column="${nextColumn}"][data-row="0"]`
                        );

                      nextButton?.focus();
                    }
                  }}
                  data-column={colIndex}
                  data-row={rowIndex}

                  onClick={() => handleColumnClick(colIndex)}
                  aria-disabled={
                    loading ||
                    aiThinking ||
                    (matchMode === "human-ai" && game.current_player !== 1) ||
                    game.status !== "ongoing"
                  }
                  style={{
                    width: "100%",
                    aspectRatio: "1 / 1",
                    boxSizing: "border-box",
                    borderRadius: "50%",
                    border: "2px solid #333",
                    backgroundColor:
                      cell === 1
                        ? "red"
                        : cell === 2
                          ? "yellow"
                          : "white",
                    cursor: "pointer",
                  }}
                />
              ))
            )}
          </div>

          <button onClick={handleRefresh} disabled={loading}>
            Refresh Board from Python
          </button>

          {matchMode === "human-ai" && aiMetrics && (
            <div
              style={{
                margin: "20px auto",
                padding: "15px",
                maxWidth: "550px",
                backgroundColor: "#1f2937",
                borderRadius: "12px",
                border: "1px solid #374151",
              }}
            >
              <h3>AI Performance Statistics</h3>

              <p>Algorithm: {matchAlgorithm === "minimax" ? "Minimax" : "MCTS"}</p>

              <p>Difficulty: {matchDifficulty}</p>

              <p>
                Decision Time: {aiMetrics.decision_time_ms.toFixed(2)} ms
              </p>

              <p>
                {aiMetrics.work_unit === "nodes"
                  ? "Nodes Explored"
                  : aiMetrics.work_unit === "simulations"
                    ? "Simulations"
                    : "Work Count"}
                : {aiMetrics.work_count ?? "N/A"}
              </p>
            </div>
          )}

        </>
      )}

      {loading && <p>Loading...</p>}
    </main>
  );
}

export default App;
