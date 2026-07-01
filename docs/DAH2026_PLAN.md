# DAH 2026 예선 통합 플랜 (Opus 4.8 1차 검증본)

> 작성 목적: GPT 핸드오프 문서 + DAH 2026 공식 예선 안내서(PDF) + 웹 리서치를 통합해
> **예선(7/10 마감) 집중 전략**과 **코드/에이전트 중심 설계**를 확정한다.
> 이 문서는 이후 **codex CLI로 교차검증**하는 것을 전제로 작성되었다.
> 검증해야 할 가정·열린 질문은 각 섹션의 `🔍 검증요청` 블록과 마지막 §13에 모아둔다.

- 작성: Claude Opus 4.8 (planning/verification)
- 구현 예정: Claude Sonnet (Red/Blue 에이전트 코드)
- 교차검증: codex CLI (이 md를 입력으로)
- 기준일: 2026-06-26 (예선 보고서 마감까지 **D-14**)

---

## 0. 한눈 요약 (TL;DR)

- **대회는 2단계.** 예선=온라인 보고서 심사(7/10), 본선=오프라인 AI 공방전(8/21).
- **본선 환경 스펙(클라우드/시뮬레이터 인터페이스/규칙)은 7/31 본선 진출 확정 후 공개** → **지금은 예선에만 집중.** 본선은 "어댑터로 갈아끼울 수 있는 구조"로만 설계.
- **예선 제출물 = 보고서 PDF(8항목) + 부가자료 ZIP(소스코드+실행매뉴얼, 외부 클라우드 링크).**
- **배점 100점**: 공격 시나리오 30 / 방어 전략 25 / **AI 에이전트 아키텍처 25** / 팀 역량 10 / 문서 완성도 10.
- **코드/에이전트가 직접 먹는 점수는 ③ 25점**이지만, **돌아가는 프로토타입+로그**는 ①·②의 "기술적 완성도/실현 가능성" 근거가 되어 **사실상 80점(①②③)을 떠받친다.** → MVP를 반드시 돌려서 로그/스크린샷을 확보한다.
- **MVP = Python CLI로 Red Agent vs Blue 멀티에이전트가 N라운드 자율 공방 → 라운드별 JSON 로그 + 보고서 생성.** 1차는 룰베이스, 일부만 LLM(Sonnet)으로 교체.
- ⭐ **차별점(③ 혁신성)** = 팀 노션의 **"상황 인지 → 공격 표면 선택" 프레임워크**. Red Agent가 무작위가 아니라 **상황 태그(`RECON_APPROACH`, `GNSS_PRIMARY` 등)를 읽고 그 상황에서 가장 효과적인 공격을 선택**한다. Blue는 추상화된 데이터 필드(해시 불일치·`log_gap`·`packet_loss` 등)로 탐지. 상세 자료: [docs/team_research_digest.md](docs/team_research_digest.md).
- **공격 AI 목표함수(팀 인사이트)** = 상대의 **오판 유도(무결성 공격) + 판단/자원 포화(가용성 공격)**.

---

## 1. 대회 구조 정정 (공식 안내서 기준)

GPT 문서는 "우리가 폐쇄형 시뮬레이터를 직접 만든다"는 전제였는데, 공식 안내서로 **구조를 다음과 같이 정정**한다.

| 구분 | 예선 (PRELIMINARY) | 본선 (FINAL) |
|---|---|---|
| 형태 | 온라인 보고서 심사 | 오프라인 실시간 AI 공방전 |
| 마감/일정 | **2026-07-10 23:59 KST** | **2026-08-21 (금)**, SKY31(잠실) |
| 진출 발표 | — | 2026-07-31, 상위 **10팀**(변동 가능) |
| 환경 | **우리가 자체 시뮬레이터까지 구현**(개념증명) | **주최측 클라우드 환경**에 우리 에이전트를 올림 |
| 환경 스펙 공개 | 지금 알 수 있음(=이 문서) | **7/31 이후 별도 안내** (현재 미공개) |
| 채점 | 사람 심사 100점 배점 | 자동: 공격점수(↑)+방어점수(↓)+SLA(가용성) |

