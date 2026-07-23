"""Bounded specialist advice for legal-action ranking experiments."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping


class StrategistMode(str, Enum):
    OFF = "off"
    SHADOW = "shadow"
    ACTIVE = "active"


@dataclass(frozen=True, slots=True)
class StrategyContext:
    turn: int | None
    reserve_count: int
    active_health_fraction: float | None
    opponent_active_health_fraction: float | None
    active_resources: int | None
    action_types: Mapping[str, str]
    base_scores: Mapping[str, float]
    has_visible_development: bool = False


@dataclass(frozen=True, slots=True)
class StrategyAdvice:
    recommended_action_id: str | None = None
    adjustments: Mapping[str, float] = field(default_factory=dict)
    confidence: float = 0.0
    support: tuple[str, ...] = ()
    contradictions: tuple[str, ...] = ()


class BoundedStrategist:
    """Specialist for one narrow, testable sequencing hypothesis."""

    MAX_ABSOLUTE_ADJUSTMENT = 0.42
    MIN_ACTIVE_CONFIDENCE = 0.70
    PREPARE_BEFORE_PRESSURE_ADJUSTMENT = 0.42
    READY_RESOURCE_THRESHOLD = 2
    CRITICAL_HEALTH = 0.25
    IMMEDIATE_OBJECTIVE_WINDOW = 0.35

    def advise(self, context: StrategyContext) -> StrategyAdvice:
        pressure_ids = self._action_ids(context, "pressure")
        prepare_ids = self._action_ids(context, "prepare")
        support: list[str] = []
        contradictions: list[str] = []

        if pressure_ids:
            support.append("pressure_available")
        if prepare_ids:
            support.append("preparation_available")
        if context.reserve_count > 0:
            support.append("continuity_present")
        elif context.has_visible_development:
            contradictions.append("single_active_exposure")

        if context.active_resources is None:
            contradictions.append("active_resources_unknown")
        elif context.active_resources < self.READY_RESOURCE_THRESHOLD:
            support.append("active_below_ready_resources")
        else:
            contradictions.append("active_already_ready")

        if (
            context.opponent_active_health_fraction is not None
            and context.opponent_active_health_fraction <= self.IMMEDIATE_OBJECTIVE_WINDOW
        ):
            contradictions.append("immediate_objective_window")
        if (
            context.active_health_fraction is not None
            and context.active_health_fraction <= self.CRITICAL_HEALTH
        ):
            contradictions.append("critical_active_exposure")

        eligible = (
            bool(pressure_ids)
            and bool(prepare_ids)
            and context.reserve_count > 0
            and context.active_resources is not None
            and context.active_resources < self.READY_RESOURCE_THRESHOLD
            and "immediate_objective_window" not in contradictions
            and "critical_active_exposure" not in contradictions
        )
        if not eligible:
            return StrategyAdvice(
                support=tuple(support),
                contradictions=tuple(contradictions),
            )

        recommended = sorted(
            prepare_ids,
            key=lambda action_id: (-context.base_scores.get(action_id, 0.0), action_id),
        )[0]
        return StrategyAdvice(
            recommended_action_id=recommended,
            adjustments={recommended: self.PREPARE_BEFORE_PRESSURE_ADJUSTMENT},
            confidence=0.86,
            support=tuple(support),
            contradictions=tuple(contradictions),
        )

    def active_adjustments(
        self,
        advice: StrategyAdvice,
        mode: StrategistMode,
    ) -> dict[str, float]:
        if mode is not StrategistMode.ACTIVE:
            return {}
        if advice.confidence < self.MIN_ACTIVE_CONFIDENCE:
            return {}
        return {
            action_id: max(
                -self.MAX_ABSOLUTE_ADJUSTMENT,
                min(self.MAX_ABSOLUTE_ADJUSTMENT, float(adjustment)),
            )
            for action_id, adjustment in advice.adjustments.items()
        }

    @staticmethod
    def _action_ids(context: StrategyContext, action_type: str) -> list[str]:
        return [
            action_id
            for action_id, candidate_type in context.action_types.items()
            if candidate_type == action_type
        ]
