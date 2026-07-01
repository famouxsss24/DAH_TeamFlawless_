# DAH 2026 기획 현실성/차별성 검토

> 작성 목적: `docs` 폴더의 DAH 2026 AI Agent Battle 기획을 기준으로, 예선 제출 관점에서 현실성이 부족한 부분과 차별성을 더 선명하게 만들 수 있는 부분을 정리한다.

## 1. 전체 판단

현재 기획의 큰 방향은 괜찮다.

핵심 아이디어는 다음과 같이 정리할 수 있다.

> 무인 정찰체계 관제 환경에서 Red Team Agent가 AI가 믿는 관측 데이터 계층을 공격하고, Blue Team Multi-Agent System이 이를 탐지, 격리, 복구, 보고하는 자율 공방 시뮬레이션.

이 방향은 예선용으로 현실적이다. 실제 UAV, RF, GNSS, C2 프로토콜을 직접 구현하지 않고도 방산 AI 보안 문제를 설명할 수 있고, JSON 로그와 라운드별 결과를 통해 구현 증거를 만들 수 있기 때문이다.

다만 현재 계획은 범위가 조금 넓다. 공격 종류, Blue Agent 수, LLM 연동, Docker, 보고서 작성까지 모두 가져가면 마감 전 완성도가 떨어질 가능성이 있다. 또한 차별성은 문서상으로는 보이지만, 구현 결과에서 드러나는 장치가 더 필요하다.

## 2. 현실성 측면에서 건드릴 부분

### 2.1 공격 범위를 줄이는 것이 좋음

현재 계획에는 다음과 같은 공격들이 포함되어 있다.

- `PRIORITY_POISONING`
- `TELEMETRY_FDI` 또는 `TELEMETRY_SPOOFING`
- `TIME_DESYNC_REPLAY`
- `FAKE_ALLY_SYBIL`
- `INTEGRITY_TAMPER`
- `AGENT_DOS`
- `STEGO_PROMPT_INJECTION`
- `EVASION_BELOW_THRESHOLD`

예선 마감 기준으로 전부 구현하려고 하면 깊이가 부족해질 가능성이 크다. MVP는 핵심 3개 공격만 확실히 구현하고, 나머지는 보고서의 확장 시나리오로 두는 편이 낫다.

우선 구현 추천:

1. `PRIORITY_POISONING`
   - 임무 우선순위 점수를 조작해서 Blue Agent가 잘못된 구역을 선택하게 만드는 공격.
   - 구현이 쉽고, 결과가 눈에 잘 보인다.

2. `TELEMETRY_FDI` 또는 `TELEMETRY_SPOOFING`
   - 실제 상태와 관측 상태를 다르게 만들어 오판을 유도하는 공격.
   - `world_state`와 `observed_state`를 분리하는 기획의 장점이 잘 드러난다.

3. `TIME_DESYNC_REPLAY`
   - timestamp, sequence number를 조작해 과거 명령이나 상태를 최신처럼 보이게 하는 공격.
   - 방어 로직에서 무결성, 순서 검증, replay 방지가 드러나기 좋다.

확장 시나리오로 둘 항목:

- `FAKE_ALLY_SYBIL`
- `INTEGRITY_TAMPER`
- `AGENT_DOS`
- `STEGO_PROMPT_INJECTION`
- `EVASION_BELOW_THRESHOLD`

특히 `STEGO_PROMPT_INJECTION`은 아이디어는 참신하지만 구현 대비 설득력이 흔들릴 수 있다. Vision/OCR/LLM 파이프라인까지 실제로 엮지 않으면 "말로만 있는 공격"처럼 보일 위험이 있다.

### 2.2 Rule-based Agent가 단순 if문처럼 보일 위험

현재 계획은 재현성을 위해 rule-based MVP를 먼저 만들고, LLM은 선택적으로 붙이는 방향이다. 이 판단은 맞다.

다만 심사자가 보면 "AI Agent라기보다 조건문으로 만든 탐지 스크립트 아닌가?"라고 볼 수 있다. 이 위험을 줄이려면 각 Agent를 다음 구조로 설명하고 구현 로그에도 남겨야 한다.

