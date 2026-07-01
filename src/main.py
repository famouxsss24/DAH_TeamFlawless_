"""Orchestrator — 라운드 루프 (README §6.2, §9.1).

매 라운드 observe → decide → act → score → log 를 돌린다.
seed 고정으로 같은 입력이면 같은 JSONL 로그가 나온다(--seed).

실행:
    python -m src.main --seed 42 --rounds 8 --scenario baseline --mode realistic
"""
from __future__ import annotations

import argparse
import copy
import dataclasses
import hashlib
import json
import random
from pathlib import Path
from typing import Any

from .schemas import (
    DOMAIN_PRIORITY,
    DOMAIN_SEQUENCE,
    DOMAIN_TELEMETRY,
)

from .agents.blue import DefensePlanner, IncidentReport, MissionMonitor, ThreatDetection
from .agents.red_agent import RedAgent
from .attacks.catalog import load_attack_catalog
from .audit.hash_chain import AuditLog, verify_chain
from .config import Config
from .environment import simulator, tagger
from .schemas import RoundLog
from .scoring import scorer
from .state import load_initial_state, redact_state


def run(
    config: Config,
    mode: str,
    out_dir: Path,
    defense: str = "on",
    stealth_mode: str = "adaptive",
) -> dict[str, Any]:
    random.seed(config.seed)                       # 전역 결정성
    rng = random.Random(config.seed)               # Red 전용 RNG(재현)

    state = load_initial_state(config)
    clean_observed = copy.deepcopy(state["blue_observed"])
    catalog = load_attack_catalog(mode)

    red = RedAgent(rng, mode=mode, stealth_mode=stealth_mode)
    threat_agent = ThreatDetection()
    mission_agent = MissionMonitor()
    planner = DefensePlanner(config)
    reporter = IncidentReport()

    log_path = out_dir / "round_logs.jsonl"
    audit = AuditLog(log_path)
    verdict_tally: dict[str, int] = {}

    for rnd in range(1, config.n_rounds + 1):
        state["round"] = rnd
        state["world"]["time"]["round"] = rnd

        # 각 라운드를 독립적인 단일 공격 시연으로: 관측·history·방어 격리상태를 clean 으로 리셋.
        state["blue_observed"] = copy.deepcopy(clean_observed)
        _reset_history_to_clean(state, clean_observed)
        rt = state["defense_runtime"]
        rt["contained_domains"] = []
        rt["active_defenses"] = []
        rt["pending_defenses"] = []

        # 1) Red: pre-attack 관측 태그로 공격안(AttackPlan) 결정 → observed 만 조작.
        pre_tags = tagger.derive_tags(state["blue_observed"], state["history"])
        plan = red.choose(pre_tags, catalog, rnd)
        state = simulator.apply_attack(state, plan)
        # 격리 전(=임무 판단에 반영되는) 관측 스냅샷 — scorer 의 target_mismatch 기준.
        attacked_obs = copy.deepcopy(state["blue_observed"])

        # 2) world 제거한 redacted state 로 Blue 파이프라인 구동.
        redacted = redact_state(state)
        assert "world" not in redacted, "redacted state 에 world 가 남아있음"
        obs = redacted["blue_observed"]
        capabilities = redacted.get("capabilities", {})
        post_tags = tagger.derive_tags(obs, state["history"])
        state["situation_tags"] = post_tags

        # 방어 ablation: defense="off" 이면 Blue 가 탐지·방어를 하지 않는다(대조군).
        if defense == "off":
            threats, plan_log = [], []
            risks = mission_agent.analyze(obs, threats, state["mission"]["availability"])
            tasks = []
        else:
            threats = threat_agent.analyze(obs, state["history"], post_tags, capabilities)
            risks = mission_agent.analyze(obs, threats, state["mission"]["availability"])
            tasks, plan_log = planner.plan(threats, risks)

        # 3) 정상 운용 회복분 반영 후 방어 큐 진행(격리·비용 차감).
        state["mission"]["availability"] = round(
            min(1.0, state["mission"]["availability"] + config.avail_recovery_per_round), 4
        )
        state = simulator.enqueue_defense_tasks(state, tasks)
        state = simulator.advance_defense_tasks(state, config)

        # 4) detection_success: 공격 대상 domain 을 confidence≥θ 로 발화했는가.
        # 라운드 독립 시연(reset 모드)이라 within-round 로 판정한다. §9.3 의 N=2 탐지 윈도는
        # 같은 공격이 여러 틱 지속되는 campaign(누적) 모드에서 의미가 있어 그때 확장한다(Codex #6 후속).
        detected_now = {t.target_domain for t in threats if t.confidence >= config.confidence_threshold}
        detection_success = plan.spec.target_domain in detected_now

        # 5) scorer: world.entity_truth 접근해 세 지표 분리 판정.
        score = scorer.judge(
            state, plan.spec, attacked_obs, threats, detection_success, config, rnd
        )
        report = reporter.write(rnd, threats, tasks, dataclasses.asdict(score))

        # 6) 공진화(Should): 성공/실패 피드백만 Red 에 전달(Feedback Learner → 스텔스 전환).
        red.learn(plan.spec.name, score.attack_success)

        verdict_tally[score.verdict] = verdict_tally.get(score.verdict, 0) + 1

        audit.append(
            RoundLog(
                round=rnd,
                seed=config.seed,
                situation_tags=post_tags,
                attack={
                    "name": plan.spec.name,
                    "target_domain": plan.spec.target_domain,
                    "stealth": plan.stealth,
                },
                threats=[_threat_dict(t) for t in threats],
                defense_tasks=[dataclasses.asdict(t) for t in tasks],
                report=report,
                score=dataclasses.asdict(score),
                availability=state["mission"]["availability"],
                trust_budget=state["mission"]["trust_budget"],
                world_observed_diff=_admin_diff(
                    state["world"]["entity_truth"], attacked_obs, plan.spec.target_domain
                ),
                contained_domains=list(rt["contained_domains"]),
                redacted_digest=_digest(obs),
                decision_logs={"red": red.decision_log[-1], "planner": plan_log},
            )
        )

    audit.flush()
    summary = {
        "seed": config.seed,
        "rounds": config.n_rounds,
        "scenario": config.scenario,
        "mode": mode,
        "defense": defense,
        "stealth_mode": stealth_mode,
        "verdicts": verdict_tally,
        "final_availability": state["mission"]["availability"],
        "red_weight_mult": red.weight_mult,
        "log_hash_chain_valid": verify_chain(log_path),
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary


def _threat_dict(t: Any) -> dict[str, Any]:
    return {"target_domain": t.target_domain, "tags": t.tags, "confidence": t.confidence}


def _digest(obs: dict[str, Any]) -> str:
    """Blue 가 실제로 받은 redacted 관측의 해시 — 외부 검증자가 입력을 재현/대조할 수 있게."""
    blob = json.dumps(obs, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def _admin_diff(truth: dict[str, Any], attacked_obs: dict[str, Any], domain: str) -> dict[str, Any]:
    """scorer/admin 전용 World-vs-Observed diff (보고서 Must 그림 소스).

    Blue 자체 로그엔 world 가 없지만, 감사(scorer) 로그엔 '무엇이 조작됐는지'를 남긴다.
    """
    if domain == DOMAIN_TELEMETRY:
        return {
            "domain": domain,
            "trusted": {"battery_percent": truth["uav"]["battery_percent"],
                        "motor_status": truth["uav"]["motor_status"]},
            "observed": {"battery_percent": attacked_obs["telemetry"]["battery_percent"],
                         "motor_status": attacked_obs["telemetry"]["motor_status"]},
        }
    if domain == DOMAIN_PRIORITY:
        return {
            "domain": domain,
            "trusted": truth["mission"]["area_priority"],
            "observed": attacked_obs["mission"]["area_priority"],
        }
    if domain == DOMAIN_SEQUENCE:
        return {
            "domain": domain,
            "trusted": {"expected_sequence_number": truth["command"]["expected_sequence_number"]},
            "observed": {"sequence_number": attacked_obs["c2_message"]["sequence_number"]},
        }
    return {"domain": domain}


def _reset_history_to_clean(state: dict[str, Any], clean: dict[str, Any]) -> None:
    hist = state["history"]
    hist["last_sequence_number"] = clean["c2_message"]["sequence_number"]
    hist["last_received_timestamp"] = clean["time"]["received_timestamp"]
    hist["last_area_priority"] = dict(clean["mission"]["area_priority"])


def main() -> None:
    ap = argparse.ArgumentParser(description="DAH Red vs Blue 공방 시뮬레이션")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--rounds", type=int, default=8)
    ap.add_argument("--scenario", default="clean_start", choices=["clean_start", "degraded_start"])
    ap.add_argument("--mode", default="realistic", choices=["realistic", "exhaustive"])
    ap.add_argument("--defense", default="on", choices=["on", "off"],
                    help="off = Blue 방어 비활성(대조군) → 3종 공격 RED_BREACH 실증")
    ap.add_argument("--red-stealth", default="adaptive", choices=["off", "on", "adaptive"],
                    dest="red_stealth",
                    help="Stealth Controller: off=항상 loud, on=항상 스텔스, adaptive=막히면 스텔스 전환")
    ap.add_argument("--out", default="reports/run")
    args = ap.parse_args()

    config = Config(seed=args.seed, n_rounds=args.rounds, scenario=args.scenario)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = run(config, args.mode, out_dir, defense=args.defense, stealth_mode=args.red_stealth)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