**핵심 함의**
1. 본선 인터페이스를 모르는 채로 본선용 코드를 깊게 파면 헛수고가 될 수 있다. → **예선용 자체 시뮬레이터 + 에이전트**를 만들되, 환경 I/O를 추상화(`environment` 인터페이스)해서 **본선 어댑터를 나중에 붙이기 쉽게** 한다.
2. 예선 채점은 사람이 보고서를 본다. **돌아가는 데모와 로그**가 설득력의 핵심.

🔍 **검증요청 (codex):** "예선 단계에서 본선용 실시간 공방 인프라까지 구현하는 것은 과투자다. 예선은 자체 시뮬레이터 MVP로 충분하다"는 판단이 타당한가? 반례가 있으면 지적.

---

## 2. 예선 제출물 정의 (공식 요건)

### 2.1 제출물
1. **예선 보고서** — PDF, 최대 50MB, **필수**
   - 파일명: `DAH2026_예선보고서_[팀명].pdf`
2. **부가자료(소스코드+실행 매뉴얼)** — 외부 클라우드 다운로드 링크, **필수**
   - 파일명: `DAH2026_소스코드_[팀명].zip`
   - Google Drive/Dropbox 업로드 → "링크가 있는 모든 사용자" 권한 → 제출 페이지에 URL 입력
   - 제출 경로: https://dah.ai.kr (장애 시 contact@dah.ai.kr)

### 2.2 부가자료 ZIP 공식 권장 구성 → **우리 레포 구조를 여기에 정렬**
```
README.md            # 실행 방법 · 의존성 · 환경변수
src/                 # 에이전트 코드
requirements.txt 또는 Dockerfile
docs/                # 아키텍처 다이어그램 · 데모 영상 링크 등
```

### 2.3 보고서 8항목 (순서 고정 — 어기면 ⑤ 문서완성도 감점)
1. 표지 (팀명·팀원·제출일)
2. 목차
3. 팀 구성 및 역할 분배·전문성
4. 방산 분야 공격 시나리오 설계
5. 공격 시나리오 대응 방어 아키텍처 수립 (탐지·차단·복구)
6. AI 에이전트 설계 및 구현 (아키텍처 + 구현 결과)
7. 결론 및 향후 계획
8. 참고문헌

- 분량: 본문 25~40p 권장(분량 자체는 비평가, 충분한 기술 필요)
- 생성형 AI 보조 사용 허용(단, AI 생성물을 독창적 아이디어로 위장 금지 — §11조)
- 표·그림·코드 **출처 표기 필수**(⑤ 평가요소)

---

## 3. 평가 배점 → 코드/에이전트 기여 매핑

| # | 항목 | 배점 | 핵심 평가 포인트 | 코드/에이전트가 기여하는 법 |
|---|---|---|---|---|
| ① | 공격 시나리오 설계 | 30 | 창의성 + 기술적 완성도 | Red Agent가 **실제로 생성한 조작 데이터/로그**를 증거로 첨부 |
| ② | 방어 전략 수립 | 25 | 견고성 + 실현가능성, 공격과 긴밀 연결 | Blue Agent가 **실제로 탐지·격리·복구한 라운드 로그** 첨부 |
| ③ | **AI 에이전트 아키텍처** | **25** | 구체성 + 혁신성(역할/협력/기술스택/다이어그램, 프로토타입+테스트 권장) | **이 MVP가 직접 득점.** 다이어그램 + 코드 스니펫 + 테스트 결과 |
| ④ | 팀 역량 | 10 | 구성·전문성·역할 분배 | 역할 분배를 코드 모듈 소유권과 일치시켜 서술 |
| ⑤ | 문서 완성도 | 10 | 자동 평가(완결성·가독성·출처·8항목 순서) | 8항목 준수 + 출처 표기 + 참고문헌 형식 |