- `goal`: Agent가 달성하려는 목표
- `observation`: Agent가 볼 수 있는 상태
- `actions`: Agent가 선택할 수 있는 행동
- `evidence`: 판단 근거
- `memory`: 이전 라운드 결과 또는 신뢰도 변화

특히 Red Agent가 이전 라운드의 Blue 방어 결과를 보고 다음 공격을 조정해야 한다. 이게 없으면 "자율 공방"이 아니라 "공격 목록 순차 실행"처럼 보인다.

추가하면 좋은 구조:

```json
{
  "agent_memory": {
    "last_attack": "PRIORITY_POISONING",
    "last_detection_result": "detected",
    "blue_defense_pattern": ["ISOLATE_PRIORITY_UPDATE"],
    "next_strategy": "switch_to_telemetry_fdi"
  }
}
```

### 2.3 자체 시뮬레이터의 근거를 더 분명히 해야 함

자체 시뮬레이터는 예선용으로 현실적이다. 하지만 보고서에서는 "왜 이 상태값들이 실제 무인체계 보안 문제를 대표하는가"를 설명해야 한다.

추가할 내용:

- `world_state`와 `observed_state`를 분리한 이유
- C2, telemetry, navigation, mission, integrity, resource 필드가 각각 어떤 공격면을 대표하는지
- 공격별로 "조작 필드 -> Blue 오판 -> 방어 조치 -> 점수 변화" 흐름

예시 표:

| 공격 | 조작 필드 | Blue 오판 | 방어 조치 | 결과 지표 |
|---|---|---|---|---|
| PRIORITY_POISONING | mission priority | 잘못된 목표 구역 선택 | priority update 격리 | mission_degradation 감소 |
| TELEMETRY_FDI | observed battery, motor | 실제 고장 은폐 | telemetry 신뢰도 하향 | detection 성공 |
| TIME_DESYNC_REPLAY | timestamp, sequence | 과거 명령을 최신으로 처리 | command hold | replay 차단 |

### 2.4 LLM은 기본 off가 맞음

외부 LLM API에 의존하면 재현성 문제가 생긴다. 예선 제출물은 Docker로 바로 돌아가는 것이 중요하므로 기본 실행 경로는 rule-based로 유지하는 편이 좋다.

LLM은 다음 정도로만 두는 것이 안전하다.

- `Incident Report Agent`의 선택 기능
- 이미 생성된 데모 로그 또는 샘플 보고서
- `config.py`에서 `USE_LLM=false`가 기본값

보고서에 넣기 좋은 문장:

> 본 시스템은 재현성을 위해 기본 실행 경로에서는 외부 LLM API에 의존하지 않으며, LLM 기반 보고서 생성은 선택 모듈로 분리하였다.

### 2.5 방어가 공격별 1:1 매핑으로만 보이면 약함

현재 방어 정책표는 좋지만, 단순히 "이 공격이면 이 방어"로 보이면 공격 카탈로그 암기처럼 보일 수 있다.

보완 방향:

- 공격 타입을 직접 알지 못해도 invariant violation으로 탐지
- 방어 action은 공통 action으로 추상화
- 탐지 confidence와 mission impact에 따라 방어 강도를 조절

공통 방어 action 예시:

- `QUARANTINE_FIELD`
- `HOLD_COMMAND`
- `FALLBACK_TO_TRUSTED_STATE`
- `REQUEST_REVALIDATION`
- `ENTER_SAFE_MODE`
- `RESTORE_LAST_KNOWN_GOOD`

## 3. 차별성 측면에서 추가하면 좋은 부분

### 3.1 가장 강한 차별성은 상황 인지형 Red Agent

현재 문서에서 가장 좋은 포인트는 Red Agent가 무작위로 공격하지 않고 `situation_tags`를 보고 공격면을 선택한다는 점이다.

이 부분을 프로젝트의 메인 차별성으로 밀어야 한다.

예시:

| 상황 태그 | Red Agent 선택 경향 |
|---|---|
| `GNSS_PRIMARY` | navigation spoofing 또는 telemetry FDI |
| `C2_DEGRADED` | time desync, replay |
| `RESOURCE_PRESSURE` | Agent DoS |
| `SWARM_CONSENSUS` | fake ally, Sybil |
| `MISSION_REPLAN_PENDING` | priority poisoning |

이 구조가 들어가면 프로젝트가 단순 공격 시뮬레이션이 아니라 "상황 적응형 공격 AI"처럼 보인다.

### 3.2 Blue는 최소 방어 원칙을 가져야 함

현실적인 방어 시스템은 의심이 생겼다고 바로 전체 시스템을 멈추지 않는다. Blue Agent가 방어 강도를 조절하면 차별성이 커진다.

Defense Planner가 고려할 기준:

- `confidence`: 공격이라고 판단하는 확신도
- `mission_impact`: 임무에 미치는 영향
- `reversibility`: 조치가 되돌릴 수 있는지
- `safety_risk`: 안전 위험도
- `availability_cost`: 방어 조치로 인한 가용성 손실

방어 강도 예시:

| 조건 | 조치 |
|---|---|
| 낮은 confidence | monitor, request validation |
| 중간 confidence | suspicious field quarantine |
| 높은 confidence | command hold, trusted rollback |
| critical risk | safe mode |

이렇게 하면 Blue Agent가 단순 차단기가 아니라 "임무 지속성과 보안을 함께 고려하는 방어 의사결정자"가 된다.

### 3.2.1 시간차 공격은 방어 과부하 리스크로 관리

Red Agent가 공격을 한 번에 몰아넣지 않고 짧은 간격으로 나누면 Blue의 방어 상태가 계속 유지될 수 있다. 이때 방어 유지 비용, 큐 점유, 탐지 지연이 누적되어 공격자가 직접 시스템을 뚫지 않고도 가용성을 깎는 압박이 된다.

보고서와 구현에서는 이 현상을 `STAGGERED_DEFENSE_PRESSURE` 확장 후보 또는 `AGENT_DOS`의 변형으로 다루고, `availability_cost`, `message_queue_depth`, `detection_latency`로 측정한다. 방어 쪽은 연속 방어 성공 후 안정화 시간, 저위험 이벤트 병합, 레이트리밋, 재검증 우선순위를 둬 방어락처럼 보이지 않게 해야 한다.

### 3.3 점수판이 필요함

로그만 있으면 구현은 보이지만 실험 결과처럼 보이기 어렵다. 라운드별 점수판을 추가하면 보고서 설득력이 크게 올라간다.

추천 지표:

- `attack_success`
- `detection_success`
- `detection_latency`
- `defense_latency`
- `defense_queue_depth`
- `active_defense_slots`
- `mission_degradation`
- `recovery_success`
- `false_positive`
- `availability_cost`

예시:

| Round | Attack | Detected | Defense | Mission Impact | Recovery | Winner |
|---|---|---|---|---|---|---|
| 1 | PRIORITY_POISONING | Yes | quarantine | Low | Success | Blue |
| 2 | TELEMETRY_FDI | Partial | fallback | Medium | Partial | Draw |
| 3 | TIME_DESYNC_REPLAY | Yes | hold command | Low | Success | Blue |

보고서에는 "각 라운드의 로그 파일"과 "요약 점수표"를 함께 넣는 것이 좋다. 특히 방어가 즉시 적용되지 않는다는 점을 보이기 위해 `defense_latency`, `defense_queue_depth`, `active_defense_slots`를 함께 기록한다.

### 3.4 데이터 신뢰도 모델을 넣으면 차별성이 선명해짐

현재 기획은 "AI가 믿는 데이터 구조 자체를 공격한다"는 점이 강점이다. 이 강점을 살리려면 값 자체뿐 아니라 값의 신뢰도도 모델링하는 것이 좋다.

예시:

```json
{
  "battery_percent": {
    "value": 82,
    "source": "telemetry_primary",
    "confidence": 0.62,
    "trusted": false,
    "last_verified_round": 2
  }
}
```

이렇게 하면 Blue Agent는 단순히 `battery_percent=82`만 보는 것이 아니라, "이 값이 어느 출처에서 왔고 얼마나 믿을 수 있는가"를 판단한다.

