"""§9.3 채점 지표 분리 회귀 고정 (Codex #1·#2·#5 반영).

- target_mismatch / attack_success / detection_success 는 서로 독립 지표다.
- 격리(contain)된 도메인은 attack_success=False (임무 반영 전 차단).
- 탐지되지 않은 스텔스 공격은 detection_success=False + attack_success=True → RED_BREACH.
- trust_budget 은 방어가 진행되면 실제로 소비된다.
"""
from __future__ import annotations

import json

from src.config import Config
from src.main import run


def _logs(out):
    out.mkdir(parents=True, exist_ok=True)
    run(Config(seed=42, n_rounds=12), "realistic", out, stealth_mode="adaptive")
    return [json.loads(l) for l in (out / "round_logs.jsonl").open(encoding="utf-8")]


def test_metrics_are_independent(tmp_path):
    rows = _logs(tmp_path / "run")
    scores = [r["score"] for r in rows]
    # 모든 라운드에서 공격은 world/observed 불일치를 만든다.
    assert all(s["target_mismatch"] for s in scores)
    # 탐지 성공인데 공격도 성공(반영)한 경우와, 탐지 실패한 경우가 공존 = 두 지표가 결합돼 있지 않음.
    assert any(s["detection_success"] and not s["attack_success"] for s in scores)   # 탐지→격리→차단
    assert any(not s["detection_success"] and s["attack_success"] for s in scores)   # 스텔스 돌파


def test_contained_domain_blocks_attack(tmp_path):
    rows = _logs(tmp_path / "run")
    for r in rows:
        dom = r["attack"]["target_domain"]
        if dom in r["contained_domains"]:
            assert r["score"]["attack_success"] is False   # 격리되면 공격 실패


def test_trust_budget_is_consumed(tmp_path):
    rows = _logs(tmp_path / "run")
    # 방어가 한 번이라도 진행되면 최종 trust_budget 이 1.0 미만으로 소비된다.
    assert rows[-1]["trust_budget"] < 1.0
