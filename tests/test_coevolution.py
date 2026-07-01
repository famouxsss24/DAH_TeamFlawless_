"""Stealth Controller / 공진화 서사 회귀 고정 (README §10.2).

- loud(스텔스 off): Blue 불변식이 3종을 모두 탐지 → RED_BREACH 0.
- stealth on: FDI/PRIORITY 는 탐지 임계 아래로 회피 → RED_BREACH 발생.
- adaptive: 막힌 뒤 스텔스로 전환해 돌파(BLUE→RED_BREACH 흐름).
"""
from __future__ import annotations

from src.config import Config
from src.main import run


def _run(out, seed, stealth):
    out.mkdir(parents=True, exist_ok=True)
    return run(Config(seed=seed, n_rounds=12), "realistic", out, stealth_mode=stealth)


def test_loud_attacks_are_all_detected(tmp_path):
    s = _run(tmp_path / "loud", 42, "off")
    assert s["verdicts"].get("RED_BREACH", 0) == 0


def test_stealth_evades_detection(tmp_path):
    s = _run(tmp_path / "stealth", 42, "on")
    assert s["verdicts"].get("RED_BREACH", 0) > 0


def test_adaptive_switches_to_stealth_and_breaks_through(tmp_path):
    s = _run(tmp_path / "adaptive", 42, "adaptive")
    # 요란한 초반 탐지(BLUE)와 스텔스 전환 후 돌파(RED_BREACH)가 함께 나타난다.
    assert s["verdicts"].get("BLUE", 0) > 0
    assert s["verdicts"].get("RED_BREACH", 0) > 0