차별성 문장:

> 본 시스템의 방어 목표는 단순히 공격 이벤트를 탐지하는 것이 아니라, AI Agent가 의사결정에 사용하는 데이터의 신뢰도를 동적으로 평가하고 오염된 관측값을 임무 판단에서 격리하는 것이다.

### 3.5 실패와 한계를 정직하게 쓰는 것이 좋음

자체 시뮬레이터이므로 실제 RF, GNSS, C2 프로토콜 공격을 구현한 것은 아니다. 이 한계는 숨기지 않는 편이 좋다.

대신 다음처럼 정의하면 된다.

> 본 구현은 실제 통신망 침투가 아니라 무인체계 AI가 소비하는 관측 데이터 계층을 추상화하여, 공격이 의사결정 파이프라인에 미치는 영향을 검증하는 예선용 디지털 트윈 MVP이다.

이렇게 쓰면 현실성과 범위 조절이 동시에 설명된다.

## 4. 우선순위 제안

### P0. 반드시 해야 할 것

1. 공격 구현 범위를 핵심 3개로 줄인다.
2. Red Agent에 `situation_tags` 기반 공격 선택을 넣는다.
3. Blue Agent에 `confidence`, `evidence`, `defense_action`을 명시한다.
4. 라운드별 JSON 로그와 요약 점수판을 만든다.
5. LLM은 기본 off로 두고, 선택 기능으로 분리한다.

### P1. 하면 점수가 좋아질 것

1. Red/Blue Agent에 이전 라운드 결과를 반영하는 memory를 넣는다.
2. 데이터 필드에 source, confidence, trusted 같은 신뢰도 메타데이터를 추가한다.
3. Defense Planner가 최소 방어 원칙에 따라 조치를 고르게 한다.
4. 보고서에 공격별 "조작 필드 -> 오판 -> 방어 -> 결과" 표를 넣는다.

### P2. 시간이 남으면 추가

1. `AGENT_DOS`
2. `FAKE_ALLY_SYBIL`
3. `INTEGRITY_TAMPER`
4. LLM 기반 Incident Report Agent
5. 시각화 또는 demo video

## 5. 기획 문구 재정리 제안

현재 기획을 다음 문장으로 압축하면 차별성이 더 선명하다.

> 본 프로젝트는 무인 정찰체계의 실제 통신 침투를 구현하는 대신, AI Agent가 임무 판단에 사용하는 관측 데이터 계층을 디지털 트윈으로 모델링한다. Red Team Agent는 현재 임무 단계와 시스템 상태를 분석해 가장 효과적인 공격면을 선택하고, Blue Team Multi-Agent System은 관측값의 신뢰도와 임무 영향을 함께 평가하여 탐지, 격리, 복구, 보고를 수행한다. 이를 통해 단순한 공격 목록 시뮬레이션이 아니라 상황 인지형 Red Agent와 신뢰도 기반 Blue Agent 간의 자율 공방 구조를 검증한다.

## 6. 최종 결론

현재 기획은 방향 자체는 충분히 좋다. 다만 예선에서는 많은 공격을 얕게 구현하는 것보다 적은 공격을 실제 로그와 점수로 깊게 증명하는 것이 더 강하다.

가장 먼저 수정할 부분은 다음 세 가지다.

1. 공격 범위 축소: 핵심 3개 구현, 나머지는 확장 시나리오.
2. Agent성 강화: Red/Blue가 이전 라운드 결과와 신뢰도를 보고 판단하게 만들기.
3. 차별성 정리: "AI가 믿는 데이터 계층을 공격하고, Blue는 값이 아니라 신뢰도를 방어한다"는 메시지로 통일.

이 세 가지를 잡으면 현실성은 올라가고, 차별성도 보고서와 구현 결과에서 더 명확하게 드러난다.

## 7. 실시간 시각화 플랜

### 7.1 시각화는 넣는 것이 좋음