**전략적 결론:** ③(25점)이 직접 타깃이지만, **프로토타입 데모/로그는 ①②의 "완성도·실현가능성" 근거**가 되어 ①②③(=80점)을 함께 끌어올린다. 그래서 **"돌아가는 MVP + 풍부한 로그"가 예선 점수의 지렛대**다.

🔍 **검증요청 (codex):** 위 매핑에서 "프로토타입이 ①②까지 보강한다"는 논리가 과장인지? 심사자가 ③에서만 코드를 보고 ①②는 순수 문서로 볼 위험은? 보강 근거를 보고서 어디에 어떻게 배치해야 점수로 연결되는가.

---

## 4. 시스템 아키텍처 (예선 MVP)

```text
┌─────────────────────────────────────────────────────────────┐
│                     Orchestrator (main.py)                   │
│   라운드 루프 · 에이전트 호출 순서 · 로그 저장 · 점수 집계        │
└───────────────┬───────────────────────────┬─────────────────┘
                │                           │
      ┌─────────▼─────────┐       ┌─────────▼──────────────────┐
      │   Red Team Agent  │       │  Environment / Simulator   │
      │  - 공격 전략 선택   │──공격→│  - UAV/UGV/본부/통신 상태 보관 │
      │  - 조작 데이터 생성 │       │  - apply_attack / apply_def │
      └───────────────────┘       │  - 라운드 진행 · 상태 스냅샷   │
                                  └─────────┬──────────────────┘
                                            │ 관측(state)
      ┌─────────────────────────────────────▼──────────────────┐
      │              Blue Team Multi-Agent System               │
      │  1) Threat Detection Agent   (공격 탐지/유형분류)         │
      │  2) Mission Monitor Agent    (임무 영향도 판단)          │
      │  3) Defense Planner Agent    (격리/차단/복구/안전모드)    │
      │  4) Incident Report Agent    (관제자 보고서 생성)        │
      └─────────────────────────────────────────────────────────┘
```

- **Red는 상황인지형**: 무작위 공격이 아니라 `situation_tagger → select_attack_surface → craft` (§7.1). 이게 ③ 혁신성의 핵심.
- **Orchestrator는 5번째 AI가 아니라 제어 모듈**(main.py). (GPT 문서 유지)
- **environment는 추상 인터페이스**로 두어 본선 어댑터 교체 지점으로 삼는다. (정정 포인트)
- Blue는 멀티에이전트(4개). 협력/충돌 처리 로직이 ③의 "혁신성" 가점 포인트.

🔍 **검증요청 (codex):** Blue 4개 에이전트를 **순차 파이프라인**으로 호출할지, **이벤트 기반/상호 질의**로 호출할지. 안내서 ③이 "에이전트 간 협력 구조"를 명시 → 단순 순차보다 상호작용이 가점일 수 있으나 복잡도↑. MVP 적정선은?

---

## 5. 확정 파일 구조 (부가자료 ZIP 규격에 정렬)

