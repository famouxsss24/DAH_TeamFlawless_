"""공격 · 위협 · 방어 · 점수 데이터 구조 (docs/schema_design.md 정렬).

상태(state)는 JSON 직렬화를 위해 dict로 유지하고, 에이전트 산출물만
dataclass로 구조화한다.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# target domain 상수 — 공격/탐지/채점이 공유하는 비교 대상 키
DOMAIN_TELEMETRY = "telemetry"
DOMAIN_PRIORITY = "mission_priority"
DOMAIN_SEQUENCE = "command_sequence"


@dataclass
class AttackSpec:
    """Red가 선택·주입하는 공격 한 건."""

    name: str
    target_domain: str
    feasibility: str            # real | abstracted | out_of_scope
    weight: int
    preferred_tags: tuple[str, ...] = ()


@dataclass
class AttackPlan:
    """Red 가 확정한 공격 실행안 — Mutation Engine 이 이 파라미터로 observe 를 변조한다.

    stealth=True 이면 Stealth Controller 가 변조 폭을 탐지 임계 아래로 축소해
    scorer 상으로는 여전히 불일치(공격 성공 조건)지만 Blue 불변식은 발화하지 않도록 한다.
    """

    spec: "AttackSpec"
    stealth: bool = False
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class Threat:
    """Blue 불변식이 발화하는 위협 신호 (공격명 비의존)."""

    target_domain: str
    tags: list[str]
    confidence: float           # 0.0 ~ 1.0


@dataclass
class DefenseTask:
    """방어 큐에 들어가는 작업 (README §9.4)."""

    action: str                 # QUARANTINE_FIELD 등 공통 action
    target_domain: str
    priority: int
    duration_ticks: int
    availability_cost: float
    trust_cost: float = 0.0     # 신뢰 예산 소비 (재검증·롤백 등)
    restores: bool = False      # 완료 시 오염 도메인을 신뢰값으로 복구하는가
    status: str = "PENDING"     # PENDING | ACTIVE | DONE


@dataclass
class RoundScore:
    """한 라운드 채점 결과 (README §9.3)."""

    round: int
    attack_name: str
    target_mismatch: bool       # world.entity_truth ↔ observed 불일치 (탐지/격리와 독립)
    attack_success: bool        # 불일치 AND 격리 전 임무 판단에 반영됨 (§9.3)
    detection_success: bool     # 탐지 윈도 N 내 공격 대상 domain 을 confidence≥θ 로 발화 (§9.3)
    false_positive: bool
    availability: float
    trust_budget: float
    verdict: str                # RED_BREACH | RED_ATTRITION | BLUE | BLUE_RECOVERY | DRAW


@dataclass
class RoundLog:
    """해시 체인 로그 한 줄에 담기는 라운드 스냅샷."""

    round: int
    seed: int
    situation_tags: list[str]
    attack: dict[str, Any]
    threats: list[dict[str, Any]]
    defense_tasks: list[dict[str, Any]]
    report: dict[str, Any]
    score: dict[str, Any]
    availability: float
    trust_budget: float
    # scorer/admin view — Blue 자체 로그엔 world 원문이 없지만, 감사 로그엔 재검증용 diff 를 남긴다.
    world_observed_diff: dict[str, Any] = field(default_factory=dict)
    contained_domains: list[str] = field(default_factory=list)
    redacted_digest: str = ""    # Blue 가 실제로 받은 redacted 관측의 해시(재현·포렌식)
    decision_logs: dict[str, Any] = field(default_factory=dict)
    prev_hash: str = ""
    this_hash: str = ""
