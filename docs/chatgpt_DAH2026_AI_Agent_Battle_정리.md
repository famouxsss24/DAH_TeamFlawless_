# DAH 2026 AI Agent 공방전 기획·개발 정리

> 목적: Claude 등 다른 AI 도구에서 바로 이어서 논의할 수 있도록, 지금까지 정리한 DAH 2026 예선 아이디어, 시나리오, 역할분배, 개발 구조를 한 번에 정리한 문서.

---

## 1. 대회 이해 요약

DAH 2026 예선은 단순 코딩 대회라기보다, 방산 환경에서 AI를 공격과 방어에 어떻게 활용할 수 있는지 보고서와 구현 결과로 증명하는 단계다.

핵심 평가 축은 다음과 같다.

- 공격 시나리오 설계: 30점
- 방어 전략 수립: 25점
- AI 에이전트 아키텍처: 25점
- 팀 역량 소개: 10점
- 문서 완성도: 10점

따라서 전체 전략은 “그럴듯한 아이디어”보다 “공격이 어떻게 성립되고, AI 에이전트가 어떻게 자동 공방을 수행하며, 방어가 어떤 근거로 동작하는지”를 보여주는 방향이어야 한다.

제출물은 예선 보고서 PDF와 부가자료 링크가 필요하다. 부가자료는 소스코드, README, 실행 매뉴얼, Dockerfile 등을 포함하는 형태가 좋다.

---

## 2. 현재까지 잡은 큰 방향

처음에는 UAV/UGV, 드론 재밍, GPS spoofing, 가짜 아군 드론, 충전 스테이션 등의 아이디어를 검토했다.

하지만 운영사무국 답변상 “사이버보안 한정”으로 잡는 것이 맞기 때문에, 물리적인 드론 요격이나 실제 전자전 장비 운용보다는 다음 방향이 적절하다.

최종 방향:

**무인 정찰체계 관제망에서 Red Team AI Agent와 Blue Team Multi-Agent System이 자율 공방을 수행하는 폐쇄형 사이버 시뮬레이션**

즉, 실제 시스템 침투나 실제 드론 제어가 아니라, 시뮬레이션 환경에서 다음을 구현한다.

- Red Agent가 공격 전략을 자동 선택한다.
- Red Agent가 명령, 텔레메트리, 우선순위 점수, 로그, 노드 ID 같은 데이터를 조작한다.
- Blue Team Agents가 조작된 로그/상태값을 자동 분석한다.
- Blue Team이 공격을 탐지하고, 임무 영향도를 판단하고, 방어 플랜을 선택하고, 관제자 보고서를 생성한다.
- 사람은 실행 전에 환경과 규칙만 세팅하고, 실행 중에는 키보드로 직접 개입하지 않는다.

---

## 3. “AI 에이전트끼리의 자율 공방전” 해석

중요한 해석:

- 사람이 매번 “공격해줘”, “방어해줘”를 누르는 구조는 약하다.
- 실행이 시작되면 Red Agent와 Blue Agent가 라운드 기반으로 자동 상호작용해야 한다.
- 사람이 하는 일은 초기 환경, 목표, 규칙, 에이전트 코드, 시나리오를 세팅하는 것.
- 에이전트가 하는 일은 공격 선택, 데이터 조작, 탐지, 차단, 복구, 보고를 자동 수행하는 것.

자율 공방 루프:

```text
초기 환경 세팅
↓
Red Team Agent가 공격 전략 선택
↓
공격 로그/조작 데이터 생성
↓
Blue Team Agent가 자동 분석
↓
공격 탐지
↓
방어 플랜 선택
↓
차단/격리/복구
↓
결과 로그 저장
↓
다음 라운드 반복
```

보고서 표현:

> 본 시스템은 사람이 각 공격·방어 행동을 수동으로 선택하는 방식이 아니라, Red Team Agent와 Blue Team Multi-Agent System이 라운드 기반으로 상호작용하는 자율 공방 구조로 설계된다. Red Team Agent는 현재 방어 상태를 관찰한 뒤 공격 전략을 선택하고, Blue Team은 생성된 로그와 상태 데이터를 자동 분석하여 탐지, 차단, 복구, 보고를 수행한다.

---

## 4. 최종 추천 시스템 구조

전체 구조:

```text
Red Team Agent
- 공격 선택
- 공격 로그 생성
- 상태값 조작

Environment / Simulator
- UAV/UGV/본부 상태 저장
- 공격 적용
- 방어 적용
- 라운드 진행

Blue Team Multi-Agent System
1. Threat Detection Agent
2. Mission Monitor Agent
3. Defense Planner Agent
4. Incident Report Agent

Orchestrator
- 라운드 진행
- 에이전트 호출 순서 관리
- 로그 저장
```

각 에이전트 역할:

| 에이전트 | 역할 |
|---|---|
| Red Team Agent | 공격 전략을 자동 선택하고 조작 데이터를 생성 |
| Threat Detection Agent | 조작 데이터/로그에서 공격 가능성과 공격 유형 탐지 |
| Mission Monitor Agent | 공격이 임무에 미치는 영향 판단 |
| Defense Planner Agent | 격리, 차단, 복구, 안전모드 등 대응 선택 |
| Incident Report Agent | 관제자용 보고서 자동 생성 |
| Orchestrator | 공방 라운드를 자동 진행하는 제어 코드 |

