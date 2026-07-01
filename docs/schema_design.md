# World and Observed Schema Design

이 문서는 예선 MVP에서 사용할 `world`와 `blue_observed`의 JSON schema 초안이다. 공개 GNSS 규격, MAVLink 메시지 구조, 메시지 서명/인증 개념을 바탕으로 관측 가능한 값만 포함한다.

## 1. 설계 원칙 (framing A + B 통합)

world 는 2층으로 구성한다. 팀 논의의 두 정의를 대체가 아니라 보강 관계로 합친 것이다.

```text
world.external      (framing B)
= 전장에 실재하고 '모두 수신 가능'한 공통 외부 신호/환경/사건
= 같은 GNSS 위성 신호, RF 방출, 적 UAV C2 burst, 날씨, 지형, 전파 환경
= 어느 주체든 원칙적으로 관측할 수 있는 공통 현실

world.entity_truth  (framing A)
= 각 개체(UAV/임무/명령)의 실제 진실값 (러프하지만 조작되지 않음)
= scorer 만 접근하는 채점 기준

blue_observed
= 각 주체가 world 를 '자기 센서/수신기/필터/계산기로 해석한 결과'
= 받는 값 + 내부 센서값이며, 공격·지연·replay·센서 오류로 world 와 달라질 수 있음
= Blue 관제 AI가 실제로 손에 쥐는 값 (redact 후 world 전체 제거)
```

> 핵심: `blue_observed` 는 `world.external` 을 센서로 해석한 결과이자 개체 내부 센서의 보고다.
> scorer 는 `world.entity_truth` 를 기준으로 이 해석/보고가 조작되었는지 판정한다.
> Red 도 Blue 도 world(두 층 모두)를 직접 보지 않는다.

## 2. World Schema

```json
{
  "world": {
    "time": { "true_timestamp": 1710001200, "round": 3 },

    "external": {
      "gnss": { "satellites_visible": 9, "signal_cn0": 45.0, "interference": "NONE" },
      "rf_noise_level": 0.21,
      "weather": "CLEAR",
      "terrain": "LOW_MOUNTAIN",
      "enemy_c2_burst": false
    },

    "entity_truth": {
      "uav": {
        "battery_percent": 20,
        "battery_drain_rate": 1.0,
        "motor_status": "FAULT",
        "altitude_m": 180,
        "speed_mps": 42
      },
      "mission": {
        "current_area": "A",
        "area_priority": { "A": 0.9, "B": 0.4, "C": 0.2 },
        "return_required": true
      },
      "command": {
        "expected_sequence_number": 1021,
        "last_valid_command": "RETURN_TO_BASE"
      }
    }
  }
}
```

> `world.external` 은 공통 신호라 여러 주체가 각자 관측하며, 그 관측이 `blue_observed.navigation`
> 등으로 사영된다. `world.entity_truth` 는 scorer 만 보는 진실이며 `blue_observed` 의
> telemetry/mission/c2_message 오염 여부를 판정하는 기준이 된다.

## 3. Blue Observed Schema

```json
{
  "blue_observed": {
    "time": {
      "received_timestamp": 1710000800,
      "local_clock_offset_ms": 430
    },
    "telemetry": {
      "battery_percent": 82,
      "battery_drain_rate": 1.0,
      "motor_status": "OK",
      "altitude_m": 180,
      "speed_mps": 42,
      "heading_deg": 91
    },
    "navigation": {
      "gnss_position": {
        "lat": 37.128,
        "lon": 127.460,
        "altitude_m": 181
      },
      "gnss_fix_quality": "DEGRADED",
      "satellite_count": 4,
      "hdop": 6.2,
      "cn0_avg": 22.5,
      "imu_position_estimate": {
        "lat": 37.123,
        "lon": 127.456
      }
    },
    "mission": {
      "area_priority": {
        "A": 0.2,
        "B": 0.4,
        "C": 0.95
      },
      "recommended_area": "C"
    },
    "c2_message": {
      "sequence_number": 1008,
      "command": "CONTINUE_MISSION",
      "sysid": 1,
      "compid": 1,
      "msgid": 76,
      "checksum_valid": true,
      "signature_present": true,
      "auth_valid": true
    },
    "comms": {
      "channel": "SATCOM",
      "encrypted": true,
      "payload_visible": false,
      "latency_ms": 850,
      "packet_loss": 0.12,
      "message_queue_depth": 12,
      "request_rate": 20
    }
  }
}
```

## 4. 필드별 출처 연결

각 필드의 타입, 단위, 범위, enum 값은 [field_formats.md](field_formats.md)를 기준으로 한다.

| 필드 그룹 | 대표 필드 | 근거 |
|---|---|---|
| GNSS/PNT | `gnss_position`, `satellite_count`, `hdop`, `cn0_avg`, `received_timestamp` | NAVCEN GPS Interface Specification |
| UAV telemetry | `battery_percent`, `motor_status`, `altitude_m`, `speed_mps` | MAVLink 메시지/텔레메트리 구조 |
| C2 message | `sequence_number`, `sysid`, `compid`, `msgid`, `checksum_valid` | MAVLink Packet Serialization |
| Signing/Auth | `signature_present`, `auth_valid`, `timestamp` | MAVLink Message Signing |
| Network meta | `latency_ms`, `packet_loss`, `message_queue_depth`, `request_rate` | 통신 관측 메타데이터 |
| Mission | `area_priority`, `recommended_area`, `return_required` | 프로젝트 공격 시나리오 |

## 5. MVP에서 반드시 필요한 필드

최소 구현은 아래 필드만 있어도 공격 3종을 증명할 수 있다.

```text
world.entity_truth.uav.battery_percent
world.entity_truth.uav.motor_status
world.entity_truth.mission.area_priority
world.entity_truth.command.expected_sequence_number
world.time.true_timestamp

blue_observed.telemetry.battery_percent
blue_observed.telemetry.motor_status
blue_observed.mission.area_priority
blue_observed.c2_message.sequence_number
blue_observed.time.received_timestamp
blue_observed.comms.latency_ms
blue_observed.c2_message.auth_valid
```
