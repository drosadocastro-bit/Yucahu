from yucahu import BoundedStrategist, StrategistMode, StrategyAdvice, StrategyContext


def context(**changes: object) -> StrategyContext:
    values = {
        "turn": 3,
        "reserve_count": 1,
        "active_health_fraction": 1.0,
        "opponent_active_health_fraction": 1.0,
        "active_resources": 0,
        "action_types": {"press": "pressure", "prepare": "prepare"},
        "base_scores": {"press": 0.6, "prepare": 0.3},
    }
    values.update(changes)
    return StrategyContext(**values)


def test_strategist_recommends_preparation_under_bounded_conditions() -> None:
    strategist = BoundedStrategist()
    advice = strategist.advise(context())
    assert advice.recommended_action_id == "prepare"
    assert advice.confidence >= strategist.MIN_ACTIVE_CONFIDENCE


def test_strategist_respects_immediate_objective_window() -> None:
    advice = BoundedStrategist().advise(context(opponent_active_health_fraction=0.2))
    assert advice.recommended_action_id is None
    assert "immediate_objective_window" in advice.contradictions


def test_adjustments_are_mode_gated_and_capped() -> None:
    strategist = BoundedStrategist()
    advice = StrategyAdvice(adjustments={"prepare": 9.0}, confidence=1.0)
    assert strategist.active_adjustments(advice, StrategistMode.SHADOW) == {}
    assert strategist.active_adjustments(advice, StrategistMode.ACTIVE) == {
        "prepare": strategist.MAX_ABSOLUTE_ADJUSTMENT
    }