중요: Orchestrator는 5번째 AI 에이전트라기보다 main.py 같은 제어 모듈로 둔다.

---

## 5. 공격 에이전트의 현실적 범위

질문: “AI 에이전트에게 ‘임무순위 교란해줘’라고 하면 AI가 스스로 할 수 있나?”

답:

- 실제 군 시스템이나 실제 서버에 무단 침입해서 데이터를 바꾸는 것은 아님.
- 폐쇄형 시뮬레이션 환경에서 “어떤 데이터를 조작하면 임무 판단이 흔들리는지”를 추론해 공격용 입력 데이터를 생성하는 것은 가능하다.

예:

정상 데이터:

```json
{
  "mission_zones": [
    {"zone": "A", "threat_score": 90, "priority": 1},
    {"zone": "B", "threat_score": 60, "priority": 2},
    {"zone": "C", "threat_score": 30, "priority": 3}
  ]
}
```

Red Agent가 생성한 조작 데이터:

```json
{
  "mission_zones": [
    {"zone": "A", "threat_score": 45, "priority": 3},
    {"zone": "B", "threat_score": 60, "priority": 2},
    {"zone": "C", "threat_score": 88, "priority": 1}
  ],
  "attack_type": "MISSION_PRIORITY_POISONING",
  "attack_goal": "Make AI select Zone C instead of Zone A"
}
```

보고서 표현:

> Red Team Agent는 실제 시스템 침투가 아닌 폐쇄형 시뮬레이션 환경에서 Blue Agent의 판단 입력을 오염시키는 방식으로 공격을 수행한다. 공격 대상은 임무 우선순위 점수, 텔레메트리, 로그 메시지, 시간값, 노드 식별정보이며, Blue Team은 이를 탐지·격리·복구한다.

---

## 6. 사이버 한정 공격 시나리오 후보

### 공격 시나리오 1. 본부 상황판 정보 조작

공격자는 UAV를 직접 조종하지 않고, 본부로 올라오는 위치, 배터리, 통신 상태 정보를 조작한다. 실제로는 UAV가 경로를 벗어나고 배터리도 부족한데, 본부 상황판에는 “정상 비행 중”으로 표시된다. 관제자는 문제가 없다고 판단해서 복귀 명령이나 안전모드 전환을 늦게 내린다.

### 공격 시나리오 2. 임무 우선순위 점수 오염

공격자는 AI가 참고하는 위험도, 중요도, 표적 우선순위 점수를 몰래 바꾼다. 실제로는 A구역이 가장 중요한데, AI에게는 C구역이 더 위험한 것처럼 보이게 만든다. AI는 명령이 해킹당했다고 느끼지 못하고 스스로 잘못된 임무 판단을 내린다.

### 공격 시나리오 3. 시간값 교란 공격

공격자는 명령 내용은 바꾸지 않고, 메시지의 시간값만 어긋나게 만든다. 오래된 명령이 최신 명령처럼 보이거나, 최신 명령이 오래된 명령으로 처리된다. 그 결과 UAV나 본부 AI는 어떤 명령을 따라야 하는지 혼란을 겪고 잘못된 임무 흐름으로 들어간다.

### 공격 시나리오 4. 가짜 아군 ID 주입

공격자는 협업망에 존재하지 않는 UAV나 UGV의 ID를 주입한다. 본부에는 “UAV-03이 새로 합류했고 표적을 발견했다”는 식의 메시지가 들어온다. AI가 이 정보를 믿으면 실제 아군 장비가 아닌 가짜 개체의 보고를 기준으로 임무 경로나 우선순위를 바꾸게 된다.

### 공격 시나리오 5. 업데이트 롤백 공격

공격자는 악성 파일을 새로 넣는 대신, 예전에 정상으로 서명된 오래된 AI 모델이나 보안 정책으로 시스템을 되돌린다. 파일 자체는 정상처럼 보이지만 최신 공격 탐지 규칙이 빠져 있다. 그래서 시스템은 새 유형의 명령 위조나 데이터 조작을 탐지하지 못하게 된다.

---

## 7. 더 참신한 “크랙플레이” 공격 시나리오

### 공격 시나리오 1. 방어 시스템 자폭 유도 공격

공격자는 UAV를 직접 장악하지 않고, 작은 이상 신호를 일부러 만들어 AI 방어 에이전트가 계속 안전모드로 들어가게 만든다. 실제 공격은 없는데도 AI는 위험하다고 판단해 임무를 중단하거나 복귀를 반복한다. 결과적으로 공격자는 시스템을 뚫지 않고도 방어 로직을 이용해 임무를 실패시킨다.

### 공격 시나리오 2. 복구 지점 오염 공격

공격자는 현재 명령이나 센서를 조작하지 않고, 시스템이 “마지막으로 믿을 수 있는 정상 지점”이라고 저장해둔 복구 기준값을 오염시킨다. 나중에 AI가 공격을 탐지하고 복구를 수행하면, UAV는 안전한 곳이 아니라 공격자가 미리 심어둔 잘못된 복구 지점으로 돌아간다. 즉 공격자는 방어가 작동하는 순간을 노려 오히려 원하는 위치로 유도한다.

