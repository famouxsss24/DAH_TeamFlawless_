# DAH 2026 팀 리서치 디제스트 (노션 핸드오프 정리)

> 출처: 팀 노션 페이지(팀원 4명 브레인스토밍 + 도메인 리서치).
> 용도: 예선 보고서 §4(공격 시나리오·30점)·§5(방어·25점)의 원천 자료 + 에이전트 설계 입력.
> 정리: Claude Opus 4.8. 원문 의도 보존하되 중복 제거·구조화.
> ⚠️ 출처 표기: MDPI 등 인용은 보고서에서 정식 각주로 다시 정리할 것(⑤ 문서완성도).

---

## A. 방산 도메인 기반 (UAV 신호·통신 체계)

### A-1. UAV 기본 신호 수신체계 (5계통)
1. **지휘·통제(C2)/텔레메트리** — 명령·직접제어(C2) + 기체 상태/수집정보 공유(텔레메트리). **최우선 보호 대상**(비행을 직접 바꿈).
2. **임무 탑재체 데이터** — 고대역폭 링크로 표적/감시·정찰 영상 전달.
3. **항법·시각(PNT/GNSS)** — GNSS=위성항법(GPS/Galileo/GLONASS/BeiDou), PNT=항법 전반.
4. **항공교통·협력 데이터** — 인근 아군과 위치/인지정보 교환.
5. **전자전용 RF 수신** — 전파 송수신 기반.

### A-2. 송수신 구조 (발신지별)
- **직접 가시선(LOS)**: 근거리 직접 전파, 전술정찰 유리 (발신지: 인근)
- **중계 링크**: 중계기/중계드론/기지국, 작전반경 ~500km (발신지: 산발)
- **위성통신(BLOS/SATCOM)**: 위성 경유, ~1,200km (발신지: 하늘)
- 군 체계는 **C2와 임무데이터를 분리**(영상 포기해도 기체 탈취 방지 우선), 항법은 **다중링크 이중화**.

### A-3. RF 전단 처리 절차
안테나 → 대역통과 필터 → 저잡음증폭기(LNA) → 자동이득제어(AGC) → 주파수 변환 → ADC → 모뎀/SDR(복조·오류정정·패킷해석). 군용은 여기에 **인증·암호화·무결성·재전송제어·링크품질측정** 결합. C2는 임무영상보다 우선순위 높음.

### A-4. MDPI 논문 기반 공격 3분류 (electronics 15/2/317)
- **C2 공격** — 명령·제어 링크 직접 위협
- **능동 RF/센서 공격** — 전파 송신으로 대놓고 교란
- **수동 RF/센서 공격** — 도청·은닉 교란

### A-5. C2 보호 방식 ↔ 위협 (방어 §5 직접 인용표)
| 보호 방식 | 의미 | 막는 위협 |
|---|---|---|
| 상호 인증 | 정식 장비 상호 확인 | 가짜 조종기/위장장비 |
| 암호화 | 내용 비공개 | 도청 |
| 무결성 검증 | 전송 중 변조 확인 | 명령 변조 |
| 시퀀스·시간값 | 기수신 명령 거부 | 재전송 공격 |
| 키 관리 | 키 저장·교체·폐기 | 키 유출 |
| 다중링크·자동귀환 | 링크 두절 시 통제 유지 | 재밍·통신두절 |

| 위협 | 결과 | 대표 방어 |
|---|---|---|
| 재밍 | 수신 불가 | 다중링크·주파수 다양화·자동귀환 |
| 스푸핑/위장 | 가짜 통제소/데이터 | 상호인증·무결성 |
| 재전송 | 과거 명령 반복 | 시퀀스·시간·세션키 |
| 중간자 변조 | 내용 탈취·변경 | 종단간 암호화·인증서 |
| 키 탈취 | 정상장비 위장 | 보안모듈·키순환·폐기 |
| 지상통제소 침해 | 정상권한 악성명령 | 계정통제·망분리·서명업데이트 |
| 트래픽 분석 | 운용패턴 노출 | 송신패턴 관리 |

---

## B. 공격 라이브러리 (분류 + 실제사례)

