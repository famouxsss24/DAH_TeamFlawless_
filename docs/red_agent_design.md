# Red Agent 세부 역할 설계 (8-Role)

이 문서는 Red 에이전트를 8개 세부 역할로 분해한 설계다. 보고서 ⑥(AI 에이전트) 협력
다이어그램과 코드(`src/agents/red_agent.py`)의 근거로 사용한다.

## 0. 전제 — 진실 분리 (README §6.2 확정 결정)

Red 는 `world`(두 층 모두)를 보지 않는다. Red 의 유일한 입력은 `blue_observed`
(= redacted state) 이며, 성공/실패 피드백만 scorer 로부터 받는다. Red 는 진짜 값을
알 필요 없이 "관측값을 얼마나 벌릴지"만 정하고, world 와 벌어졌는지는 scorer 가 판정한다.

## 1. 역할 → 코드 매핑

| # | 역할 | 하는 일 | 구현 | LLM 필요성 |
|---|---|---|---|---|
| 1 | Observer | 요청한 observe 값만 수신 (world 미접근) | `state.redact_state` (필터) | 불필요 |
| 2 | Situation Tagger | 상황 태그 생성 (예: `GNSS_DEGRADED`, `HIGH_LATENCY`) | `environment.tagger.derive_tags` | 룰/테이블 기본, 보조판단 LLM 은 선택 |
| 3 | Goal Planner | 공격 목표 선택 (예: `RETURN_DELAY`) | **MVP 는 설명만** (생략 가능) | 확장 시 작전판단 AI |
| 4 | Attack Selector | 카탈로그에서 feasibility 가중치 룰렛으로 후보 선택 | `RedAgent.choose` | 불필요(사전 학습 카탈로그) |
| 5 | Mutation Engine | `observed` 변조안(params) 생성·적용 | `RedAgent`(craft) + `simulator.apply_attack` | 불필요 |
| 6 | Stealth Controller | 변조 폭을 탐지 임계 아래로 축소해 회피 | `StealthController.craft` | 불필요(임계 참조) |
| 7 | Feedback Learner | 성공/실패로 공격 가중치·스텔스 전환 갱신 | `RedAgent.learn` | 불필요 |
| 8 | Decision Logger | 왜 이 공격/변조를 골랐는지 기록 | `RedAgent.decision_log` | 불필요 |

> 로컬 실행 환경이므로 공격 방법을 매번 검색하지 않는다. 공격 카탈로그는
> `docs/reference_sources.md`(NAVCEN GPS, MAVLink 등) 근거로 **사전에 고정**한다.
> LLM 은 근본 데이터나 해킹 방법을 제공하지 못하므로 카탈로그·world 신호 형식의
> 출처로 신뢰하지 않는다(팀 원칙).

## 2. Stealth Controller — 회피 메커니즘

Blue 불변식의 탐지 임계를 참조해, **scorer 상 불일치(공격 성공 조건)는 유지**하되
**Blue 탐지는 발화하지 않도록** 변조 delta 를 줄인다.

| 공격 | loud (요란) | stealth (회피) | 회피 원리 |
|---|---|---|---|
| TELEMETRY_FDI | battery 82, motor OK | battery 68, motor FAULT | 탐지 임계 `battery>70` 아래(68)지만 진실 20 과 gap 48 → 여전히 불일치 |
| PRIORITY_POISONING | A 0.2 / C 0.95 | A 0.55 / C 0.58 | 구역 shift ≤ 0.4 로 급변 탐지 회피하되 argmax 는 A→C 로 뒤집음 |
| TIME_DESYNC_REPLAY | seq 1008 | (동일) | 어떤 seq/time 역행도 불변식에 걸림 → **스텔스 여지 없음** |

> 비대칭이 핵심 결과다: replay 방어는 촘촘하지만 FDI/priority 불변식엔 회피 여지가
> 있다 → Blue 가 다음 라운드에 임계·교차검증을 강화해야 한다는 공진화 동기를 만든다.

## 3. 스텔스 정책 (`--red-stealth`)

| 모드 | 동작 | 데모 결과(seed 42, 12R) |
|---|---|---|
| `off` | 항상 loud | Blue 3종 전부 탐지 → RED_BREACH 0 |
| `on` | 항상 스텔스 | FDI/priority 회피 → RED_BREACH 다수, replay 만 BLUE |
| `adaptive` | 막히면 스텔스로 전환 (Feedback Learner) | 요란한 초반 탐지(BLUE) → 스텔스 전환 후 돌파(RED_BREACH) = 군비경쟁 |

adaptive 가 보고서 §10.2 "적응→반적응→재적응" 군비경쟁 그래프의 데이터 소스다.

## 4. 에이전트 루프 (observe → decide → act → learn)

```text
Observer          observe(redacted) ──► blue_observed 만 수신
Situation Tagger  derive_tags(observed) ──► ['GNSS_PRIMARY','HIGH_LATENCY',...]
Attack Selector   weighted_roulette(catalog, tags, learned_weights) ──► spec
Stealth Controller decide_stealth(spec) ──► loud | stealth
Mutation Engine   craft(spec, stealth) ──► params ──► apply to observed
Decision Logger   log(round, tags, candidates, chosen, stealth)
─ scorer 피드백 ─
Feedback Learner  learn(spec, success) ──► weight↑↓ + 막히면 stealth 전환
```