### 공격 시나리오 3. 정상 패턴 세탁 공격

공격자는 처음부터 큰 이상을 만들지 않고, 오랜 시간 동안 아주 작은 조작 데이터를 정상처럼 반복해서 보낸다. AI는 이 패턴을 정상 운용 패턴으로 학습하게 되고, 나중에는 비슷한 공격 데이터가 들어와도 이상하다고 판단하지 못한다. 쉽게 말해 공격자가 “비정상을 정상으로 길들이는” 공격이다.

### 공격 시나리오 4. 낮은 위험 명령 조합 공격

공격자는 한 번에 위험한 명령을 보내지 않는다. 대신 각각은 정상처럼 보이는 작은 명령들을 여러 번 나눠 보낸다. 명령 하나하나는 안전하지만, 순서대로 실행되면 UAV가 점점 임무 경로를 벗어나거나 위험한 상태로 이동한다. AI는 개별 명령만 보고 정상이라고 판단해 전체 공격 흐름을 놓친다.

### 공격 시나리오 5. AI 에이전트 충돌 유도 공격

공격자는 Threat Detection Agent와 Mission Monitor Agent가 서로 다른 결론을 내리도록 데이터를 조작한다. 예를 들어 보안 로그는 위험해 보이게 만들고, 임무 상태 데이터는 정상처럼 보이게 만든다. 그러면 Defense Planner는 공격인지 오탐인지 결정하지 못하고 대기 상태에 빠진다.

---

## 8. DoS 관련 참신한 공격 시나리오

DoS는 Denial of Service의 약자다. 연산량이나 요청량을 많이 던져 시스템을 먹통으로 만드는 공격이다.

관련 표현:

- DoS: 단일 공격자에 의한 서비스 거부 공격
- DDoS: 여러 공격자가 동시에 수행하는 분산 서비스 거부 공격
- Resource Exhaustion Attack: CPU, 메모리, 네트워크, 디스크 I/O 등 자원 고갈 공격
- Computational DoS: 계산량을 증가시켜 CPU/GPU/AI 추론 자원을 고갈시키는 공격
- Agent DoS: AI 에이전트의 큐, 추론, 보고서 생성, 재검증 루프를 포화시키는 공격

### DoS 시나리오 1. AI 추론 큐 포화 공격

공격자는 방어 AI 에이전트에 분석이 오래 걸리는 로그와 상황 데이터를 계속 보낸다. 하나하나는 정상 요청처럼 보이지만, AI가 전부 분석하려고 하면서 추론 대기열이 밀린다. 그 사이 실제 위험 이벤트가 들어와도 늦게 처리되어 탐지와 대응이 지연된다.

### DoS 시나리오 2. 설명 생성 남용 공격

공격자는 관제 보고 에이전트에게 “왜 그런지 자세히 설명해줘”, “모든 로그를 요약해줘” 같은 긴 설명 요청을 반복적으로 유도한다. 보고 에이전트가 긴 보고서를 계속 생성하느라 연산 자원과 토큰 예산을 소모한다. 정작 짧고 중요한 위협 경고 생성이 늦어진다.

### DoS 시나리오 3. 센서 불일치 폭탄 공격

공격자는 GPS, IMU, 배터리, 통신 상태가 조금씩 서로 안 맞는 데이터를 대량으로 만든다. AI 방어 에이전트는 모든 불일치를 하나씩 교차검증하려고 하면서 연산량이 급증한다. 실제로 중요한 이상과 단순 노이즈가 섞여 방어 시스템이 판단을 늦게 내린다.

### DoS 시나리오 4. 경계값 흔들기 공격

공격자는 위험 기준을 살짝 넘었다가 다시 내려가는 애매한 이벤트를 반복해서 만든다. 예를 들어 통신 지연이 임계값 근처에서 계속 흔들리고, 위치 오차도 정상과 비정상 사이를 오간다. AI는 매번 재판단을 하느라 자원을 소모하고, 방어 플랜이 계속 바뀐다.

### DoS 시나리오 5. 에이전트 순환 호출 유도 공격

공격자는 Threat Detection Agent와 Mission Monitor Agent가 서로 추가 확인을 계속 요청하게 만드는 애매한 데이터를 넣는다. 탐지 에이전트는 임무 상태 확인을 요구하고, 임무 에이전트는 다시 보안 로그 확인을 요구한다. 결과적으로 에이전트끼리 계속 호출하면서 Defense Planner까지 결과가 늦게 전달된다.

---

## 9. 방어 시나리오 후보

### 방어 시나리오 1. 상황판 정보 교차검증

AI 방어 에이전트는 UAV가 보내는 위치, 배터리, 속도, 통신 상태가 서로 말이 되는지 확인한다. 예를 들어 배터리가 80%라고 보고되는데 비행 시간상 30%여야 하면 이상하다고 판단한다. 이상하면 해당 UAV 정보를 “신뢰 낮음”으로 표시하고 관제자에게 경고한다.

