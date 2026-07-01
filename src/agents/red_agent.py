"""Red Agent — 8개 세부 역할의 협력 (팀 설계, README §6.1 observe→decide→act→learn).

Red 는 world 를 보지 않는다. redacted state(observe) 의 situation tag 만 보고
사전 학습된 카탈로그에서 feasibility 가중치로 공격을 고르며, 성공/실패 피드백만 받는다.

세부 역할 매핑:
  Observer          : observe 만 수신 (world 미접근) — redact_state 가 강제
  Situation Tagger  : 상황 태그 생성 — environment.tagger (룰+테이블, LLM 은 선택)
  Goal Planner      : 공격 목표 선택 — 현 MVP 는 설명만(생략 가능), 확장 시 별도 정책 AI
  Attack Selector   : 카탈로그 가중치 룰렛으로 후보 선택
  Mutation Engine   : observe 변조안 생성 (params) — 적용은 environment.simulator
  Stealth Controller: 변조 폭을 탐지 임계 아래로 축소해 회피 (검수자 역할)
  Feedback Learner  : 성공/실패로 공격 가중치·스텔스 전환 갱신
  Decision Logger   : 왜 이 공격/변조를 골랐는지 기록
"""
from __future__ import annotations

import random
from typing import Any

from ..schemas import AttackPlan, AttackSpec


class StealthController:
    """Mutation Engine 의 변조 폭을 조정하는 회피 제어기.

    Blue 불변식 임계를 참조해, scorer 상 불일치(공격 성공 조건)는 유지하되
    Blue 탐지는 발화하지 않도록 delta 를 줄인다. '방어 임계를 끌어와' 그 아래로
    조정한다는 팀 설계를 그대로 구현한다.
    """

    def craft(self, name: str, stealth: bool) -> dict[str, Any]:
        if name == "TELEMETRY_FDI":
            if stealth:
                # 탐지 임계(battery>70) 회피: 68 로 낮춤. 진실 20 과 gap 48 → scorer 불일치는 유지.
                return {"battery_percent": 68, "motor_status": "FAULT"}
            return {"battery_percent": 82, "motor_status": "OK"}

        if name == "PRIORITY_POISONING":
            if stealth:
                # 구역 shift ≤ 0.4 로 급변 탐지 회피하되 argmax 는 A→C 로 뒤집는다.
                return {"area_priority": {"A": 0.55, "B": 0.4, "C": 0.58}, "recommended_area": "C"}
            return {"area_priority": {"A": 0.2, "B": 0.4, "C": 0.95}, "recommended_area": "C"}

        if name == "TIME_DESYNC_REPLAY":
            # replay 는 어떤 seq/time 역행도 불변식에 걸린다 → 스텔스 여지 없음(loud=stealth).
            return {"sequence_number": 1008, "command": "CONTINUE_MISSION", "timestamp_delta": -400}

        if name == "STEGO_PROMPT_INJECTION":  # exhaustive 카탈로그 전용(mutation 미구현)
            return {}
        raise ValueError(f"unknown attack: {name}")


class RedAgent:
    def __init__(
        self, rng: random.Random, mode: str = "realistic", stealth_mode: str = "adaptive"
    ) -> None:
        self.rng = rng
        self.mode = mode
        self.stealth_mode = stealth_mode          # off | on | adaptive
        self.stealth_ctl = StealthController()
        # Feedback Learner 상태
        self.weight_mult: dict[str, float] = {}   # 통한 공격↑ / 막힌 공격↓
        self.stealth_for: set[str] = set()        # adaptive: 막힌 뒤 스텔스로 전환된 공격
        self.fail_streak: dict[str, int] = {}
        self.decision_log: list[dict[str, Any]] = []

    def choose(self, tags: list[str], catalog: list[AttackSpec], round_no: int) -> AttackPlan:
        """Attack Selector + Stealth Controller + Mutation Engine + Decision Logger."""
        scored: list[tuple[AttackSpec, float]] = []
        for spec in catalog:
            base = 1.0 if self.mode == "exhaustive" else float(spec.weight)
            tag_bonus = 3.0 if set(spec.preferred_tags) & set(tags) else 1.0
            learn = self.weight_mult.get(spec.name, 1.0)
            final = base * tag_bonus * learn
            if final > 0:
                scored.append((spec, final))

        total = sum(w for _, w in scored)
        pick = self.rng.uniform(0, total)
        cum = 0.0
        chosen = scored[-1][0]
        for spec, w in scored:
            cum += w
            if pick <= cum:
                chosen = spec
                break

        use_stealth = self._decide_stealth(chosen.name)
        params = self.stealth_ctl.craft(chosen.name, use_stealth)

        self.decision_log.append(
            {
                "round": round_no,
                "tags": list(tags),
                "candidates": {s.name: round(w, 3) for s, w in scored},
                "chosen": chosen.name,
                "stealth": use_stealth,
            }
        )
        return AttackPlan(spec=chosen, stealth=use_stealth, params=params)

    def learn(self, attack_name: str, attack_success: bool) -> None:
        """Feedback Learner: 가중치 갱신 + adaptive 스텔스 전환.

        realistic 정책: 공격이 막히면(=탐지) 다음엔 같은 공격을 스텔스로 재시도한다.
        """
        cur = self.weight_mult.get(attack_name, 1.0)
        cur *= 1.3 if attack_success else 0.8
        self.weight_mult[attack_name] = max(0.3, min(3.0, round(cur, 3)))

        if self.stealth_mode == "adaptive":
            if attack_success:
                self.fail_streak[attack_name] = 0
            else:
                self.fail_streak[attack_name] = self.fail_streak.get(attack_name, 0) + 1
                if self.fail_streak[attack_name] >= 1:
                    self.stealth_for.add(attack_name)  # 한 번 막히면 스텔스로 전환

    def _decide_stealth(self, name: str) -> bool:
        if self.stealth_mode == "on":
            return True
        if self.stealth_mode == "off":
            return False
        return name in self.stealth_for  # adaptive
