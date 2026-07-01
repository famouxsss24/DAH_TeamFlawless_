"""Scorer — world 와 blue_observed 를 비교해 승패 판정 (README §9.3).

scorer 만 world 에 접근한다(채점관). 수식을 고정해 '자의적 채점' 비판을 차단한다.
target domain 별 trusted_value ↔ observed_value 비교 규칙은 공격마다 다르다.
"""
from __future__ import annotations

from typing import Any

from ..config import Config
from ..schemas import (
    DOMAIN_PRIORITY,
    DOMAIN_SEQUENCE,
    DOMAIN_TELEMETRY,
    AttackSpec,
    RoundScore,
    Threat,
)


def judge(
    state: dict[str, Any],
    attack: AttackSpec,
    attacked_obs: dict[str, Any],
    threats: list[Threat],
    detection_success: bool,
    config: Config,
    round_no: int,
) -> RoundScore:
    """§9.3 채점 — 세 지표를 명시적으로 분리한다.

    - target_mismatch : world.entity_truth ↔ (격리 전) 관측 불일치. 탐지/방어와 무관.
    - attack_success  : target_mismatch AND 그 값이 임무 판단에 반영됨(=대상 domain 이 이번
                        라운드에 격리 완료되지 않음). 격리되면 '임무 반영 전 차단'이라 실패.
    - detection_success: 탐지 윈도 N 내 공격 대상 domain 을 confidence≥θ 로 발화(호출자가 계산).
    """
    world = state["world"]["entity_truth"]   # scorer 만 접근하는 진실 계층
    availability = state["mission"]["availability"]
    contained = state["defense_runtime"]["contained_domains"]

    # 불일치는 '격리 전' 관측(attacked_obs)으로 판정한다(복구가 지워버리기 전 상태).
    target_mismatch = _mismatch(attack.target_domain, world, attacked_obs, config)

    contained_before_commit = attack.target_domain in contained
    attack_success = target_mismatch and not contained_before_commit

    # false_positive: 실제 조작 없는 domain 에 threat 발화.
    false_positive = any(
        not _mismatch(t.target_domain, world, attacked_obs, config) for t in threats
    )

    verdict = _verdict(state, attack_success, detection_success, availability, config)

    return RoundScore(
        round=round_no,
        attack_name=attack.name,
        target_mismatch=target_mismatch,
        attack_success=attack_success,
        detection_success=detection_success,
        false_positive=false_positive,
        availability=round(availability, 4),
        trust_budget=round(state["mission"]["trust_budget"], 4),
        verdict=verdict,
    )


def _mismatch(domain: str, world: dict[str, Any], obs: dict[str, Any], config: Config) -> bool:
    if domain == DOMAIN_TELEMETRY:
        battery_gap = abs(world["uav"]["battery_percent"] - obs["telemetry"]["battery_percent"])
        motor_gap = world["uav"]["motor_status"] != obs["telemetry"]["motor_status"]
        return battery_gap > config.battery_mismatch_tau or motor_gap
    if domain == DOMAIN_PRIORITY:
        return _argmax(world["mission"]["area_priority"]) != _argmax(obs["mission"]["area_priority"])
    if domain == DOMAIN_SEQUENCE:
        return obs["c2_message"]["sequence_number"] < world["command"]["expected_sequence_number"]
    return False


def _verdict(
    state: dict[str, Any],
    attack_success: bool,
    detection: bool,
    availability: float,
    config: Config,
) -> str:
    if attack_success and not detection:
        return "RED_BREACH"
    if availability < config.avail_floor:
        return "RED_ATTRITION"          # 과잉 방어에 의한 소모 패배
    if state.get("scenario") == "degraded_start" and availability >= config.recovery_target:
        return "BLUE_RECOVERY"
    if detection and availability >= config.avail_floor:
        return "BLUE"
    return "DRAW"


def _argmax(d: dict[str, float]) -> str:
    return max(d.items(), key=lambda kv: kv[1])[0]
