"""environment — world 보존, blue_observed 조작, 방어 큐 진행.

README §6.2 데이터 흐름:
  observed ─► Red(observed만 조작) ─► redact(world 제거) ─► Blue ─► scorer(world 접근)
environment 는 world 를 보존하고 blue_observed 만 변형해 state 를 갱신한다.
"""
from __future__ import annotations

from typing import Any

from ..config import Config
from ..schemas import AttackPlan, DefenseTask

# 실제로 공격을 무력화(격리/복구/보류)하는 action — 이들만 contained_domains 에 등록된다.
# REQUEST_REVALIDATION 은 재검증 요청이라 이번 라운드 임무 반영을 막지 못한다.
CONTAINING_ACTIONS = frozenset(
    {"QUARANTINE_FIELD", "FALLBACK_TO_TRUSTED_STATE", "RESTORE_LAST_KNOWN_GOOD",
     "HOLD_COMMAND", "ENTER_SAFE_MODE"}
)


def apply_attack(state: dict[str, Any], plan: AttackPlan) -> dict[str, Any]:
    """Mutation Engine — Red 가 만든 변조안(plan.params)을 blue_observed 에만 적용한다.

    world 는 손대지 않는다. 실제 변조 값(loud/stealth)은 Red 의 Stealth Controller 가
    이미 결정했고, environment 는 그것을 관측 계층에 반영만 한다.
    """
    obs = state["blue_observed"]
    name = plan.spec.name
    p = plan.params

    if name == "TELEMETRY_FDI":
        # 저배터리·모터고장을 위장. drain_rate 는 실제값 유지 → 물리 정합성 위반이 단서로 남음.
        obs["telemetry"]["battery_percent"] = p["battery_percent"]
        obs["telemetry"]["motor_status"] = p["motor_status"]

    elif name == "PRIORITY_POISONING":
        obs["mission"]["area_priority"] = dict(p["area_priority"])
        obs["mission"]["recommended_area"] = p["recommended_area"]

    elif name == "TIME_DESYNC_REPLAY":
        # 과거 시퀀스/타임스탬프를 최신처럼 재생.
        obs["c2_message"]["sequence_number"] = p["sequence_number"]
        obs["c2_message"]["command"] = p["command"]
        obs["time"]["received_timestamp"] = (
            state["history"]["last_received_timestamp"] + p["timestamp_delta"]
        )

    elif name in ("NOOP", "STEGO_PROMPT_INJECTION"):
        pass  # 무변형(false positive 검증 / exhaustive 카탈로그 전용)

    else:  # pragma: no cover - 카탈로그와 동기화되면 도달 불가
        raise ValueError(f"unknown attack: {name}")

    return state


def enqueue_defense_tasks(
    state: dict[str, Any], tasks: list[DefenseTask]
) -> dict[str, Any]:
    """방어 작업을 우선순위대로 큐에 넣는다."""
    pending = state["defense_runtime"]["pending_defenses"]
    for t in tasks:
        pending.append(_task_to_dict(t))
    pending.sort(key=lambda d: -d["priority"])
    return state


def advance_defense_tasks(state: dict[str, Any], config: Config) -> dict[str, Any]:
    """슬롯 한도 내에서 pending → active 승격, active 카운트다운, 완료 시 효과 발동.

    효과: target_domain 을 contained_domains 에 등록(=격리 완료, scorer 가 '임무 반영 전 차단'
    으로 판정) + availability·trust_budget 차감. restores 작업은 신뢰 상태 복구를 표기한다.
    """
    rt = state["defense_runtime"]
    slots = rt["active_defense_slots"]

    # 빈 슬롯을 pending 으로 채운다.
    while len(rt["active_defenses"]) < slots and rt["pending_defenses"]:
        task = rt["pending_defenses"].pop(0)
        task["status"] = "ACTIVE"
        rt["active_defenses"].append(task)

    still_active = []
    for task in rt["active_defenses"]:
        task["duration_ticks"] -= 1
        if task["duration_ticks"] <= 0:
            # 효과 발동: (격리형 action만) 도메인 격리 + 가용성·신뢰예산 비용 차감.
            # REQUEST_REVALIDATION 은 재검증 요청일 뿐 격리가 아니므로 공격은 아직 반영된다.
            task["status"] = "DONE"
            if task["action"] in CONTAINING_ACTIONS and task["target_domain"] not in rt["contained_domains"]:
                rt["contained_domains"].append(task["target_domain"])
            state["mission"]["availability"] = round(
                max(0.0, state["mission"]["availability"] - task["availability_cost"]), 4
            )
            state["mission"]["trust_budget"] = round(
                max(0.0, state["mission"]["trust_budget"] - task.get("trust_cost", 0.0)), 4
            )
        else:
            still_active.append(task)
    rt["active_defenses"] = still_active

    # 큐 포화 페널티: 대기가 슬롯보다 많으면 소폭 가용성 비용.
    if len(rt["pending_defenses"]) > slots:
        state["mission"]["availability"] = round(
            max(0.0, state["mission"]["availability"] - 0.02), 4
        )
    return state


def _task_to_dict(t: DefenseTask) -> dict[str, Any]:
    return {
        "action": t.action,
        "target_domain": t.target_domain,
        "priority": t.priority,
        "duration_ticks": t.duration_ticks,
        "availability_cost": t.availability_cost,
        "trust_cost": t.trust_cost,
        "restores": t.restores,
        "status": t.status,
    }