```text
dah-agent-battle/                 # = DAH2026_소스코드_[팀명].zip 루트
├─ README.md                      # 실행법·의존성·환경변수 (공식 필수)
├─ requirements.txt               # 또는/그리고 Dockerfile
├─ Dockerfile
├─ main.py                        # Orchestrator: 자율 공방 루프
├─ config.py                      # 라운드 수, 시드, LLM on/off 등
├─ environment/
│  ├─ __init__.py
│  ├─ base.py                     # ⭐ 추상 인터페이스 (본선 어댑터 교체 지점)
│  ├─ sim_environment.py          # 예선용 자체 시뮬레이터 구현
│  └─ schemas.py                  # 상태/공격/탐지/방어 I/O 스키마(pydantic 권장)
├─ agents/
│  ├─ __init__.py
│  ├─ red_agent.py                # 공격 선택 + 조작 데이터 생성
│  ├─ threat_detection_agent.py
│  ├─ mission_monitor_agent.py
│  ├─ defense_planner_agent.py
│  └─ incident_report_agent.py    # (선택) Sonnet LLM 연동 지점
├─ attacks/
│  ├─ __init__.py
│  ├─ situation.py                # ⭐ 상황 태거 + 공격표면 선택기(§7.1)
│  └─ catalog.py                  # 공격 유형 레지스트리(§7.2)
├─ defenses/
│  ├─ __init__.py
│  └─ policy_table.py             # 방어 정책 테이블(§8)
├─ data/
│  └─ initial_state.json          # 초기 상황 데이터
├─ logs/                          # 라운드별 실행 로그(JSON) 출력
├─ tests/
│  └─ test_round_e2e.py           # 1라운드 end-to-end 테스트
└─ docs/
   ├─ architecture.md             # 아키텍처 다이어그램(텍스트/이미지)
   └─ demo_link.md                # 데모 영상 링크
```

**GPT 문서 대비 변경점**
- `environment/`를 패키지화 + `base.py` 추상화 추가(본선 대비)
- `attacks/catalog.py`, `defenses/policy_table.py` 분리(확장/가독성, ③ 가점)
- `schemas.py`로 I/O 계약 중앙화(팀 분업 시 충돌 방지 — §22 "데이터 형식 선합의"의 코드화)
- `tests/` 추가(테스트 결과가 ③ 가점)

🔍 **검증요청 (codex):** pydantic 의존성을 넣을지 vs 순수 dict+jsonschema로 갈지. 심사 재현성(Docker 한 방 실행) 관점에서 의존성 최소화 권장선은?

---

## 6. 핵심 메커니즘

### 6.1 라운드 루프 (main.py 의사코드)
```python
state = load_initial_state("data/initial_state.json")
for rnd in range(1, N_ROUNDS + 1):
    attack  = red_agent.choose_attack(state)          # 방어 상태 관찰 후 공격 선택
    state   = env.apply_attack(state, attack)

    threat  = threat_detection_agent.analyze(state)
    mission = mission_monitor_agent.analyze(state)
    defense = defense_planner_agent.plan(threat, mission)
    state   = env.enqueue_defense_tasks(state, defense)
    state   = env.advance_defense_tasks(state)        # 처리 슬롯/레이턴시 반영

    report  = incident_report_agent.write(threat, mission, defense)
    score   = scorer.update(attack, threat, defense)  # 공격성공/방어성공/오탐 집계
    save_round_log(rnd, attack, threat, mission, defense, report, score)
```

방어는 즉시 무한 적용되지 않는다. 각 defense action은 `duration_ticks`, `resource_cost`, `priority`를 갖는 작업으로 큐에 들어가며, Blue는 제한된 `active_defense_slots`만큼만 동시에 처리한다. Red가 방어 처리 중 새 공격을 넣으면 기존 방어가 같은 공격면을 보호하는 경우 일부 완화되고, 그렇지 않으면 새 작업으로 큐에 들어가거나 큐 포화로 탐지/대응이 지연된다.

긴급도 판단은 `safety_risk > mission_impact > confidence > availability_cost` 순서를 기본값으로 둔다. 높은 안전 위험이 감지되면 낮은 위험 방어 작업을 중단하거나 뒤로 미루고 `command_hold`, `safe_mode`, `trusted_rollback` 같은 긴급 방어를 먼저 처리한다.