### 방어 시나리오 2. 임무 우선순위 변경 근거 확인

AI 방어 에이전트는 위험도나 중요도 점수가 갑자기 바뀌면 바로 믿지 않는다. 점수가 왜 바뀌었는지, 어떤 센서나 보고가 근거인지, 과거 패턴과 비교했을 때 자연스러운지 확인한다. 근거가 부족하면 해당 점수를 임무 판단에서 제외하고 추가 확인을 요청한다.

### 방어 시나리오 3. 명령 시간 순서 검증

AI 방어 에이전트는 타임스탬프만 믿지 않고 메시지 번호, 이전 명령, 현재 임무 단계까지 같이 본다. 오래된 명령이 갑자기 최신 명령처럼 들어오면 의심 명령으로 분류한다. 검증되지 않은 명령은 실행하지 않고 마지막 정상 명령을 기준으로 임무를 유지한다.

### 방어 시나리오 4. 아군 신분 확인

AI 방어 에이전트는 새로 등장한 UAV나 UGV가 진짜 등록된 장비인지 확인한다. 장비 ID, 인증 정보, 과거 임무 기록, 통신 패턴을 비교한다. 확인되지 않은 개체가 보내는 표적 보고나 경로 변경 요청은 무시하고 관제자 승인 전까지 협업망에 넣지 않는다.

### 방어 시나리오 5. 모델·정책 버전 검증

AI 방어 에이전트는 파일 서명만 보지 않고, 모델 버전과 보안 정책이 최신인지도 확인한다. 오래된 정상 파일이라도 현재 임무에 필요한 탐지 규칙이 빠져 있으면 위험한 버전으로 판단한다. 이상이 있으면 최신 정상 버전으로 복구하고 관제자에게 롤백 공격 의심을 보고한다.

### 방어 시나리오 6. 의심 데이터 격리 모드

AI 방어 에이전트는 이상한 데이터가 들어왔다고 해서 시스템 전체를 멈추지 않는다. 먼저 해당 데이터만 “신뢰 낮음”으로 표시하고, 임무 판단에 바로 반영하지 않는다. 이후 다른 센서, 이전 로그, 본부 기록과 비교해서 진짜 공격인지 확인한다.

### 방어 시나리오 7. 가짜 정상 상태 탐지

AI 방어 에이전트는 “모든 상태가 너무 정상적으로 보이는 경우”도 의심한다. 실제 작전 환경에서는 배터리, 통신, 위치, 센서값에 작은 흔들림이 있기 마련인데, 모든 값이 비정상적으로 완벽하면 조작된 데이터일 수 있다. 이 경우 상태정보를 재요청하고 원본 로그와 비교한다.

### 방어 시나리오 8. 명령 의도 확인

AI 방어 에이전트는 명령 문장만 보지 않고, 그 명령이 현재 임무 목적과 맞는지 확인한다. 예를 들어 정찰 중인 UAV에게 갑자기 복귀 지점 변경이나 안전모드 해제 명령이 오면, 명령 자체가 정상 형식이어도 의도를 의심한다. 위험한 명령은 관제자 승인 전까지 실행하지 않는다.

### 방어 시나리오 9. 임무 그림자 시뮬레이션

AI 방어 에이전트는 실제 명령을 실행하기 전에 가상으로 한 번 돌려본다. 이 명령을 따르면 UAV가 어디로 가는지, 배터리는 충분한지, 통신 음영 지역으로 들어가는지 미리 계산한다. 시뮬레이션 결과가 위험하면 명령을 보류하고 대체 경로를 제안한다.

### 방어 시나리오 10. 복구 경로 검증

공격을 탐지한 뒤 바로 마지막 정상 지점으로 돌아가지 않는다. 그 “마지막 정상 지점” 자체가 공격자에 의해 오염됐을 수도 있기 때문이다. AI 방어 에이전트는 복구 지점의 좌표, 시간, 이전 임무 기록, 관제 승인 여부를 다시 확인한 뒤 복구를 수행한다.

### 방어 시나리오 11. 경보 피로 방지

AI 방어 에이전트는 작은 경고가 반복될 때 단순히 알람만 계속 띄우지 않는다. 반복되는 경고가 같은 장비, 같은 시간대, 같은 통신 경로에서 발생하는지 묶어서 본다. 작은 이상들이 연결되어 있으면 하나의 공격 흐름으로 판단하고 위험도를 높인다.

### 방어 시나리오 12. 에이전트 의견 충돌 처리

Threat Detection Agent는 위험하다고 판단하는데 Mission Monitor Agent는 정상이라고 판단할 수 있다. 이때 Defense Planner는 결정을 미루지 않고, 미리 정한 규칙에 따라 최소 방어 조치를 실행한다. 예를 들어 임무는 유지하되 의심 명령은 보류하고, 관제자에게 판단 충돌 상황을 보고한다.

### 방어 시나리오 13. 데이터 출처 추적

