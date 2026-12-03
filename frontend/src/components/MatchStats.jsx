// Mount beside the board after the shared AI endpoint has been integrated.
export default function MatchStats({ strategy, game, metrics }) {
  if (!game) return null;
  const outcome = game.status === "win" ? `Player ${game.winner} won`
    : game.status === "draw" ? "Draw" : "In progress";

  return (
    <section aria-label="Match statistics">
      <p>Strategy: {strategy} · Match: {outcome}</p>
      {metrics?.decision_time_ms != null &&
        <p>Last decision: {metrics.decision_time_ms.toFixed(1)} ms</p>}
      {metrics?.simulations_run != null &&
        <p>Simulations: {metrics.simulations_run}</p>}
      {metrics?.nodes_explored != null &&
        <p>Nodes explored: {metrics.nodes_explored}</p>}
    </section>
  );
}
