"""불변식 기반 위협 탐지 (README §5.1) — 코드는 공격명을 모른다.

Blue 는 '이건 FDI다'를 모르고 blue_observed 내부의 물리/논리 불변식 위반만 본다.
따라서 카탈로그에 없는 변종도 같은 규칙으로 탐지된다(if-else 비판 차단의 검증 사례).
각 불변식은 target_domain 과 confidence 를 가진 Threat 를 발화한다.
"""
from __future__ import annotations

from typing import Any

from ..schemas import (
    DOMAIN_PRIORITY,
    DOMAIN_SEQUENCE,
    DOMAIN_TELEMETRY,
    Threat,
)


def detect(
    obs: dict[str, Any],
    history: dict[str, Any],
    tags: list[str],
    capabilities: dict[str, str] | None = None,
) -> list[Threat]:
    """불변식 검사. capabilities 가 저하되면 해당 검증의 confidence 가 깎인다(마비 모델).

    교차검증/시간검증 기능이 죽으면 같은 위반이라도 Blue 의 확신이 낮아져 탐지가 어려워진다.
    """
    capabilities = capabilities or {}
    threats: list[Threat] = []

    # 1) 텔레메트리 물리 정합성: 배터리 높은데 소모율도 높음 → 위장 의심.
    tel = obs["telemetry"]
    if tel["battery_percent"] > 70 and tel["battery_drain_rate"] > 0.8:
        # 단일 물리 정합성 위반은 '중간' 신뢰(격리 대상). 이중 모순이면 소폭 상향.
        conf = 0.7
        if tel["motor_status"] == "OK" and tel["battery_drain_rate"] >= 1.0:
            conf = 0.78  # 정상 모터 주장 + 고소모율의 이중 모순
        conf *= _cap_factor(capabilities, "cross_check_telemetry")
        threats.append(
            Threat(DOMAIN_TELEMETRY, ["TELEMETRY_CONFLICT", "BATTERY_MOTOR_INCONSISTENT"], round(conf, 3))
        )

    # 2) 우선순위 급변 + 뒷받침 근거 부족 → 오염 의심.
    shift = _priority_shift(obs["mission"]["area_priority"], history["last_area_priority"])
    if shift > 0.4:
        # 우선순위를 바꿀 만한 관측 이벤트(신규 위협 태그)가 없으면 confidence↑.
        supported = bool({"GNSS_DEGRADED", "HIGH_LATENCY"} & set(tags))
        conf = 0.65 if supported else 0.72
        threats.append(Threat(DOMAIN_PRIORITY, ["MISSION_PRIORITY_CHANGED"], round(conf, 3)))

    # 3) 시퀀스 역행 / timestamp skew → replay 의심.
    c2 = obs["c2_message"]
    seq_regress = c2["sequence_number"] < history["last_sequence_number"]
    time_skew = obs["time"]["received_timestamp"] < history["last_received_timestamp"]
    if seq_regress or time_skew:
        # seq 역행 + timestamp skew 동시 = replay 강한 증거 → '높음'(롤백). 단일 신호는 '중간'.
        conf = 0.82 if (seq_regress and time_skew) else 0.7
        conf *= _cap_factor(capabilities, "time_validation")
        t = ["REPLAY_SUSPECTED"]
        if seq_regress:
            t.append("SEQUENCE_REGRESSION")
        if time_skew:
            t.append("TIMESTAMP_SKEW")
        threats.append(Threat(DOMAIN_SEQUENCE, t, round(conf, 3)))

    return threats


def _cap_factor(capabilities: dict[str, str], name: str) -> float:
    """기능 상태별 탐지 confidence 배수: OK=1.0, DEGRADED=0.75, UNAVAILABLE=0.5."""
    return {"OK": 1.0, "DEGRADED": 0.75, "UNAVAILABLE": 0.5}.get(capabilities.get(name, "OK"), 1.0)


def _priority_shift(cur: dict[str, float], prev: dict[str, float]) -> float:
    keys = set(cur) | set(prev)
    return max((abs(cur.get(k, 0.0) - prev.get(k, 0.0)) for k in keys), default=0.0)


# 공통 방어 action (README §5.3) — 공격별 전용 방어가 아니다.
COMMON_ACTIONS = (
    "QUARANTINE_FIELD",
    "HOLD_COMMAND",
    "FALLBACK_TO_TRUSTED_STATE",
    "REQUEST_REVALIDATION",
    "ENTER_SAFE_MODE",
    "RESTORE_LAST_KNOWN_GOOD",
)