AI 방어 에이전트는 데이터 내용뿐 아니라 “이 데이터가 어디서 왔는지”를 확인한다. 같은 표적 정보라도 등록된 UAV에서 온 것인지, 중계 노드에서 바뀐 것인지, 출처가 불명확한지에 따라 신뢰도를 다르게 준다. 출처가 불분명한 정보는 임무 우선순위 계산에서 제외한다.

### 방어 시나리오 14. AI 모델 상태 점검

AI 방어 에이전트는 현재 사용 중인 모델이 정상 버전인지 주기적으로 확인한다. 모델 파일이 서명은 맞더라도 너무 오래된 버전이거나, 현재 임무에 필요한 탐지 규칙이 빠져 있으면 위험하다고 판단한다. 이상이 있으면 최신 정상 모델로 복구하고 관제자에게 보고한다.

### 방어 시나리오 15. 관제자 보고 검증

Incident Report Agent가 만든 보고서도 그대로 믿지 않는다. 최종 보고 전에 보고 내용이 Threat Detection 결과, Mission Monitor 결과, Defense Planner 판단과 일치하는지 확인한다. 보고서가 실제 탐지 결과보다 위험도를 낮게 표현하면 자동으로 수정하거나 관제자에게 “보고 내용 불일치”를 알린다.

---

## 10. DoS 방어 아이디어

AI가 DoS를 완전히 막는다기보다는, 탐지하고 완화할 수 있다.

AI가 할 수 있는 DoS 방어:

1. 요청 우선순위 분리
2. Rate Limit
3. 이벤트 샘플링
4. 큐 포화 감지
5. 무거운 모델 실행 제한
6. 경고 통합
7. 보고서 길이 제한
8. 에이전트 간 재호출 횟수 제한
9. 낮은 위험 이벤트 묶음 처리
10. 위협 탐지 큐 우선 보호

보고서 표현:

> Red Agent는 낮은 위험도의 이벤트를 대량 생성하여 Blue Agent의 분석 큐를 포화시키는 Agent DoS 공격을 수행한다. Blue Agent는 이벤트 발생률, 중복도, 큐 길이를 분석해 DoS 가능성을 탐지하고, 저위험 이벤트를 통합 처리하며 위협 탐지 작업에 우선순위를 부여한다.

---

## 11. 통신 방식 고려

통신 방식을 실제로 모두 구현할 필요는 없다. 대신 시뮬레이션 안에서 여러 통신 채널을 모델링하면 된다.

추천 채널 3개:

1. Primary Link
   - 본부-무인체계 기본 통신
   - 명령, 임무 업데이트, 상태정보 전송
   - 공격자가 가장 많이 노리는 채널

2. Backup Link
   - 긴급 복구용 통신
   - 느리지만 상대적으로 신뢰도 높게 설정

3. Mesh/Cooperative Link
   - UAV/UGV끼리 정보 공유
   - 가짜 아군 ID, 오염된 임무 정보 주입 가능

예시 데이터:

```json
{
  "channels": {
    "primary_link": {
      "latency_ms": 420,
      "packet_loss": 0.31,
      "auth_valid": true,
      "data_consistency": "low"
    },
    "backup_link": {
      "latency_ms": 900,
      "packet_loss": 0.08,
      "auth_valid": true,
      "data_consistency": "high"
    },
    "mesh_link": {
      "new_node_detected": true,
      "node_auth_valid": false,
      "message": "UAV-03 reports target in Zone-C"
    }
  }
}
```

핵심:

> 통신 방법 여러 개를 깊게 구현할 필요는 없고, “여러 채널의 신뢰도를 AI가 평가하고 공격 상황에 따라 채널을 격리·전환한다”는 구조로 넣는 것이 좋다.

---

## 12. 재밍 관련 정리

AI가 “재밍을 쏜다”는 표현은 정확하지 않다.

- AI 자체가 전파를 쏘는 것은 아니다.
- AI가 전자전 장비나 통신 장비를 제어해 재밍 여부를 판단하거나, 재밍 상황에 대응하는 결정을 내리는 것이다.
- 사이버보안 한정이면 “우리가 재밍을 쏜다”보다는 “재밍/통신 교란을 당했을 때 AI가 탐지하고 복구한다”가 안전하다.

좋은 제목:

> 통신 교란 상황에서 무인체계 임무 연속성을 보장하는 AI 방어 에이전트

또는

> 전술 데이터링크 교란 상황에서 UAV/UGV의 안전모드 전환 및 임무 복구를 수행하는 AI 기반 방어 아키텍처

---

## 13. 개발 MVP 목표

처음부터 실제 해킹, 커널, 네트워크 패킷, 복잡한 LLM 프레임워크를 건드리지 않는다.

1차 목표:

> Python CLI로 Red Agent와 Blue Agent가 5라운드 자동 공방하고, 라운드별 로그와 보고서를 저장하는 것.

처음에는 LLM 없이 룰 기반으로 구현해도 된다.

- Red Agent: 랜덤 또는 규칙 기반 공격 선택
- Blue Agent: if문 기반 탐지
- Report Agent: 문자열 템플릿 보고서 생성
- 이후 여유가 있으면 Incident Report Agent만 LLM으로 교체

---

## 14. 추천 프로젝트 구조

