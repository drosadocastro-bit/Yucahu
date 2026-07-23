from yucahu import SimulatorAdapter


def test_adapter_returns_the_selected_raw_action() -> None:
    state = {
        "turn": 3,
        "player": {
            "objectives_remaining": 4,
            "active_health_fraction": 1.0,
            "available_resources": 2,
            "hand_size": 4,
            "reserve_count": 2,
        },
        "opponent": {
            "objectives_remaining": 4,
            "active_health_fraction": 0.3,
            "reserve_count": 1,
        },
        "legal_actions": [
            {"id": "wait", "type": "wait"},
            {"id": "advance", "type": "attack"},
        ],
    }
    raw_action, decision = SimulatorAdapter().choose(state)
    assert raw_action["id"] == "advance"
    assert decision.chosen_action_id == "advance"


def test_adapter_rejects_missing_legal_actions() -> None:
    try:
        SimulatorAdapter().choose({})
    except ValueError as error:
        assert "legal actions" in str(error)
    else:
        raise AssertionError("missing legal actions should fail")
