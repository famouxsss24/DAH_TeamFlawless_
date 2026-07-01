# DAH 2026 — 세션 인계 문서 (HANDOFF)

> **이 파일의 목적:** 작업 세션이 끊겨도 어떤 도구(새 Claude Code 세션 · Codex · 웹 LLM)에서든 이걸 먼저 읽으면 바로 이어갈 수 있게 한다.
> **갱신 규칙:** 큰 결정이나 진척이 생기면 이 파일을 업데이트한다. (오래된 인계는 거짓말이 된다)
> 최종 갱신: 2026-07-01 (MVP 코어 구현 + Codex 크로스체크 반영)

---

## 0. 한 줄 현황

플래닝 완료 + **MVP 코어 코드 구현 완료(P1~P2 관통, P3 일부)**. `src/` 에 공격 3종 E2E·불변식 탐지·§9.3 채점(지표 3분리)·해시로그·Stealth Controller(공진화)·capabilities 마비모델까지 구현, **테스트 12개 통과**. Codex 크로스체크 1회 완료 후 high+확정결정 항목 반영. **다음: 보고서 그림(`reports/figures.py`, Must) + 잔여 크로스체크 항목(#3 K윈도·#6 campaign모드·#8 mid_incident).**

> ⚠️ **작업 폴더 주의:** 정본은 `광운대_정융 유명현\개인 프로젝트\DAH`(Drive 동기화). 구 junction 이 풀려 `Desktop\개인 프로젝트\DAH` 사본이 생겼었음 — 그 사본이 아니라 **이 정본 폴더에서만** 작업할 것. 정본의 깨진 `.git` 은 2026-07-01 에 `init + origin 연결 + reset --mixed origin/main` 으로 복구함.

---

## 1. 이 프로젝트가 뭔지 (30초)

방산 무인 정찰체계 관제 AI를 대상으로 **Red(공격 AI)와 Blue(방어 멀티에이전트)가 라운드 기반으로 자율 공방하는 시뮬레이션**. DAH 2026 예선(보고서 심사)용. 실제 해킹이 아니라 "AI가 믿는 데이터 계층"만 공격/방어하는 폐쇄형 시뮬레이터.

전체 설계는 **`docs/DAH2026_MASTER_PLANNING.md`** (= 레포 README)에 다 있음. 막히면 거기 섹션 번호 참조.

---

## 2. 문서 지도

| 파일 | 내용 | 비고 |
|---|---|---|
| `docs/DAH2026_MASTER_PLANNING.md` | **메인 설계 문서(v3 보고서 정렬판)** | GitHub README와 동일본 |
| `docs/DAH2026_쉬운설명_팀원용.md` | 고등학생 수준 설명 + 용어 사전 | 팀원 온보딩용 |
| `docs/HANDOFF.md` | 이 파일(세션 인계) | — |
| `assets/overview.svg` | 플래닝 한 장 요약 다이어그램 | README 상단 임베드 |
| `docs/DAH2026_PLAN.md` 외 3개 | 원천 자료(팀 리서치·코덱스 리뷰·chatgpt 정리) | 마스터플래닝의 출처 |

---

## 3. 확정된 핵심 결정 (재논의 금지 — 이미 합의됨)

1. **진실 분리(가장 중요):** `world`(진짜 상태)는 **scorer(채점관)만** 접근. Blue는 `world` 제거한 redacted state만 받음. **Red도 `world`를 안 읽고 `observed`만 조작**(거짓 만드는 데 진짜 값 불필요, 성패는 scorer가 판정). → 마스터플래닝 §4.1~4.2, §6.2~6.3.
2. **불변식 기반 탐지:** Blue는 공격 이름을 모르고 `observed` 내부 모순(불변식 위반)으로 탐지. 공격별 1:1 if문 아님. → §5.1, §7.1.
3. **가중치 공격 선택:** ON/OFF 아니라 feasibility 기반 weight 룰렛. `out_of_scope` 공격은 `realistic` 모드에서 weight=0(안 나옴), `exhaustive` 모드에서만 1. 라운드 결과로 weight 갱신(적응형). → §6.3~6.4.
4. **공진화(Should):** Red 가중치 + Blue 임계값을 매 라운드 갱신. static vs coevolution 비교 실험 필수. → §10.2.
5. **피로스의 승리:** 과방어로 `availability`/`trust_budget` 고갈 시 Red 소모 승리(`RED_ATTRITION`). "방어 성공 ≠ 임무 성공". → §9.
6. **채점 수식 고정:** `attack_success`/`detection_success`/`AVAIL_FLOOR=0.5`/`RECOVERY_TARGET=0.7` 등 §9.3에 정의. 공격별 target domain은 `trusted_value↔observed_value`로 일반화.
7. **공격 3종만 깊게(Must):** PRIORITY_POISONING / TELEMETRY_FDI / TIME_DESYNC_REPLAY. 나머지는 카탈로그에만.
8. **시각화 2층:** 보고서 정적 그림(PNG, Must) > Streamlit 라이브 대시보드·데모 영상(Nice). `reports/figures.py`로 PNG 생성. → §10.1.
9. **결정성:** `config.SEED` 고정, `--seed` 플래그, 데모 로그 동봉. → §5.5.
10. **시나리오 타입:** clean_start(기본) / degraded_start(마비 상태 복구) / mid_incident. degraded는 `capabilities` 필드로 마비 표현. → §3.3.
11. **LLM 기본 off:** 재현성 위해. Incident Report에만 선택 적용.

---

## 4. GitHub / Git 상태

- **레포:** `k1changbin/DAH_Flawless`, 기본 브랜치 `main`. (창빈 소유, 본인은 collaborator, `WRITE` 권한, gh 계정 `famouxsss24`)
- **레포에 올라간 것(= 새 기계가 clone하면 받는 것):** `README.md`(=마스터플래닝), `assets/overview.svg`, `docs/`(HANDOFF·마스터플래닝 등 우리 문서), `.claude/commands/`(슬래시 커맨드), `scripts/crosscheck.ps1`, `.gitignore`. + 창빈 작업(`docs/schema_design.md` 등), `tmp/pdfs/`.
- **새 기계 셋업(권장):** `gh` 설치+로그인 → `git clone https://github.com/k1changbin/DAH_Flawless DAH` → 그 폴더에서 Claude Code 시작. 그러면 로컬 git이 처음부터 올바르게 잡히고 `git push`도 바로 됨.
- **푸시:** clone한 폴더에서 `git add … && git commit && git push`. (로컬 git이 꼬이면 임시폴더에 `gh repo clone` → 복사 → push.)
- ⚠️ **구 노트북 이슈(새 기계엔 무관):** 구 노트북에서 `Desktop\개인 프로젝트`가 `광운대_정융 유명현\개인 프로젝트`로 가는 junction이었는데 세션 중 풀려 DAH 폴더가 둘로 갈라졌었음. 새 기계 clone이면 이 문제 자체가 없음.

---

## 5. 다음 할 일

### 5.1 완료됨 (2026-07-01)

- ✅ `src/schemas.py`·`state.py`(world 2층: external+entity_truth + `capabilities`)·`config.py`
- ✅ `src/environment/{simulator,tagger}.py` — `apply_attack`(Mutation Engine)·`redact_state`·방어 큐
- ✅ `src/attacks/catalog.py` — feasibility/weight, out_of_scope realistic=0
- ✅ 공격 3종 E2E (TELEMETRY_FDI / PRIORITY_POISONING / TIME_DESYNC_REPLAY)
- ✅ `src/agents/red_agent.py` — Red 8역할 + **StealthController**(공진화), `blue.py` 4-agent
- ✅ `src/defenses/invariants.py` — 불변식 탐지(공격명 비의존) + capabilities 마비 반영
- ✅ `src/scoring/scorer.py` — §9.3 **target_mismatch/attack_success/detection_success 3분리**, 격리→차단 판정
- ✅ `src/audit/hash_chain.py` — 해시 체인 + 변조 탐지, `--seed` 결정성
- ✅ `tests/` 12개 통과 (redact/determinism/hash/coevolution/scoring)
- ✅ 실행: `python -m src.main --seed 42 --rounds 12 [--scenario clean_start|degraded_start] [--mode realistic|exhaustive] [--red-stealth off|on|adaptive] [--defense on|off]`

### 5.2 다음 (우선순위)

1. **`reports/figures.py`(Must)** — `round_logs.jsonl`의 `world_observed_diff`·점수판으로 PNG 생성.
2. Codex 크로스체크 잔여: **#3** BLUE_RECOVERY K=2 윈도, **#6** campaign(누적) 모드 분리(현재는 라운드 독립 reset), **#8** `mid_incident` 시나리오.
3. 공진화 비교 실험(static vs coevolution) 집계 그래프.

> 로그 위치: 기본 `reports/run/round_logs.jsonl`(+`summary.json`). `--out` 으로 변경.

---

## 6. 새 노트북/새 세션에서 시작할 때

**새 노트북(깨끗한 기계):**
1. `gh` CLI 설치 + `gh auth login` (계정 `famouxsss24`)
2. `git clone https://github.com/k1changbin/DAH_Flawless DAH`
3. 그 `DAH` 폴더에서 Claude Code 시작
4. 이렇게 던지기(복붙): *"DAH 해커톤 이어서 할게. `docs/HANDOFF.md`랑 `docs/DAH2026_MASTER_PLANNING.md` 먼저 읽고 §5 다음 할 일부터 진행하자."*

**슬래시 커맨드(레포에 포함, clone하면 바로 사용):**
- `/크로스체크` — 심화 검증(Claude+Codex 2교차)
- `/레전드검증` — 레전드심화(Claude+Codex+Gemini 3교차, gemini 설치 필요)
- `/핸드오프` — 이 HANDOFF.md를 현재 상태로 최신화(세션 종료 전)

> 주의: 크로스체크는 폴더에 유효한 `.git`이 있어야 빨리 돎(clone 폴더면 OK). 없으면 codex가 상위 디렉터리를 스캔해 느려짐.

---

## 7. 진행 로그 (최신이 위로)

- 2026-07-01 — **MVP 코어 구현.** 사본 폴더 문제 규명(junction 풀림) 후 정본 `.git` 복구(init+origin+reset). 공격 3종 E2E·불변식·§9.3 채점·해시로그·Stealth Controller(공진화)·capabilities 구현, 테스트 12개 통과. Codex 크로스체크 1회 → high(#1 채점지표 분리, #2 격리 실효화)+확정결정(#4 capabilities, #5 trust_budget 소비, #7 로그 diff) 반영. 리뷰 원본 `docs/reviews/codex-*.md`. 슬래시 명령을 유저 전역 한글본(`/크로스체크`·`/레전드검증`·`/핸드오프`)으로 통합(프로젝트 중복 제거). 워크스페이스 공통 규칙 `광운대_정융 유명현/CLAUDE.md`(→`claude_rules.md` import) 추가 — 하위 프로젝트 자동 로드. 이 세션 작업은 **로컬 커밋만**(push 안 함). **다음: figures.py + 잔여(#3/#6/#8).**
- 2026-06-28 (2) — 노트북 교체. 재개 파일(HANDOFF·마스터플래닝·슬래시커맨드·crosscheck.ps1·.gitignore)을 GitHub 레포에 푸시. 구 노트북 폴더 junction 꼬임은 폐기. **다음: 새 노트북에서 clone 후 P1 코딩(`schemas.py`).**
- 2026-06-28 — 플래닝 v3 완성, 코덱스 2차 리뷰 반영(채점 수식·Red world 제거·시각화 2층 분리), README+다이어그램 GitHub 발행. 슬래시커맨드(/크로스체크·/핸드오프·/레전드검증) 생성.