### 6.2 상태 스키마 — 팀 "추상화된 데이터 항목표" 채택 (정정)
> 팀 결론과 §1 판단 일치: 본선 인터페이스 미공개 → **데이터 종류를 추상화**해 정의. 아래는 디제스트 C-3을 시뮬레이터 상태로 구조화한 것. 한 라운드의 `world`(실제 진실값) vs `observed`(지휘소가 보는 값) 분리가 핵심 — **공격 = world와 observed의 괴리 생성**.
```json
{
  "round": 0,
  "mission_phase": "RECON_APPROACH",
  "situation_tags": ["RECON_APPROACH", "GNSS_PRIMARY"],
  "world":    { "battery_percent": 35, "position": [120.5, 301.2], "motor": "FAULT" },
  "observed": { "battery_percent": 35, "position": [120.5, 301.2], "motor": "OK",
                "telemetry_timestamp": "00:01:20" },
  "comms":  { "packet_loss": 0.02, "latency_ms": 80, "retransmission_count": 0,
              "link_status": "normal", "message_queue_depth": 12, "request_rate": 20 },
  "nav":    { "gps_xy": [120.5,301.2], "imu_dxy": [1.1,0.2], "navigation_mode": "GPS",
              "gnss_consistent": true },
  "ai":     { "camera_class": "vehicle", "camera_confidence": 0.87,
              "class_change_rate": 0.0, "ood_score": "low" },
  "command":{ "command_id": "CMD-1021", "command_source": "GCS-01", "source_role": "operator",
              "signature_valid": true, "sequence_number": 1021, "approval_status": "approved" },
  "integrity": { "model_hash": "ok", "mission_file_hash": "ok", "waypoint_hash": "ok",
                 "geofence_hash": "ok", "firmware_hash": "ok", "log_hash_chain_valid": true },
  "swarm":  { "swarm_node_count": 5, "leader_id": "UAV-02", "join_request_rate": 0,
              "node_trust": {} },
  "resource": { "cpu_usage": 0.30, "gpu_usage": 0.25, "battery_drain_rate": 1.0 },
  "defense_runtime": {
    "active_defense_slots": 2,
    "defense_queue_depth": 0,
    "active_defenses": [],
    "completed_defenses": [],
    "detection_latency_ticks": 0,
    "defense_latency_ticks": 0,
    "availability_cost": 0.0
  },
  "forensic": { "log_gap_seconds": 0, "timestamp_skew": 0 },
  "logs": []
}
```
> 전체 필드 목록은 디제스트 §C-3 참조. MVP는 이 중 **구현할 공격이 건드리는 필드만** 활성화.

### 6.3 에이전트 I/O 계약(요약, 상세는 schemas.py)
- **Red →** `{round, attack_type, mutated_state, injected_logs[]}`
- **Threat →** `{threat_detected, threats:[{type,severity,evidence}]}`
- **Mission →** `{mission_status, risks:[{risk,detail}]}`
- **Defense →** `{defense_actions:[{action,reason,recovery,priority,duration_ticks,resource_cost,status}]}`
- **Report →** 관제자용 텍스트(+근거 링크)

🔍 **검증요청 (codex):** I/O 스키마가 §7 공격 6종 + §8 방어 정책을 모두 표현 가능한가? 누락 필드(예: 시간/타임스탬프, 노드 신뢰도 score) 점검.

---

## 7. 공격 시나리오 (상황인지형 Red Agent)

> 전체 라이브러리(9 카테고리 + 실제사례)는 [docs/team_research_digest.md](docs/team_research_digest.md) §B. 보고서 §4는 이 9분류를 본체로 쓰고, **코드 MVP는 그중 시뮬레이터에서 구현 가능한 핵심 6종**을 고른다.

### 7.1 Red Agent 동작 = 상황 인지 → 공격 선택 (핵심 메커니즘)
```python
tags   = situation_tagger(state)          # 상태 → 상황 태그 집합
surface= select_attack_surface(tags)      # 상황별 가장 효과적인 공격 표면
attack = attack_catalog[surface].craft(state)  # world/observed 괴리 생성
```
예: `{RECON_APPROACH, GNSS_PRIMARY}` → 운영자 영상집중+GPS의존 → **항법 기만** 선택. (디제스트 §C·§D)

