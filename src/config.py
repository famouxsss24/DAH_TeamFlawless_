"""튜닝 가능한 상수 (README §9.3 채점 정의와 정렬).

모든 임계값은 보고서에 seed별 평균과 함께 공개한다.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    seed: int = 42
    n_rounds: int = 8
    scenario: str = "clean_start"   # clean_start | degraded_start | mid_incident (MASTER_PLANNING §3.3)

    # 탐지 파라미터
    detection_window: int = 2      # N: 탐지 윈도 (틱)
    confidence_threshold: float = 0.6  # θ: detection_success 임계

    # 채점 임계
    avail_floor: float = 0.5       # AVAIL_FLOOR: 소모 패배선
    recovery_target: float = 0.7   # RECOVERY_TARGET: 복구 승리선

    # 불일치 임계 (수치형 target domain)
    battery_mismatch_tau: float = 20.0   # world/observed 배터리 차이 임계

    # 방어 큐
    active_defense_slots: int = 2

    # 임무 가용성 회복 — 정상 운용이 지속되면 매 라운드 소폭 회복(1.0 상한).
    # 방어 비용 > 회복이면 순감소 → 지속 과방어 시 소모(RED_ATTRITION).
    avail_recovery_per_round: float = 0.12