### B-1. 주요 C2 공격
| 공격 | 한줄 요약 | 실제/연구 사례 |
|---|---|---|
| De-authentication | Wi-Fi 연결해제 신호 반복 → 링크 차단, 약한 재인증 시 탈취 발판 | 2013 Parrot A.R. Drone Wi-Fi DoS |
| 비밀번호 공격 | GCS 계정/관제프로그램 로그인 탈취 → 정상운영자 위장 | MDPI: GCS 침해 시 제어권 위험 |
| 사회공학 | 가짜 업데이트/USB/피싱으로 운영자 속임 | 미 육군 UAV 지상통제 USB 악성코드 |
| **FDI(허위데이터주입)** | 명령/상태정보에 거짓 주입(양방향) | BLOS 환경서 위험↑ (MDPI) |
| 펌웨어 변조 | 비행제어기/센서 저수준 SW 변조 | 서명검증·SecureBoot 우회 위험(PX4) |
| 악성코드 감염 | GCS/정비노트북/영상장비 감염 | 드론 자체보단 지상 인프라 표적 |
| Flooding | 패킷/요청 폭주로 자원 고갈 | 대역폭·메모리·SW 안정성 위협 |

### B-2. 주요 능동 RF 공격 (가용성 vs 무결성/신뢰성)
| 공격 | 핵심 | 분류 | 대표 사례 |
|---|---|---|---|
| 재밍 | 신호 위에 잡음 덮음(못 듣게) | 가용성 | RQ-170('11, 주장)·Crazyflie('24 실험) |
| 스푸핑 | 가짜 신호를 진짜로 믿게 | 무결성 | 2012 텍사스大 DHS GPS 스푸핑 실험 |
| 리플레이 | 과거 정상 데이터 재사용 | 무결성 | DJI Aeroscope Remote ID 재전송('23) |
| MitM | 중간 개입·내용 변조 | 무결성 | 트벤테大 전문드론 MitM('16)·멜버른 공항 가짜관제('16) |
| 블랙홀 | 중계패킷 전부 폐기 | 가용성 | FANET 통제실험 위주 |
| 그레이홀 | 중계패킷 일부만 선택 폐기(은밀) | 가용성 | FANET 연구·시뮬레이션 |

> 방어 관점: **재밍·블랙홀=가용성(Availability)**, **스푸핑·리플레이·MitM=무결성(Integrity)·신뢰성(Authenticity)**.

### B-3. 체계적 공격 시나리오 분류 (9 카테고리) — 보고서 §4 본체
1. **통신·네트워크**: Jamming / 지휘권 탈취 / MitM·데이터변조 / 전술망 과부하
2. **센서·항법 인지**: GPS 스푸핑 / 센서 실명·마비 / 환영 주입 / 센서 간 불일치 유도
3. **AI 모델·판단 로직**: 적대적 패치 / 타겟 분류오류 유도 / 모델 오염·백도어 / AI 판단기준(threshold·label) 조작
4. **임무 제어·안전 정책**: 경로점 변조 / 지오펜스·금지구역 변조 / 교전규칙·승인절차 우회
5. **군집·협업**: Sybil(가짜노드) / Byzantine(거짓보고 노드) / 리더 선출 조작
6. **시스템·펌웨어·온보드**: 펌웨어 강제 롤백 / 악성 업데이트 / 런타임 변조·로그 삭제
7. **하드웨어·전력·자원**: 연산자원 고갈 / 배터리 소모 유도 / 물리 탈취·내부정보 유출
8. **지상국·클라우드·공급망**: 지상국 침해 / AI 모델배포 변조 / API키·클라우드 권한 유출
9. **복구·포렌식 방해**: 로그 삭제 / 타임스탬프 조작

각 시나리오 공통 양식: 내용 → 공격상황 → 공격흐름(5단계) → 피해결과. (원문 보존, 보고서에 표/그림화)

---

## C. 핵심 메커니즘: 상황 인지 → 공격 표면 선택 (우리 차별점)

> 공격자 AI는 무작위가 아니라 **현재 상황을 태그로 인지한 뒤, 그 상황에서 가장 효과적인 공격 표면을 선택**한다. 이것이 ③ AI 에이전트 아키텍처의 혁신 포인트.

### C-1. 파이프라인
```
[관측 데이터] 전파패턴·송신량·링크상태·플랫폼이동·임무단계·군집구조
   ↓ 분석
[상황 태그] 정찰중 / 영상링크 활성 / C2 중요 / GNSS 의존 / 군집 합의중 / 귀환중
   ↓ 판단
[공격 표면 선택] 통신 / 위치기만 / 영상변조 / AI오분류 / 임무파일변조 / 군집합의교란
   ↓ 출력
[공격 시나리오] "이 상황에선 GPS 기만보다 영상 무결성 공격이 효과적"
```
예: `RECON_APPROACH + VIDEO_LINK_ACTIVE + GNSS_PRIMARY` → 운영자 영상 집중 + GPS 의존 판단 → **항법 기만** 선택.

### C-2. 상황 태그 (Red Agent 입력)
`PRE_DEPLOY · C2_SESSION_START · TRANSIT_TO_AREA · RECON_APPROACH · VIDEO_LINK_ACTIVE · C2_DEGRADED · GNSS_PRIMARY · GNSS_INCONSISTENCY · LOW_ALTITUDE_AVOIDANCE · TARGET_CONFIRMATION · AI_JUDGMENT_UNSTABLE · REPLAN_PENDING · SWARM_CONSENSUS · UGV_RELAY_ACTIVE · RESOURCE_PRESSURE · LOST_LINK_MODE · RETURN_AND_LANDING · FORENSIC_RISK`

### C-3. 추상화된 데이터 항목표 (시뮬레이터 상태 스키마의 근간)
> 팀 결론: "본선 인터페이스는 미공개 → 예선에선 **사용할 데이터 종류를 추상화**해서 정의한다."

통신/항법/센서/AI/군집/자원/무결성 필드 (대표):
- 통신: `packet_loss, latency_ms, retransmission_count, link_status, request_rate, message_queue_depth`
- 항법: `gps_x, gps_y, imu_dx, imu_dy, altitude, speed, navigation_mode`
- 센서/AI: `camera_class, camera_confidence, class_change_rate, ood_score, track_id, lidar_distance`
- 명령 인증: `command_id, command_type, command_source, source_role, signature_valid, sequence_number, timestamp, approval_status, session_id, auth_fail_count`
- 무결성 해시: `model_hash, mission_file_hash, waypoint_hash, geofence_hash, return_point_hash, firmware_hash, config_hash, threshold_hash, label_map_hash`
- 영상: `video_timestamp, frame_hash, duplicate_frame_ratio, stream_delay_ms, metadata_hash`
- 군집: `node_id, certificate_valid, join_request_rate, swarm_node_count, duplicate_node_id, node_trust_score, vote_result, leader_change_count`
- 자원/포렌식: `cpu_usage, gpu_usage, battery_percent, battery_drain_rate, secure_boot_status, log_gap_seconds, timestamp_skew, log_hash_chain_valid`

---

## D. 6단계 사이버 공방 파이프라인 + 상황→공격→방어 매핑

### D-1. 6단계
1. 데이터 분류 → 2. 상황 태그 부여 → 3. 공격 시나리오 선택 → 4. 공격 효과 정의 → 5. 방어 AI 탐지 → 6. 차단·복구

### D-2. 상황 → 공격 → 방어탐지신호 → 피해 (핵심 매핑표, 보고서 §4↔§5 연결)
| 상황(태그) | 공격 시나리오 | 방어 탐지 신호 | 피해 |
|---|---|---|---|
| 명령 무결성 이상 | C2 명령 위조·권한없는 명령·순서조작 | `signature_valid=false, approval_status=missing` | 임무중단·경로변경·센서비활성 |
| 명령 재전송 의심 | 과거 정상명령 재사용 | `sequence_number` 역행, `timestamp` 과거 | 잘못된 귀환·상태전환 |
| 전술망 과부하 | 큐 고갈·요청폭주·비인가가입폭주 | `message_queue_depth↑, request_rate↑, unauthorized_request_count↑` | 명령지연·Lost-link 오판 |
| 텔레메트리 변조 | 위치·고도·배터리·속도 조작 | 물리정합성 위배(배터리 vs 비행시간) | 위험인지 지연 |
| 영상·메타 변조 | 영상 재전송·프레임 변조 | `duplicate_frame_ratio↑, video_timestamp` 지연 | 상황인식 왜곡·AI오판 |
| 임무파일 변조 | waypoint·geofence·귀환점 변조 | `*_hash = mismatch, change_approval=missing` | 경로이탈·금지구역 접근 |
| AI 모델 무결성 | 모델교체·threshold·label 조작 | `model_hash/threshold_hash mismatch` | 표적 오분류·우선순위 왜곡 |
| AI 판단 흔들림 | 적대입력·디지털 적대패치 | `confidence` 급변, `class_change_rate↑, ood_score=high` | 탐지실패·오탐증가 |
| 군집 신원 위험 | Sybil·노드ID복제·인증서재사용 | `certificate_valid=false, join_request_rate↑, duplicate_node_id` | 합의왜곡·리더조작 |
| 펌웨어 롤백 | 강제 롤백·악성 업데이트 | `firmware_hash mismatch, secure_boot=failed` | 보안약화·장기침투 |
| 자원 고갈 | API·로그·추론 폭주 | `cpu/gpu↑, battery_drain_rate↑` | 임무지연·조기귀환 |
| 포렌식 위험 | 로그삭제·타임스탬프 조작 | `log_gap_seconds↑, timestamp_skew, log_hash_chain_valid=false` | 원인분석 실패 |

---

## E. 팀원 기여 & 핵심 인사이트

### E-1. 창빈 (공격 아이디어)
1. **통신 방해 + 가짜 상태 동기화**: UAV-지휘소 데이터 변조 → 실제 모터고장/배터리정상인데 지휘소엔 모터정상/배터리부족으로 표시 → 지휘관 오판.
2. **시간축 교란(네트워크 레이어 추상화)**: 텔레메트리 패킷 순서·시간 교란 → 수신 순서 뒤섞임 → AI 현재상태 오판. (물리 전파교란을 가상 클라우드의 "패킷구조 교란"으로 추상화)
3. **방어 로직 자폭 유도**: 가짜 이상신호 생성 → 방어 AI가 자동귀환·격리·임무중단 → **실제 공격 없이 전력 감소**.
4. ⭐ **스테가노그래피 기반 딥페이크 텔레메트리**: 이미지에 악성명령 은닉 → 방화벽은 통과 → 지휘 AI가 OCR/Vision-LLM 파싱 시 명령 활성화 → 제어흐름 장악. (멀티모달 프롬프트 인젝션 — 매우 참신, ③ 차별점 후보)
5. **방어 AI 역학습 회피**: 탐지 패턴 분석 → 임계값 이하로 공격 조절 → "정상" 판정 받으며 지속 피해.
6. **무지성 대량 공격**: 정상처럼 보이는 대량 로그·센서 → 방어 AI 과부하 → 탐지 지연 사이 실제 공격.

### E-2. 핵심 인사이트 (전략 방향)
> "전체적으로 **상대가 오인식으로 잘못된 판단을 하게 하거나, 과부하가 걸리도록 하는 것**이 공격 AI의 본질."

→ 공격 AI의 승리조건 = **오판 유도(Integrity) + 자원/판단 포화(Availability)**. 우리 Red Agent의 목표함수를 이 둘로 정의.

### E-3. 솔직한 한계 (보고서 §7 한계점에 반영)
- 지상통제소가 털려 키/암호 유출 시 암호학적으로 방어 불가 → "AI가 이것까지 막을 순 없다". 우리 방어 범위는 **데이터/행위 무결성·이상탐지 계층**으로 명확히 한정.

> ⚠️ 팀원 4명 중 명시 기여자는 **창빈**만 태깅됨. 나머지 도메인 리서치/분류는 집단 작업으로 보임 → §11 역할분배 확정 시 실제 기여자 매핑 필요.