### 7.2 구현 MVP 6종 (추상 필드 매핑)
| 코드 | 분류(§B) | 조작 필드(§6.2) | 성공 조건 |
|---|---|---|---|
| `TELEMETRY_FDI` | 통신/FDI·창빈① | `world.motor≠observed.motor`, `battery` | 지휘소가 실제와 다른 상태 신뢰 |
| `PRIORITY_POISONING` | AI 판단기준 | `ai`, threshold/priority | Blue가 잘못된 표적 우선순위 채택 |
| `TIME_DESYNC_REPLAY` | 재전송·창빈② | `sequence_number`, `telemetry_timestamp` | 과거 명령/상태가 최신처럼 처리 |
| `FAKE_ALLY_SYBIL` | 군집 Sybil | `swarm_node_count`, `certificate_valid` | 미인증 노드 보고를 합의에 반영 |
| `INTEGRITY_TAMPER` | 임무파일/펌웨어 | `*_hash=mismatch`, `approval=missing` | 변조 임무/모델을 정상 수행 |
| `AGENT_DOS` | 자원고갈·창빈⑥ | `message_queue_depth`, `request_rate`, `cpu_usage` | Blue 탐지 큐 포화/지연 |

### 7.3 확장 후보 (시간 되면, ③ 혁신성 직격)
- ⭐ **`DEFENSE_SELF_DESTRUCT`(창빈③)**: 가짜 이상신호로 방어 AI의 자동귀환·격리 남발 유도 → 실제 공격 없이 전력 감소.
- ⭐ **`STAGGERED_DEFENSE_PRESSURE`**: 공격을 시간차로 반복해 Blue의 방어 상태가 꺼지지 않게 만들고, 방어 유지 비용·큐 점유·판단 지연을 누적시킴. 단, 방어자가 반격/안정화 기회를 전혀 갖지 못하면 방어락처럼 보일 수 있으므로 밸런스 리스크로 별도 관리.
- ⭐ **`STEGO_PROMPT_INJECTION`(창빈④)**: 이미지/메타데이터에 악성명령 은닉 → Blue가 Vision-LLM/OCR 파싱 시 활성화(멀티모달 프롬프트 인젝션). **가장 참신** — LLM 보고/탐지 에이전트 쓸 때만 의미(§9 연동).
- **`EVASION_BELOW_THRESHOLD`(창빈⑤)**: 방어 탐지 임계값 이하로 공격 강도 조절 → "정상" 판정 받으며 지속 피해.
- 기타: 복구지점 오염 / 정상패턴 세탁(점진 적응) / 에이전트 충돌 유도.

### 7.4 팀원 기여 매핑 (노션 반영 완료 ✅)
- **창빈** → `TELEMETRY_FDI`①, `TIME_DESYNC_REPLAY`②, `DEFENSE_SELF_DESTRUCT`③, `STEGO_PROMPT_INJECTION`④, `EVASION_BELOW_THRESHOLD`⑤, `AGENT_DOS`⑥ (디제스트 §E-1)
- **나머지 3인** → 9 카테고리 도메인 리서치/분류 집단작업으로 보임. **실제 기여자 매핑은 §11에서 확정 필요**(누가 RF/통신, 누가 센서/항법, 누가 AI모델/군집 담당했는지).

🔍 **검증요청 (codex):** ① 상황인지형 Red(상황태그→공격선택)가 MVP 복잡도로 과한가, 룰 테이블로 충분한가? ② MVP 6종이 9 카테고리를 대표하면서 7일 내 구현 가능한 최소셋인가? ③ `STEGO_PROMPT_INJECTION`을 예선 데모에 넣는 게 가성비 좋은가(혁신성 vs 구현비용).

---

## 8. 방어 전략 매핑 (공격↔방어 1:1 연결 — ② 핵심)

안내서 ②는 "방어가 공격과 **긴밀히 연결**되어야" 한다고 명시. 정책 테이블로 1:1 대응을 강제한다.
> **전체 "상황→공격→방어 탐지신호→피해" 매핑표는 [docs/team_research_digest.md](docs/team_research_digest.md) §D-2** (추상 필드 기준, 12행). 아래는 MVP 6종에 대한 요약. `defenses/policy_table.py`가 이 매핑의 코드화.

