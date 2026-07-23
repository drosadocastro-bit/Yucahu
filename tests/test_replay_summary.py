from yucahu.replay_summary import summarize_replay


def test_replay_summary_extracts_only_observable_facts() -> None:
    record = {
        "statuses": ["DONE", "DONE"],
        "rewards": [1, 0],
        "steps": [
            [
                {"action": [0], "observation": {"events": [{"type": "advance"}]}},
                {"action": None, "observation": {"events": []}},
            ]
        ],
    }
    summary = summarize_replay(record, source="synthetic")
    assert summary.completed is True
    assert summary.winner_index == 0
    assert summary.action_counts == [1, 0]
    assert summary.event_type_counts == {"advance": 1}
    assert "not a strategy-strength claim" in summary.notes[0]
