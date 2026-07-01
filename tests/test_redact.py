"""§11-2 강제: Blue 입력에는 world 가 절대 포함되지 않는다 (진실 분리)."""
from __future__ import annotations

from src.config import Config
from src.state import load_initial_state, redact_state


def test_redacted_state_has_no_world():
    state = load_initial_state(Config())
    redacted = redact_state(state)
    assert "world" not in redacted
    # 깊은 곳에도 world 키가 없어야 한다.
    assert not _contains_key(redacted, "world")
    # 원본 state 는 world 를 그대로 보존한다(scorer 용).
    assert "world" in state


def test_redact_is_deep_copy():
    state = load_initial_state(Config())
    redacted = redact_state(state)
    redacted["blue_observed"]["telemetry"]["battery_percent"] = 999
    assert state["blue_observed"]["telemetry"]["battery_percent"] != 999


def _contains_key(obj, key) -> bool:
    if isinstance(obj, dict):
        if key in obj:
            return True
        return any(_contains_key(v, key) for v in obj.values())
    if isinstance(obj, list):
        return any(_contains_key(v, key) for v in obj)
    return False
