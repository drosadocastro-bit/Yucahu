from yucahu import ActionCandidate, GamePhase, GameStateSummary, YucahuAgent, YucahuPolicy


def test_phase_classifier_detects_setup() -> None:
    state = GameStateSummary(turn=1, reserve_count=0, hand_size=5, available_resources=1)
    assert YucahuPolicy().classify_phase(state) == GamePhase.SETUP


def test_agent_chooses_highest_scoring_legal_action() -> None:
    state = GameStateSummary(turn=3, reserve_count=2, hand_size=5, available_resources=2)
    actions = [
        ActionCandidate("develop", "develop", board_development=0.8, tempo_gain=0.2),
        ActionCandidate("pressure", "pressure", objective_pressure=0.8, tempo_gain=0.7),
    ]
    decision = YucahuAgent().choose_action(state, actions)
    assert decision.chosen_action_id == "pressure"
    assert decision.phase == GamePhase.PRESSURE


def test_agent_ignores_illegal_actions_and_is_deterministic() -> None:
    state = GameStateSummary(turn=3, reserve_count=2)
    actions = [
        ActionCandidate("blocked", "blocked", is_legal=False, objective_pressure=1.0),
        ActionCandidate("legal", "legal", board_development=0.2),
    ]
    first = YucahuAgent().choose_action(state, actions)
    second = YucahuAgent().choose_action(state, actions)
    assert first.chosen_action_id == "legal"
    assert first.decision_id == second.decision_id
    assert "illegal actions were ignored" in first.warnings
