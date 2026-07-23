"""Duck-typed boundary for generic turn-based simulators."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from yucahu.agent import YucahuAgent
from yucahu.models import ActionCandidate, DecisionRecord, GameStateSummary


def _get(obj: Any, *names: str, default: Any = None) -> Any:
    for name in names:
        if isinstance(obj, dict) and name in obj:
            return obj[name]
        if hasattr(obj, name):
            return getattr(obj, name)
    return default


def _call_or_value(value: Any) -> Any:
    return value() if callable(value) else value


@dataclass(slots=True)
class ActionAdapter:
    """Convert simulator actions into internal candidates."""

    def extract_legal_actions(self, state: Any) -> list[Any]:
        actions = _call_or_value(_get(state, "legal_actions", "actions", default=None))
        if actions is None:
            getter = _get(state, "get_legal_actions", default=None)
            actions = _call_or_value(getter) if getter is not None else None
        return list(actions or [])

    def to_candidate(self, action: Any, index: int = 0) -> ActionCandidate:
        action_id = str(_get(action, "id", "action_id", "name", default=f"action-{index}"))
        label = str(_get(action, "label", "name", "description", default=action_id))
        action_type = str(_get(action, "type", "action_type", default="unknown")).casefold()
        return ActionCandidate(
            action_id=action_id,
            label=label,
            is_legal=bool(_get(action, "is_legal", "legal", default=True)),
            board_development=self._feature(action, "board_development", action_type, {"develop", "reserve", "draw"}),
            resource_efficiency=self._feature(action, "resource_efficiency", action_type, {"resource", "attach"}),
            objective_pressure=self._feature(action, "objective_pressure", action_type, {"attack", "score"}),
            survival_value=self._feature(action, "survival_value", action_type, {"retreat", "heal", "switch"}),
            tempo_gain=self._feature(action, "tempo_gain", action_type, {"attack", "draw", "develop"}),
            risk_exposure=float(_get(action, "risk_exposure", default=0.0) or 0.0),
            wasted_resource=float(_get(action, "wasted_resource", default=0.0) or 0.0),
            notes=["derived_from_simulator_adapter"],
        )

    @staticmethod
    def _feature(action: Any, field_name: str, action_type: str, hints: set[str]) -> float:
        explicit = _get(action, field_name, default=None)
        if explicit is not None:
            return float(explicit)
        return 0.65 if any(hint in action_type for hint in hints) else 0.0


@dataclass(slots=True)
class StateAdapter:
    """Convert a simulator state into the internal summary."""

    def summarize(self, state: Any) -> GameStateSummary:
        player = _get(state, "player", "me", default={})
        opponent = _get(state, "opponent", default={})
        legal_count = len(ActionAdapter().extract_legal_actions(state))
        return GameStateSummary(
            turn=int(_get(state, "turn", "turn_count", default=0) or 0),
            objectives_remaining=int(_get(player, "objectives_remaining", default=6) or 0),
            opponent_objectives_remaining=int(_get(opponent, "objectives_remaining", default=6) or 0),
            active_health_fraction=float(_get(player, "active_health_fraction", default=1.0) or 0.0),
            opponent_active_health_fraction=float(_get(opponent, "active_health_fraction", default=1.0) or 0.0),
            available_resources=int(_get(player, "available_resources", default=0) or 0),
            hand_size=int(_get(player, "hand_size", default=0) or 0),
            reserve_count=int(_get(player, "reserve_count", default=0) or 0),
            opponent_reserve_count=int(_get(opponent, "reserve_count", default=0) or 0),
            legal_action_count=legal_count,
            notes=["summary_created_by_simulator_adapter"],
        )


@dataclass(slots=True)
class SimulatorAdapter:
    """Select one of the raw actions supplied by a simulator."""

    agent: YucahuAgent = field(default_factory=YucahuAgent)
    action_adapter: ActionAdapter = field(default_factory=ActionAdapter)
    state_adapter: StateAdapter = field(default_factory=StateAdapter)

    def choose(self, state: Any) -> tuple[Any, DecisionRecord]:
        raw_actions = self.action_adapter.extract_legal_actions(state)
        if not raw_actions:
            raise ValueError("Simulator state did not expose legal actions")
        candidates = [
            self.action_adapter.to_candidate(action, index)
            for index, action in enumerate(raw_actions)
        ]
        decision = self.agent.choose_action(self.state_adapter.summarize(state), candidates)
        index_by_id = {
            candidate.action_id: index for index, candidate in enumerate(candidates)
        }
        return raw_actions[index_by_id[decision.chosen_action_id]], decision