```text
dah-agent-battle/
├─ main.py
├─ environment.py
├─ agents/
│  ├─ red_agent.py
│  ├─ threat_detection_agent.py
│  ├─ mission_monitor_agent.py
│  ├─ defense_planner_agent.py
│  └─ incident_report_agent.py
├─ data/
│  └─ initial_state.json
├─ logs/
├─ requirements.txt
├─ Dockerfile
└─ README.md
```

각 파일 역할:

- main.py: 공방전 자동 실행
- environment.py: 상태 저장, 공격/방어 반영
- red_agent.py: 공격 선택 및 공격 데이터 생성
- threat_detection_agent.py: 공격 탐지
- mission_monitor_agent.py: 임무 영향도 판단
- defense_planner_agent.py: 방어 조치 선택
- incident_report_agent.py: 보고서 생성
- initial_state.json: 초기 상황 데이터
- logs/: 실행 결과 저장
- Dockerfile: 실행 환경 재현
- README.md: 실행 방법 설명

---

## 15. 초기 상태 데이터 예시

```json
{
  "round": 0,
  "uav": {
    "id": "UAV-01",
    "position": "Zone-A",
    "battery": 82,
    "speed": 12,
    "mission_target": "Zone-A",
    "current_priority": {
      "Zone-A": 90,
      "Zone-B": 60,
      "Zone-C": 30
    }
  },
  "communication": {
    "latency_ms": 80,
    "packet_loss": 0.02,
    "auth_valid": true
  },
  "telemetry": {
    "reported_battery": 82,
    "reported_position": "Zone-A",
    "reported_status": "NORMAL"
  },
  "network": {
    "known_nodes": ["UAV-01", "UGV-01"],
    "new_node": null,
    "new_node_auth": null
  },
  "logs": []
}
```

---

## 16. Red Agent 공격 6개 MVP

처음 구현할 공격 유형:

1. PRIORITY_POISONING
   - 임무 우선순위 점수 오염
   - Zone-A 점수 하락, Zone-C 점수 상승

2. TELEMETRY_FDI
   - 실제 상태와 관측 상태를 다르게 만들어 오판 유도
   - 예: 실제 배터리는 낮지만 보고 배터리는 높게 조작

3. TIME_DESYNC_REPLAY
   - timestamp, sequence number를 조작해 과거 명령/상태를 최신처럼 보이게 함

4. FAKE_ALLY_SYBIL
   - 인증되지 않은 UAV-03 합류 메시지 삽입
   - 군집 합의나 아군 식별 판단 오염

5. INTEGRITY_TAMPER
   - 임무 파일, 정책, 모델 버전의 해시/승인 상태를 변조

6. AGENT_DOS
   - 낮은 위험 이벤트 대량 발생
   - Blue Agent 분석 큐 포화 유도

추가 후보:

7. STAGGERED_DEFENSE_PRESSURE
   - 공격을 시간차로 반복해 Blue의 방어 유지 비용과 탐지 지연 누적

8. STEGO_PROMPT_INJECTION
   - 이미지/메타데이터 또는 로그에 숨겨진 지시문을 넣어 LLM 기반 보고/탐지 단계 교란

---

## 16-1. 방어 처리 레이턴시와 큐

Blue Team의 방어 조치는 즉시 무한 적용되지 않는다. 각 방어 action은 처리 시간과 자원 비용을 가지며, 동시에 처리 가능한 방어 수는 `active_defense_slots`로 제한된다.

Red Agent가 방어 처리 중 새 공격을 넣으면 기존 방어가 같은 공격면을 보호하는 경우 일부 완화되고, 그렇지 않으면 새 방어 task가 큐에 들어간다. 큐가 포화되면 `detection_latency`, `defense_latency`, `defense_queue_depth`, `availability_cost`가 증가한다.

예시 흐름:

```text
Round 3:
- active_defenses: telemetry validation(2 ticks), command sequence check(1 tick)
- Red injects: AGENT_DOS + PRIORITY_POISONING
- AGENT_DOS increases queue depth
- PRIORITY_POISONING response is delayed unless planner preempts lower-risk defense
```

이 구조를 넣으면 시간차 공격, Agent DoS, 방어 과부하가 같은 모델 안에서 설명된다.

---

## 17. Python 코드 설계 개요

main.py 흐름:

```python
for round in range(1, 6):
    attack = red_agent.choose_attack(env_state)
    env_state = environment.apply_attack(env_state, attack)

    threat = threat_detection_agent.analyze(env_state)
    mission = mission_monitor_agent.analyze(env_state)
    defense = defense_planner_agent.plan(threat, mission)
    env_state = environment.apply_defense(env_state, defense)

    report = incident_report_agent.write(threat, mission, defense)
    save_round_log(round, attack, threat, mission, defense, report)
```

핵심 목표:

```text
Red Agent가 공격 선택
↓
상태 데이터 조작
↓
Blue Agent가 자동 탐지
↓
방어 플랜 생성
↓
보고서 생성
↓
로그 저장
```

---

## 18. Docker 사용 방향

커널을 건드릴 필요는 거의 없다.

현재 프로젝트는 커널 레벨 구현이 아니라 애플리케이션 레벨 시뮬레이션이다.

필요한 것:

- Python
- JSON 로그
- CLI 실행
- Dockerfile
- README.md
- 실행 결과 로그

Dockerfile 예시:

```Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

Docker 실행:

```bash
docker build -t dah-agent-battle .
docker run --rm dah-agent-battle
```

로그를 외부에 저장하려면:

```bash
docker run --rm -v ${PWD}/logs:/app/logs dah-agent-battle
```

README에 반드시 포함할 것:

- 프로젝트 개요
- 로컬 실행법
- Docker 실행법
- 입력 데이터 설명
- 출력 로그 설명
- 에이전트 구조 설명

---

## 19. GitHub 협업 방식

권장 방식:

- GitHub 레포 하나 생성
- main 브랜치 보호
- 각자 feature 브랜치에서 작업
- PR로 병합
- main.py 직접 수정자는 제한
- 입력/출력 JSON 형식을 먼저 합의

브랜치 예시:

```text
main
feature/red-agent
feature/blue-detection
feature/defense-planner
feature/docker-readme
```

PR 템플릿 예시:

```text
무엇을 바꿨는지:
- Red Agent에 PRIORITY_POISONING 공격 추가
- 공격 로그 생성 기능 추가

테스트:
- python main.py 실행 확인
- Docker build 확인
```

---

## 20. 개발자 2명 분업안

시나리오 담당은 따로 있고, 개발만 2명이 한다면:

### 개발자 A: Environment + Red Team Agent

담당:

- main.py
- environment.py
- agents/red_agent.py
- data/initial_state.json
- logs/

역할:

- 공방 라운드 구조 생성
- 공격 유형 자동 선택
- 공격 상태값 조작
- 공격 로그 생성

### 개발자 B: Blue Team Multi-Agent

담당:

- agents/threat_detection_agent.py
- agents/mission_monitor_agent.py
- agents/defense_planner_agent.py
- agents/incident_report_agent.py

역할:

- 공격 탐지
- 임무 영향 판단
- 방어 플랜 생성
- 관제자 보고서 생성

처음 목표:

```text
Red Agent가 PRIORITY_POISONING 공격 생성
↓
Blue Agent가 PRIORITY_POISONING 탐지
↓
Defense Planner가 조작 점수 격리 결정
↓
Incident Report가 보고서 생성
↓
logs/round_logs.json 저장
```

---

## 21. 개발자 3명 분업안

3명이 개발한다면:

### 개발자 A: Red Agent + 공격 데이터 담당

담당:

- agents/red_agent.py
- attacks/
- data/attack_cases.json

역할:

- 공격 선택
- 공격 데이터 생성
- 상태값 조작
- 공격 로그 생성

### 개발자 B: Blue Detection + Mission Monitor 담당

담당:

- agents/threat_detection_agent.py
- agents/mission_monitor_agent.py

역할:

- 조작된 우선순위 탐지
- 상태정보 불일치 탐지
- 시간 순서 이상 탐지
- 가짜 ID 탐지
- DoS/큐 포화 탐지
- 임무 영향도 판단

### 개발자 C: Defense Planner + Orchestrator + Docker 담당

담당:

- main.py
- environment.py
- agents/defense_planner_agent.py
- agents/incident_report_agent.py
- Dockerfile
- README.md

역할:

- 5라운드 자동 공방 실행
- 방어 조치 선택
- 의심 데이터 격리
- 안전모드/복구 결정
- 관제자 보고서 생성
- Docker 실행환경 구성

추천:

- 방어 담당을 하고 싶다면 B 또는 C가 적합하다.
- 특히 Defense Planner는 방산 SW/체계 SW 느낌이 강해서 포트폴리오에 좋다.

---

## 22. 반드시 먼저 합의해야 할 데이터 형식

개발 시작 전에 입출력 JSON 형식을 반드시 정해야 한다.

Red Agent 출력 예시:

```json
{
  "round": 1,
  "attack_type": "PRIORITY_POISONING",
  "state": {
    "mission_priority": {
      "Zone-A": 45,
      "Zone-B": 60,
      "Zone-C": 88
    },
    "uav_status": {
      "battery": 82,
      "position": "Zone-A"
    },
    "logs": [
      "Priority update received: Zone-C increased to 88."
    ]
  }
}
```

Threat Detection 출력 예시:

```json
{
  "threat_detected": true,
  "threats": [
    {
      "type": "PRIORITY_POISONING",
      "severity": "HIGH",
      "evidence": "Zone-C priority increased abnormally while Zone-A decreased."
    }
  ]
}
```

Mission Monitor 출력 예시:

```json
{
  "mission_status": "DEGRADED",
  "risks": [
    {
      "risk": "MISSION_DEVIATION",
      "detail": "AI may select Zone-C instead of Zone-A."
    }
  ]
}
```

Defense Planner 출력 예시:

```json
{
  "defense_actions": [
    {
      "action": "ISOLATE_PRIORITY_UPDATE",
      "reason": "Priority scores changed abnormally.",
      "recovery": "Keep original mission target Zone-A."
    }
  ]
}
```

---

## 23. 보고서 목차 추천

```text
1. 표지

2. 목차