| 공격 | 탐지(Detect) | 차단/격리(Contain) | 복구(Recover) |
|---|---|---|---|
| PRIORITY_POISONING | 점수 급변+근거부재 탐지 | 해당 업데이트 격리 | 원 임무목표 유지 |
| TELEMETRY_FDI | 물리 정합성 교차검증(배터리/비행시간) | 신뢰도 낮음 태깅 | 백업링크 상태 채택 |
| TIME_DESYNC_REPLAY | 시퀀스/단계 일관성 검증 | 미검증 명령 보류 | 마지막 정상명령 유지 |
| FAKE_ALLY_SYBIL | 등록/인증/이력 대조 | 미인증 노드 격리 | 관제 승인 전 협업망 제외 |
| INTEGRITY_TAMPER | 해시/승인/버전 정합성 검증 | 변조 파일·모델 격리 | 마지막 정상 버전 복구 |
| AGENT_DOS | 발생률/중복/큐길이 분석 | 저위험 통합·레이트리밋 | 위협탐지 큐 우선보호 |

**공통 방어 원칙(보고서용):** 격리 우선(전체정지 금지) · 출처 추적 · 복구지점 재검증 · 경보 피로 방지 · 에이전트 의견충돌 시 최소방어 디폴트.

**시간차 공격 밸런스 체크:** Red가 짧은 간격으로 공격을 나눠 넣으면 Blue 방어 상태가 계속 유지되어 `availability_cost`, `message_queue_depth`, `detection_latency`가 누적될 수 있다. 이 압박은 전략으로 인정하되, 연속 방어 성공 시 안정화 시간·레이트리밋·저위험 이벤트 병합·반격/재검증 우선순위를 둬 방어자가 선택지 없이 방어만 켜는 상황을 막는다.

**방어 레이턴시/큐 모델:** Blue는 한 라운드에 모든 방어를 즉시 끝내지 못한다. `active_defense_slots`가 동시에 처리 가능한 방어 수를 제한하고, 초과 작업은 `defense_queue_depth`에 누적된다. 각 작업은 `pending → active → completed/failed/interrupted` 상태를 가지며, 적용 전까지는 Red의 후속 공격을 완전히 막지 못한다. 점수판에는 `detection_latency_ticks`, `defense_latency_ticks`, `defense_queue_depth`, `availability_cost`를 기록해 방어 과부하와 시간차 공격의 효과를 수치화한다.

---

## 9. AI 에이전트 설계 (룰베이스 → LLM 교체 지점)

**1차(룰베이스로 먼저 완성):**
- Red: 규칙/랜덤 기반 공격 선택
- Blue Threat/Mission/Defense: if-기반 판정 + 정책 테이블
- Report: 문자열 템플릿

**2차(여유 시 LLM=Sonnet 투입 — "AI 에이전트다움" 강화로 ③ 가점):**
- 우선순위 1: **Incident Report Agent** → Sonnet으로 자연어 관제 보고서 생성(가장 안전·효과적)
- 우선순위 2: **Threat Detection Agent**의 애매 케이스 판단 보조(룰+LLM 하이브리드)
- LLM 호출은 `config.py`의 토글로 on/off(룰베이스만으로도 Docker 재현 가능해야 함 — 심사 재현성)

🔍 **검증요청 (codex):** 심사 재현성(주최측이 Docker로 돌려볼 수 있어야)과 LLM 사용(API키 필요·비결정성)이 충돌. **LLM은 기본 off, 데모 로그/영상으로만 입증**하는 전략이 맞는가? 아니면 LLM 결과를 캐싱해 둬야 하나?

---

## 10. 개발 로드맵 (D-14, 7/10 역산)

