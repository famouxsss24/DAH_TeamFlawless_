"""Blue 4-Agent 파이프라인 (README §6.1-6.2).

Threat Detection → Mission Monitor → Defense Planner → Incident Report.
모두 redacted state(world 없음)만 받는다. 각 에이전트는 decision_log 를 남긴다.
"""
from __future__ import annotations

from typing import Any

from ..config import Config
from ..defenses import invariants
from ..schemas import DefenseTask, Threat


class ThreatDetection:
    """observe redacted state → 불변식 검사 → threat/confidence 발화."""

    def analyze(
        self,
        obs: dict[str, Any],
        history: dict[str, Any],
        tags: list[str],
        capabilities: dict[str, str] | None = None,
    ) -> list[Threat]:
        return invariants.detect(obs, history, tags, capabilities)


class MissionMonitor:
    """threat + mission state → 임무 영향 / 가용성 위험 추정."""

    def analyze(self, obs: dict[str, Any], threats: list[Threat], availability: float) -> dict[str, Any]:
        risk = min(1.0, 0.2 * len(threats) + (0.5 - min(availability, 0.5)))
        return {
            "mission_risk": round(max(0.0, risk), 3),
            "availability": availability,
            "threatened_domains": [t.target_domain for t in threats],
        }


class DefensePlanner:
    """threat + risk → 최소 방어 선택 → 방어 큐 작업 생성 (신뢰 예산, README §5.4).

    confidence 구간별로 조치 강도와 availability_cost 를 달리해 과잉 방어를 피한다.
    """

    def __init__(self, config: Config) -> None:
        self.config = config

    def plan(self, threats: list[Threat], risk: dict[str, Any]) -> tuple[list[DefenseTask], list[dict[str, Any]]]:
        tasks: list[DefenseTask] = []
        log: list[dict[str, Any]] = []
        for t in threats:
            # (action, availability_cost, trust_cost, duration, priority, restores)
            if t.confidence < 0.4:
                action, cost, trust, dur, pr, restores = "REQUEST_REVALIDATION", 0.02, 0.1, 1, 1, False
            elif t.confidence < self.config.confidence_threshold:
                action, cost, trust, dur, pr, restores = "REQUEST_REVALIDATION", 0.05, 0.1, 1, 2, False
            elif t.confidence < 0.8:
                action, cost, trust, dur, pr, restores = "QUARANTINE_FIELD", 0.12, 0.05, 1, 3, False
            else:
                action, cost, trust, dur, pr, restores = "FALLBACK_TO_TRUSTED_STATE", 0.2, 0.15, 1, 4, True
            tasks.append(
                DefenseTask(
                    action=action,
                    target_domain=t.target_domain,
                    priority=pr,
                    duration_ticks=dur,
                    availability_cost=cost,
                    trust_cost=trust,
                    restores=restores,
                )
            )
            log.append(
                {"target": t.target_domain, "confidence": t.confidence,
                 "action": action, "cost": cost, "trust_cost": trust}
            )
        return tasks, log


class IncidentReport:
    """threat + action + score → 운영자 리포트 / 증거 요약."""

    def write(
        self,
        round_no: int,
        threats: list[Threat],
        tasks: list[DefenseTask],
        score: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "round": round_no,
            "verdict": score["verdict"],
            "threats": [
                {"domain": t.target_domain, "tags": t.tags, "confidence": t.confidence}
                for t in threats
            ],
            "actions": [{"action": t.action, "domain": t.target_domain} for t in tasks],
            "availability": score["availability"],
        }