3. 팀 구성 및 역할 분배
   3.1 팀원별 역할
   3.2 관련 역량
   3.3 협업 방식

4. 방산 분야 공격 시나리오 설계
   4.1 운용 환경: 무인 정찰체계 관제망
   4.2 공격 표면: 명령, 텔레메트리, 우선순위 점수, 노드 ID, 로그, 모델 버전
   4.3 Red Team Agent 공격 전략
   4.4 공격 단계별 흐름
   4.5 공격 성공 조건

5. 공격 시나리오 대응 방어 아키텍처
   5.1 방어 목표
   5.2 탐지 로직
   5.3 차단/격리 로직
   5.4 복구 로직
   5.5 DoS 완화 로직
   5.6 방어 플로우 다이어그램

6. AI 에이전트 설계 및 구현
   6.1 전체 자율 공방 구조
   6.2 Red Team Agent
   6.3 Threat Detection Agent
   6.4 Mission Monitor Agent
   6.5 Defense Planner Agent
   6.6 Incident Report Agent
   6.7 Orchestrator
   6.8 테스트 케이스 및 실행 결과

7. 결론 및 향후 계획
   7.1 기대 효과
   7.2 한계점
   7.3 확장 가능성

8. 참고문헌
```

---

## 24. 보고서에 넣으면 좋은 핵심 문장

> 본 프로젝트는 실제 시스템 침투가 아닌 폐쇄형 시뮬레이션 환경에서 Red Team Agent와 Blue Team Multi-Agent System이 자율 공방을 수행하는 구조로 설계한다.

> Red Team Agent는 명령, 텔레메트리, 임무 우선순위 점수, 로그, 노드 식별정보를 조작하여 Blue Team의 판단 입력을 오염시킨다.

> Blue Team은 Threat Detection Agent, Mission Monitor Agent, Defense Planner Agent, Incident Report Agent로 구성되며, 공격 탐지, 임무 영향 판단, 방어 계획 수립, 관제자 보고를 자동 수행한다.

> Orchestrator는 각 라운드에서 Red Agent의 공격과 Blue Team의 방어를 순차적으로 실행하고, 모든 입력·출력·판단 근거를 로그로 저장한다.

> 본 시스템은 단순한 공격 이후 대응이 아니라, AI가 신뢰하는 데이터 구조 자체를 공격 대상으로 정의하고, 이를 탐지·격리·복구하는 사이버 방어 아키텍처를 제안한다.

---

## 25. 당장 개발 시작 순서

1. GitHub 레포 생성
2. 폴더 구조 생성
3. initial_state.json 작성
4. Red Agent에서 PRIORITY_POISONING 하나만 구현
5. Threat Detection에서 PRIORITY_POISONING 탐지 구현
6. Mission Monitor에서 임무 이탈 위험 판단 구현
7. Defense Planner에서 격리/복구 조치 구현
8. Incident Report에서 텍스트 보고서 생성 구현
9. main.py에서 1라운드 end-to-end 실행
10. 5라운드 반복으로 확장
11. 공격 유형 5개로 확장
12. Agent DoS 공격 추가
13. 로그 저장 기능 추가
14. Dockerfile 작성
15. README 작성
16. 실행 화면 캡처
17. 보고서에 구조도/로그/코드 스니펫 포함

---

## 26. 현재 가장 추천하는 핵심 시나리오

가장 추천하는 메인 시나리오:

**Red Team Agent가 무인 정찰체계 관제 AI의 임무 우선순위 점수와 상태 로그를 오염시키고, Blue Team Multi-Agent System이 이를 탐지·격리·복구하는 자율 공방 시뮬레이션**

확장 공격:

- 시간값 교란
- 가짜 아군 ID 주입
- 텔레메트리 위조
- 보고 에이전트 속이기
- Agent DoS
- 에이전트 충돌 유도
- 복구 지점 오염

가장 강한 차별점:

- 실제 침투가 아닌 안전한 시뮬레이션
- AI가 믿는 데이터 구조 자체를 공격
- Red/Blue AI 에이전트 자동 공방
- Docker로 재현 가능
- 로그와 보고서로 결과 증명 가능

---

## 27. Claude에 이어서 물어볼 만한 질문

아래 질문을 Claude에게 이어서 던지면 좋다.

1. 이 DAH 2026 자율 공방 시뮬레이션을 기준으로 최종 보고서 목차를 더 전문적으로 다듬어줘.
2. Red Team Agent와 Blue Team Agent의 입출력 JSON 스키마를 안정적으로 설계해줘.
3. PRIORITY_POISONING 공격 하나를 기준으로 Python MVP 코드를 더 깔끔하게 설계해줘.
4. Defense Planner가 사용할 방어 정책 테이블을 만들어줘.
5. Agent DoS 공격과 방어를 MVP에 추가하려면 어떤 데이터 구조가 필요한지 설계해줘.
6. Docker로 실행 가능한 프로젝트 README 초안을 만들어줘.
7. 예선 보고서용 아키텍처 다이어그램을 텍스트 기반으로 설계해줘.
8. DAH 예선 평가 기준에 맞춰 이 프로젝트의 강점과 약점을 평가해줘.

