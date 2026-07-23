"""Deterministic action policy."""

from __future__ import annotations

from dataclasses import dataclass, field

from yucahu.models import ActionCandidate, ActionScore, GamePhase, GameStateSummary, clamp


@dataclass(slots=True)
class YucahuPolicy:
    """Small weighted policy for legal-action ranking."""

    weights: dict[str, float] = field(
        default_factory=lambda: {
            "board_development": 0.20,
            "resource_efficiency": 0.15,
            "objective_pressure": 0.20,
            "survival_value": 0.15,
            "tempo_gain": 0.20,
            "risk_exposure": -0.07,
            "wasted_resource": -0.03,
        }
    )

    def classify_phase(self, state: GameStateSummary) -> GamePhase:
        if state.objectives_remaining <= 1:
            return GamePhase.CLOSE
        if state.objectives_remaining > state.opponent_objectives_remaining + 1:
            return GamePhase.COMEBACK
        if state.active_health_fraction <= 0.25:
            return GamePhase.DEFEND
        if state.turn <= 2 or state.reserve_count <= 1:
            return GamePhase.SETUP
        if state.opponent_active_health_fraction <= 0.35:
            return GamePhase.PRESSURE
        if state.hand_size <= 2 or state.available_resources == 0:
            return GamePhase.STABILIZE
        return GamePhase.PRESSURE

    def score_action(self, action: ActionCandidate) -> ActionScore:
        components = {
            name: getattr(action, name)
            for name in self.weights
        }
        raw = sum(components[name] * weight for name, weight in self.weights.items())
        final_score = clamp(raw)
        rationale = [
            f"{name}={value:.2f} weight={self.weights[name]:.2f}"
            for name, value in sorted(components.items())
            if value > 0
        ]
        if not action.is_legal:
            final_score = 0.0
            rationale.append("illegal_action_suppressed")
        return ActionScore(
            action_id=action.action_id,
            component_scores=components,
            final_score=final_score,
            rationale=rationale,
        )