이 프로젝트는 JSON 로그만으로는 심사자가 상황을 즉시 이해하기 어렵다. 핵심은 "Red Agent가 어떤 데이터를 오염시켰고, Blue Agent가 어떤 근거로 탐지/방어했는가"이므로, 라운드별 상황을 실시간으로 보여주는 화면이 있으면 설득력이 크게 올라간다.

따라서 Streamlit 기반 실시간 대시보드를 추가하는 것을 추천한다.

다만 Streamlit이 프로젝트의 본체가 되면 안 된다. 본체는 Red/Blue Agent 공방 시뮬레이터이고, Streamlit은 공방 결과와 판단 근거를 시각화하는 데모/분석 도구로 두는 것이 좋다.

### 7.2 권장 구조

```text
dah-agent-battle/
  main.py                    # CLI 시뮬레이션 실행
  dashboard.py               # Streamlit 실시간 대시보드
  config.py
  environment/
  agents/
  attacks/
  defenses/
  data/
    initial_state.json
  logs/
    round_logs.jsonl         # 라운드별 append 로그
    latest_state.json        # 현재 상태 스냅샷
    summary.json             # 누적 점수/요약
  reports/
    demo_capture.md
  requirements.txt
  Dockerfile
  README.md
```

실시간성을 위해 `round_logs.json`보다 `round_logs.jsonl`을 추천한다. 라운드가 끝날 때마다 한 줄씩 append하면 Streamlit이 주기적으로 다시 읽어서 화면을 갱신할 수 있다.

### 7.3 실행 방식

기본 실행 경로는 두 개로 나눈다.

```bash
python main.py --rounds 5 --delay 1
streamlit run dashboard.py
```

`main.py`는 각 라운드를 실행하면서 `logs/round_logs.jsonl`, `logs/latest_state.json`, `logs/summary.json`을 계속 갱신한다.

`dashboard.py`는 해당 파일들을 읽어서 화면을 자동 갱신한다.

Streamlit 자동 갱신은 다음 방식 중 하나를 사용한다.

- `st_autorefresh` 사용
- Streamlit 기본 rerun + refresh interval
- 버튼 기반 수동 refresh

외부 패키지 의존성을 줄이고 싶으면 수동 refresh부터 구현하고, 시간이 남으면 자동 refresh를 붙인다.

### 7.4 대시보드 화면 구성

MVP 화면은 4개 탭이면 충분하다.

#### 1. Overview

전체 공방 상태를 요약한다.

보여줄 항목:

- 현재 라운드
- 총 라운드 수
- Red 성공 라운드 수
- Blue 방어 성공 라운드 수
- 탐지 성공률
- 복구 성공률
- 평균 mission risk
- 평균 data trust score

이 화면은 심사자가 실행 직후 전체 상태를 파악하는 용도다.

#### 2. Live Round Timeline

라운드별 흐름을 시간순으로 보여준다.

보여줄 항목:

- Round 번호
- situation tags
- attack type
- manipulated fields
- threat detected 여부
- defense action
- recovery result
- round winner

이 화면이 가장 중요하다. "자율 공방이 실제로 돌고 있다"는 느낌을 가장 직접적으로 준다.

#### 3. World vs Observed

실제 상태와 AI가 관측한 상태를 비교한다.

예:

| Field | World | Observed | Status |
|---|---|---|---|
| battery_percent | 24 | 82 | manipulated |
| motor | FAULT | OK | manipulated |
| position | Zone-A | Zone-C | manipulated |

이 화면은 프로젝트의 핵심 차별점인 "AI가 믿는 데이터 계층 공격"을 가장 잘 보여준다.

조작된 필드는 빨간색 또는 warning 상태로 강조한다.

#### 4. Trust / Risk Chart

라운드별 신뢰도와 위험도 변화를 그래프로 보여준다.

추천 지표:

- `data_trust_score`
- `mission_risk`
- `attack_confidence`
- `availability_cost`
- `recovery_score`

이 화면은 Blue Agent가 단순 if문이 아니라 신뢰도와 위험도를 평가한다는 인상을 준다.

### 7.5 로그 스키마 제안

Streamlit 시각화를 고려하면 라운드 로그에 최소한 다음 필드가 있어야 한다.

