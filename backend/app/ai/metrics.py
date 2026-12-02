from dataclasses import dataclass

@dataclass(frozen=True)
class AIMetrics:
    decision_time_ms: float
    work_count: int | None = None
    work_unit: str | None = None


@dataclass(frozen=True)
class AIDecision:
    column: int
    metrics: AIMetrics