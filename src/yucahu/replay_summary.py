"""Compact summaries for generic simulation records."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ReplaySummary:
    source: str
    statuses: list[str]
    rewards: list[int | float | None]
    step_count: int
    winner_index: int | None
    completed: bool
    action_counts: list[int] = field(default_factory=list)
    event_type_counts: dict[str, int] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


def summarize_replay(record: dict[str, Any], *, source: str) -> ReplaySummary:
    """Extract observable facts without inferring strategy strength."""

    steps = list(record.get("steps") or [])
    statuses = [str(value) for value in record.get("statuses") or []]
    rewards = list(record.get("rewards") or [])
    action_counts: Counter[int] = Counter()
    event_counts: Counter[str] = Counter()

    for step in steps:
        if not isinstance(step, list):
            continue
        for index, state in enumerate(step):
            if not isinstance(state, dict):
                continue
            if state.get("action") is not None:
                action_counts[index] += 1
            for event in (state.get("observation") or {}).get("events") or []:
                if isinstance(event, dict) and "type" in event:
                    event_counts[str(event["type"])] += 1

    completed = bool(statuses) and all(status == "DONE" for status in statuses)
    winner = _winner_from_rewards(rewards)
    notes = ["summary is observed evidence, not a strategy-strength claim"]
    if winner is None:
        notes.append("winner not determined from rewards")

    return ReplaySummary(
        source=source,
        statuses=statuses,
        rewards=rewards,
        step_count=len(steps),
        winner_index=winner,
        completed=completed,
        action_counts=[action_counts[index] for index in range(len(statuses) or 2)],
        event_type_counts=dict(sorted(event_counts.items())),
        notes=notes,
    )


def _winner_from_rewards(rewards: list[Any]) -> int | None:
    numeric = [value if isinstance(value, (int, float)) else None for value in rewards]
    if not numeric or any(value is None for value in numeric):
        return None
    best = max(numeric)
    if best <= 0 or numeric.count(best) != 1:
        return None
    return numeric.index(best)