```json
{
  "round": 1,
  "timestamp": "2026-07-01T12:00:00",
  "situation_tags": ["RECON_APPROACH", "GNSS_PRIMARY"],
  "attack": {
    "type": "TELEMETRY_FDI",
    "target_fields": ["battery_percent", "motor"],
    "success": true,
    "reason": "Blue agent trusted manipulated telemetry before cross-check."
  },
  "world_state": {
    "battery_percent": 24,
    "motor": "FAULT",
    "position": "Zone-A"
  },
  "observed_state": {
    "battery_percent": 82,
    "motor": "OK",
    "position": "Zone-A"
  },
  "blue": {
    "threat_detected": true,
    "confidence": 0.86,
    "evidence": [
      "battery drain rate inconsistent with reported battery",
      "motor status conflicts with vibration signal"
    ],
    "defense_action": "QUARANTINE_FIELD",
    "recovery_action": "FALLBACK_TO_TRUSTED_STATE",
    "defense_runtime": {
      "active_defense_slots": 2,
      "defense_queue_depth": 1,
      "active_defenses": [
        {
          "action": "QUARANTINE_FIELD",
          "status": "active",
          "remaining_ticks": 1,
          "priority": "high"
        }
      ],
      "pending_defenses": [
        {
          "action": "REQUEST_REVALIDATION",
          "status": "pending",
          "duration_ticks": 2,
          "priority": "medium"
        }
      ]
    }
  },
  "scores": {
    "data_trust_score": 0.42,
    "mission_risk": 0.68,
    "attack_confidence": 0.86,
    "detection_latency_ticks": 1,
    "defense_latency_ticks": 2,
    "defense_queue_depth": 1,
    "availability_cost": 0.15,
    "recovery_score": 0.74
  },
  "winner": "BLUE"
}
```

이 스키마를 먼저 잡아두면 시뮬레이터, 보고서, Streamlit 화면이 같은 데이터를 바라볼 수 있다.

### 7.6 구현 우선순위

#### P0. 최소 실시간 데모

1. `main.py`가 라운드마다 `logs/round_logs.jsonl`을 append한다.
2. `dashboard.py`가 로그를 읽어서 현재 라운드와 타임라인 표를 보여준다.
3. `World vs Observed` 비교 표를 보여준다.
4. `Trust / Risk` line chart를 보여준다.

#### P1. 보기 좋게 만들기

1. 탭 구성 추가: Overview, Timeline, State Diff, Charts.
2. 조작된 필드 강조.
3. 공격/방어 결과를 색상 상태로 표시.
4. 요약 metric 카드 추가.

#### P2. 데모 완성도 강화

1. 자동 refresh.
2. 라운드별 상세 JSON 보기.
3. 공격별 필터.
4. Streamlit 화면 캡처를 보고서에 삽입.
5. Docker에서 Streamlit 실행 방법 추가.

### 7.7 보고서에 넣을 설명 문구

> 본 시스템은 Red/Blue Agent의 공방 결과를 라운드별 JSONL 로그로 저장하고, Streamlit 기반 실시간 대시보드를 통해 공격, 탐지, 방어, 복구 과정을 시각화한다. 대시보드는 실제 상태와 AI가 관측한 상태의 차이, 조작된 데이터 필드, Blue Agent의 판단 근거, 신뢰도/위험도 변화를 함께 보여줌으로써 데이터 오염 공격이 AI 의사결정에 미치는 영향을 직관적으로 검증한다.

### 7.8 최종 판단

Streamlit 시각화는 추가하는 것이 맞다. 예선에서 구현 결과를 보여주는 데 효과적이고, 프로젝트의 차별점인 "데이터 계층 공격과 신뢰도 기반 방어"를 한눈에 설명할 수 있다.

단, 우선순위는 다음 순서가 맞다.

1. 공방 시뮬레이터 완성
2. 라운드 로그 스키마 확정
3. Streamlit 대시보드 연결
4. 자동 refresh와 디자인 개선

대시보드는 얇게 시작하고, 로그와 판단 근거가 잘 보이게 만드는 데 집중하는 것이 좋다.