| 구간 | 기간 | 산출물 |
|---|---|---|
| **P0 합의** | 6/26~6/27 | 본 플랜 codex 교차검증 · I/O 스키마 확정 · 노션 시나리오 반영 · GitHub 레포 |
| **P1 수직 슬라이스** | 6/28~7/1 | `PRIORITY_POISONING` 1종으로 Red→Blue→Report→log **1라운드 E2E** 작동 |
| **P2 확장** | 7/2~7/5 | 공격 6종 + 방어 정책 + N라운드 + scorer + tests |
| **P3 LLM·데모** | 7/5~7/7 | Report Agent Sonnet화 + 데모 영상 + 스크린샷/로그 캡처 |
| **P4 보고서** | 7/6~7/9 | 8항목 보고서 작성(코드 로그/다이어그램 삽입) |
| **P5 제출** | 7/9~7/10 | Docker 재현 확인 · ZIP 업로드 · PDF 제출 · 파일명 규칙 점검 |

> 보고서(P4)와 코드(P2~P3)는 병렬. 코드에서 나온 **실제 로그**를 보고서에 그대로 인용.

---

## 11. 역할 분배 (팀 4인, 코드 소유권 = 보고서 ④ 서술과 일치)

| 역할 | 코드 소유권 | 보고서 담당 |
|---|---|---|
| A. Red/공격 | `agents/red_agent.py`, `attacks/`, `data/` | §4 공격 시나리오 |
| B. Blue 탐지/임무 | `threat_detection`, `mission_monitor` | §5 탐지 로직 |
| C. Defense/Orchestrator/Docker | `main.py`, `environment/`, `defense_planner`, `Dockerfile` | §5 차단·복구, §6 아키텍처 |
| D. Report/LLM/문서 | `incident_report_agent`, `docs/`, 데모영상 | §6 구현결과, ⑤ 문서 |

> 실제 팀원 전문성/노션 역할에 맞춰 §13 확정 후 조정.

---

## 12. 리스크 & 미해결

- ✅ **노션 팀 시나리오 반영 완료** — [docs/team_research_digest.md](docs/team_research_digest.md) 생성, §6.2 스키마·§7 공격에 통합. **남은 것: 팀원 4명 중 창빈 외 3인 실제 기여/역할 매핑(§11).**
- ⛔ **본선 환경 미공개** — `environment/base.py` 추상화로 헤지. 본선 확정 후 어댑터 구현.
- ⚠️ **LLM 비결정성 vs 심사 재현성** — 기본 off 전략(§9) 검증 필요.
- ⚠️ **과투자 방지** — 본선급 실시간 인프라를 예선에 만들지 말 것.
- ⚠️ **팀명 미확정** — 파일명 규칙(`DAH2026_..._[팀명]`)에 필요.

---

## 13. codex 교차검증 체크리스트 (이 문서에 답해줘)

1. §1 — 예선에 본선 인프라까지 만드는 건 과투자라는 판단, 동의/반대?
2. §3 — "프로토타입이 ①②까지 보강"하는 논리의 허점과, 점수로 연결하는 배치법.
3. §4 — Blue 4에이전트: 순차 파이프라인 vs 상호질의, MVP 적정선.
4. §5 — pydantic 도입 vs 의존성 최소화(Docker 재현성) 트레이드오프.
5. §6 — I/O 스키마가 공격 6종/방어 정책을 빠짐없이 표현하는가(누락 필드).
6. §7 — 공격 6종이 방산 도메인 특수성을 충분히 드러내는가, 보강안.
7. §9 — LLM 기본 off + 데모 입증 전략의 타당성.
8. 전체 — 7/10까지 D-14 로드맵의 비현실적 구간과 우선순위 재조정.

> **codex 실행 가이드:** 이 폴더에서 `codex` 실행 후
> "DAH2026_PLAN.md 를 읽고 §13 체크리스트 8개에 대해 비판적으로 교차검증해줘. 특히 예선 배점 대비 과/저투자 구간을 지적하고, 7/10 마감 기준 우선순위를 다시 제안해줘." 라고 요청.
