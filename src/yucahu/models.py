"""Simulator-independent data models for Yucahu."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from uuid import NAMESPACE_URL, uuid5


def clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


class GamePhase(str, Enum):
    """Coarse phase used for attention rather than certainty."""

    SETUP = "setup"
    STABILIZE = "stabilize"
    PRESSURE = "pressure"
    DEFEND = "defend"
    COMEBACK = "comeback"
    CLOSE = "close"
    UNKNOWN = "unknown"


@dataclass(slots=True)
class GameStateSummary:
    """Small state summary shared by policies and adapters."""

    turn: int = 0
    objectives_remaining: int = 6
    opponent_objectives_remaining: int = 6
    active_health_fraction: float = 1.0
    opponent_active_health_fraction: float = 1.0
    available_resources: int = 0
    hand_size: int = 0
    reserve_count: int = 0
    opponent_reserve_count: int = 0
    legal_action_count: int = 0
    notes: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.turn = max(0, self.turn)
        self.objectives_remaining = max(0, self.objectives_remaining)
        self.opponent_objectives_remaining = max(0, self.opponent_objectives_remaining)
        self.active_health_fraction = clamp(self.active_health_fraction)
        self.opponent_active_health_fraction = clamp(self.opponent_active_health_fraction)
        self.available_resources = max(0, self.available_resources)
        self.hand_size = max(0, self.hand_size)
        self.reserve_count = max(0, self.reserve_count)
        self.opponent_reserve_count = max(0, self.opponent_reserve_count)
        self.legal_action_count = max(0, self.legal_action_count)


@dataclass(slots=True)
class ActionCandidate:
    """A legal action represented by bounded strategy features."""

    action_id: str
    label: str
    is_legal: bool = True
    board_development: float = 0.0
    resource_efficiency: float = 0.0
    objective_pressure: float = 0.0
    survival_value: float = 0.0
    tempo_gain: float = 0.0
    risk_exposure: float = 0.0
    wasted_resource: float = 0.0
    notes: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        for name in (
            "board_development",
            "resource_efficiency",
            "objective_pressure",
            "survival_value",
            "tempo_gain",
            "risk_exposure",
            "wasted_resource",
        ):
            setattr(self, name, clamp(getattr(self, name)))


@dataclass(slots=True)
class ActionScore:
    """A local policy score, not a claim of strategic truth."""

    action_id: str
    component_scores: dict[str, float] = field(default_factory=dict)
    final_score: float = 0.0
    rationale: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.final_score = clamp(self.final_score)
        self.component_scores = {
            key: clamp(value) for key, value in self.component_scores.items()
        }


@dataclass(slots=True)
class DecisionRecord:
    """Deterministic evidence describing one decision."""

    decision_id: str
    phase: GamePhase
    chosen_action_id: str
    candidate_scores: list[ActionScore] = field(default_factory=list)
    rationale: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @classmethod
    def build(
        cls,
        *,
        phase: GamePhase,
        chosen_action_id: str,
        candidate_scores: list[ActionScore],
        rationale: list[str] | None = None,
        warnings: list[str] | None = None,
    ) -> "DecisionRecord":
        score_key = ":".join(
            f"{score.action_id}:{score.final_score:.4f}"
            for score in sorted(candidate_scores, key=lambda item: item.action_id)
        )
        decision_id = str(
            uuid5(NAMESPACE_URL, f"yucahu:{phase.value}:{chosen_action_id}:{score_key}")
        )
        return cls(
            decision_id=decision_id,
            phase=phase,
            chosen_action_id=chosen_action_id,
            candidate_scores=candidate_scores,
            rationale=rationale or [],
            warnings=warnings or [],
        )
