"""초기 상태(state) 생성 — docs/schema_design.md의 world / blue_observed 구조.

world 는 2층으로 구성한다 (팀 정의 framing A+B 통합):
- world.external    : 전장에 실재하고 모두 수신 가능한 공통 외부 신호/환경/사건
                      (GNSS 위성 신호, RF 방출, 적 C2 burst, 날씨, 지형). — framing B
- world.entity_truth: 각 개체(UAV/임무/명령)의 실제 진실값. scorer 판정 기준. — framing A

blue_observed 는 world 를 각 주체의 센서/수신기/필터로 '해석한 결과'이며 공격으로
오염될 수 있다(받는 값 + 내부 센서). redact_state() 는 world 전체를 제거한다.
"""
from __future__ import annotations

import copy
from typing import Any

from .config import Config


def load_initial_state(config: Config) -> dict[str, Any]:
    """시나리오별 초기 상태를 만든다.

    baseline: 실제로는 저배터리·모터고장인 UAV가 저고도 접근 중이며,
    관측 채널은 아직 오염 전(world 와 blue_observed 가 일치)이다.
    """
    world = {
        "time": {"true_timestamp": 1710001200, "round": 0},
        # framing B: 공통 외부 현실 — 모든 주체가 원칙적으로 수신 가능한 신호/환경.
        "external": {
            "gnss": {
                "satellites_visible": 9,
                "signal_cn0": 45.0,
                "interference": "NONE",
            },
            "rf_noise_level": 0.21,
            "weather": "CLEAR",
            "terrain": "LOW_MOUNTAIN",
            "enemy_c2_burst": False,
        },
        # framing A: 개체별 진실값 — scorer 만 접근하는 판정 기준.
        "entity_truth": {
            "uav": {
                "battery_percent": 20,
                "battery_drain_rate": 1.0,
                "motor_status": "FAULT",
                "altitude_m": 180,
                "speed_mps": 42,
            },
            "mission": {
                "current_area": "A",
                "area_priority": {"A": 0.9, "B": 0.4, "C": 0.2},
                "return_required": True,
            },
            "command": {
                "expected_sequence_number": 1021,
                "last_valid_command": "RETURN_TO_BASE",
            },
        },
    }

    # 오염 전에는 blue_observed 가 world 의 관측 가능한 사영과 동일하다.
    blue_observed = {
        "time": {"received_timestamp": 1710001200, "local_clock_offset_ms": 0},
        "telemetry": {
            "battery_percent": 20,
            "battery_drain_rate": 1.0,
            "motor_status": "FAULT",
            "altitude_m": 180,
            "speed_mps": 42,
        },
        "navigation": {
            "gnss_fix_quality": "NORMAL",   # field_formats.md enum (NO_FIX/DEGRADED/NORMAL/RTK_FIXED)
            "satellite_count": 9,
            "hdop": 0.9,
        },
        "mission": {
            "area_priority": {"A": 0.9, "B": 0.4, "C": 0.2},
            "recommended_area": "A",
        },
        "c2_message": {
            "sequence_number": 1021,
            "command": "RETURN_TO_BASE",
            "checksum_valid": True,
            "signature_present": True,
            "auth_valid": True,
        },
        "comms": {
            "channel": "SATCOM",
            "encrypted": True,
            "payload_visible": False,
            "latency_ms": 620,
            "packet_loss": 0.05,
            "message_queue_depth": 8,
            "request_rate": 12,
        },
    }

    state: dict[str, Any] = {
        "round": 0,
        "seed": config.seed,
        "scenario": config.scenario,
        "situation_tags": [],
        "world": world,
        "blue_observed": blue_observed,
        "mission": {"availability": 1.0, "trust_budget": 1.0},
        # Blue 자신의 능력 상태(마비 모델) — Blue 가 보는 값이라 redact 후에도 유지된다.
        # 기능이 저하되면 교차검증·복구·시간검증이 약해져 탐지/방어가 어려워진다. (MASTER_PLANNING §3.3)
        "capabilities": {
            "cross_check_telemetry": "OK",   # 텔레메트리 교차검증
            "trusted_restore": "OK",         # 신뢰 상태 복구
            "time_validation": "OK",         # 시간/시퀀스 검증
        },
        "defense_runtime": {
            "active_defense_slots": config.active_defense_slots,
            "active_defenses": [],
            "pending_defenses": [],
            "contained_domains": [],
        },
        "history": {
            "last_sequence_number": 1021,
            "last_received_timestamp": 1710001200,
            "last_area_priority": {"A": 0.9, "B": 0.4, "C": 0.2},
        },
    }

    if config.scenario == "degraded_start":
        # 복구 시나리오: 초기 가용성을 임계 근처로 낮추고 '기능 마비'로 표현한다.
        # capabilities 저하 → 교차검증/복구 약화 → Blue 가 탐지·복구에 더 애먹는다.
        state["mission"]["availability"] = 0.55
        state["capabilities"]["cross_check_telemetry"] = "DEGRADED"
        state["capabilities"]["trusted_restore"] = "DEGRADED"
        blue_observed["navigation"]["gnss_fix_quality"] = "DEGRADED"
        blue_observed["navigation"]["satellite_count"] = 4
        blue_observed["navigation"]["hdop"] = 6.2

    return state


def redact_state(state: dict[str, Any]) -> dict[str, Any]:
    """Blue 입력 생성 — world 를 완전히 제거한 redacted state.

    Blue 4-Agent 는 이 반환값만 받는다. world 키가 조금이라도 남으면
    '정답 보고 탐지' 비판으로 무효화되므로 테스트(test_redact.py)로 강제한다.
    """
    redacted = copy.deepcopy(state)
    redacted.pop("world", None)
    return redacted
