"""Minimal deterministic decision agent."""

from __future__ import annotations

from dataclasses import dataclass, field

from yucahu.models import ActionCandidate, DecisionRecord, GameStateSummary
from yucahu.policy import YucahuPolicy


@dataclass(slots=True)
class YucahuAgent:
    """Choose a legal action and retain reviewable decision evidence."""

    policy: YucahuPolicy = field(default_factory=YucahuPolicy)

    def choose_action(
        self,
        state: GameStateSummary,
        legal_actions: list[ActionCandidate],
    ) -> DecisionRecord:
        phase = self.policy.classify_phase(state)
        candidates = [action for action in legal_actions if action.is_legal]
        if not candidates:
            raise ValueError("Yucahu requires at least one legal action")

        warnings = []
        if len(candidates) != len(legal_actions):
            warnings.append("illegal actions were ignored")

        scores = [self.policy.score_action(action) for action in candidates]
        chosen = sorted(scores, key=lambda score: (-score.final_score, score.action_id))[0]
        return DecisionRecord.build(
            phase=phase,
            chosen_action_id=chosen.action_id,
            candidate_scores=sorted(scores, key=lambda score: score.action_id),
            rationale=[
                f"phase={phase.value}",
                f"chosen_score={chosen.final_score:.3f}",
                "score is a local preference, not proof of broad strategy strength",
            ],
            warnings=warnings,
        )
