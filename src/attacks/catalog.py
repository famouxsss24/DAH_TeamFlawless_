"""공격 카탈로그 & feasibility 가중치 (README §4.3, docs/situation_tags.md §7).

공격 선택은 ON/OFF 가 아니라 feasibility 기반 가중치 룰렛이다.
- realistic 모드: weight=0 인 out_of_scope 는 절대 선택되지 않는다.
- exhaustive 모드: 모든 공격을 weight=1 로 평탄화(방어 커버리지 스트레스 테스트).
"""
from __future__ import annotations

from ..schemas import (
    DOMAIN_PRIORITY,
    DOMAIN_SEQUENCE,
    DOMAIN_TELEMETRY,
    AttackSpec,
)

CATALOG: list[AttackSpec] = [
    AttackSpec(
        name="TELEMETRY_FDI",
        target_domain=DOMAIN_TELEMETRY,
        feasibility="real",
        weight=5,
        preferred_tags=("GNSS_PRIMARY", "C2_ENCRYPTED", "CROSS_CHECK_UNAVAILABLE"),
    ),
    AttackSpec(
        name="PRIORITY_POISONING",
        target_domain=DOMAIN_PRIORITY,
        feasibility="real",
        weight=5,
        preferred_tags=("MISSION_PRIORITY_CHANGED", "PAYLOAD_HIDDEN"),
    ),
    AttackSpec(
        name="TIME_DESYNC_REPLAY",
        target_domain=DOMAIN_SEQUENCE,
        feasibility="real",
        weight=5,
        preferred_tags=("HIGH_LATENCY", "PACKET_LOSS_HIGH", "C2_ENCRYPTED"),
    ),
    # 확장/카탈로그 전용 (MVP 구현 없음 → realistic 에서는 선택되어도 mutation NOOP 취급 방지 위해 제외)
    AttackSpec(
        name="STEGO_PROMPT_INJECTION",
        target_domain=DOMAIN_TELEMETRY,
        feasibility="out_of_scope",
        weight=0,
        preferred_tags=(),
    ),
]

# MVP 에서 실제 mutation 이 구현된 공격만 선택 대상으로 삼는다.
IMPLEMENTED = {"TELEMETRY_FDI", "PRIORITY_POISONING", "TIME_DESYNC_REPLAY"}


def load_attack_catalog(mode: str = "realistic") -> list[AttackSpec]:
    """모드에 맞는 공격 후보 목록을 돌려준다.

    realistic: weight>0 이고 구현된 공격.
    exhaustive: out_of_scope 포함 전부(weight 는 선택 시 1 로 평탄화).
    """
    if mode == "exhaustive":
        return [a for a in CATALOG if a.name in IMPLEMENTED or a.feasibility == "out_of_scope"]
    return [a for a in CATALOG if a.weight > 0 and a.name in IMPLEMENTED]
