# 시스템 아키텍처 및 CAN 설계

> **최종 확정 기준 (v3.4 · 2026-11-17)**: 초기 검토안이던 `NUCLEO-G474RE` 도메인 게이트웨이 및 CAN FD 백본·FOC·Dual-Bank·FFT 구성을 프로젝트 범위에서 제외하고, 보유 중인 **`NUCLEO-F103RB` 2대(보드 A·보드 B) + Raspberry Pi 5(`can0`)를 단일 Classic CAN(`500 kbit/s`) 버스로 직접 연결**하고 보조 UART(`/dev/ttyACM*`)를 병행하는 3-노드 구조로 확정했습니다.
>
> * ECU 펌웨어 저장소: [`aide-ecu`](https://github.com/ssafy16-embbedded21-team1-2/aide-ecu) (`board_a/`, `board_b/`, `common/`, `docs/`)
> * 상세 설계 원문: [`ssafy_embedded_pjt_setup/docs/architecture/차량용_CAN_통신_도입_및_아키텍처_설계.md`](https://github.com/ssafy16-embbedded21-team1-2/ssafy_embedded_pjt_setup/blob/main/docs/architecture/%EC%B0%A8%EB%9F%89%EC%9A%A9_CAN_%ED%86%B5%EC%8B%A0_%EB%8F%84%EC%9E%85_%EB%B0%8F_%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98_%EC%84%A4%EA%B3%84.md)
> * 호스트·컨테이너 연동 상세: [`RPI5_Agent_Docker/docs/실측_CAN_UART_연동_설계.md`](https://github.com/ssafy16-embbedded21-team1-2/RPI5_Agent_Docker/blob/main/docs/%EC%8B%A4%EC%B8%A1_CAN_UART_%EC%97%B0%EB%8F%99_%EC%84%A4%EA%B3%84.md)

---

## 1. 3-노드 시스템 구성도

```mermaid
flowchart TB
    subgraph RPi5["Raspberry Pi 5 (중앙 진단 워크스테이션)"]
        CAN_IF["Linux SocketCAN (can0, 500 kbit/s)"]
        UART_AUX["ST-LINK VCP 보조 UART (/dev/ttyACM*, 115200 8N1)"]
        COLLECTOR["호스트 수집 데몬 (rpi5-hw-collector, :8090)"]
        AGENT["ARM64 Docker 진단 Agent (:8000)<br/>결정적 규칙 판정 + 하이브리드 LLM 요약"]
        QWEN["호스트 local-qwen (:8080, llama-server)"]
    end

    subgraph BUS["단일 Classic CAN 버스 (CAN 2.0B, 500 kbit/s, 최대 8B)"]
        direction LR
        T1["120Ω"] --- LINE["CANH / CANL / 공통 GND"] --- T2["120Ω"]
    end

    subgraph ECUS["분산 ECU (NUCLEO-F103RB x2)"]
        ECUA["보드 A: 열관리 제어기 ECU<br/>온도·열관리 계측 및 냉각 제어 지령"]
        ECUB["보드 B: 스마트 냉각팬 ECU<br/>냉각팬 구동·상태 피드백·장애 감지"]
    end

    CAN_IF <==>|"Seengreat RS485 Dual CAN I HAT (MCP2515)"| BUS
    BUS <==>|"bxCAN + SN65HVD230"| ECUA
    BUS <==>|"bxCAN + SN65HVD230"| ECUB
    ECUA -.->|"ST-LINK USB VCP"| UART_AUX
    ECUB -.->|"ST-LINK USB VCP"| UART_AUX
    CAN_IF --> COLLECTOR
    UART_AUX --> COLLECTOR
    COLLECTOR -->|"읽기 전용 HTTP JSON"| AGENT
    AGENT <-->|"local / auto / external"| QWEN
```

---

## 2. 노드별 하드웨어 및 역할 분담

| 노드 | 하드웨어 | 통신 인터페이스 | 주요 역할 |
| :--- | :--- | :--- | :--- |
| **중앙 진단기** | **Raspberry Pi 5** + Seengreat RS485 Dual CAN I HAT | SocketCAN `can0` (`spi0.1`, IRQ 25, `500 kbit/s`) + USB VCP | CAN 상태·프레임·UART 진단 카운터 수집, 결정적 이상 판정, 하이브리드 LLM 설명 생성 |
| **보드 A** | **NUCLEO-F103RB** (`Cortex-M3 @ 72 MHz`) | `bxCAN` (`PA11/PA12`) + `SN65HVD230` + `I2C1` (`PB8/PB9`) + `USART2` VCP | `BMP280`(`0x76`) 온도·`MPU6050`(`0x68`) 진동 RMS 계측, `A_FAN_CMD(0x080)`·`A_THERMAL_STATUS(0x180)` 송신, Fail-Safe(팬 100%) |
| **보드 B** | **NUCLEO-F103RB** (`Cortex-M3 @ 72 MHz`) | `bxCAN` + `SN65HVD230` + `USART2` VCP | 냉각팬 PWM 구동 및 `B_FAN_STATUS(0x1C0)` 피드백 송신, 팬·버스 이상(`NO_ROTATION`, `RPM_DEVIATION`, `CMD_TIMEOUT`) 감지 |

### 배선 및 핀맵 핵심 기준
* **물리 버스**: 양 끝 `120Ω` 종단저항 2개 (`HAT` 또는 트랜시버 내장 점퍼/저항 포함해 총 2개), `CANH`/`CANL`/`GND` 공통 연결.
* **STM32 `bxCAN` 핀**: 보드 A(`aide-ecu/board_a/board_a.ioc`)는 기본 `PA12`(`CAN_TX`), `PA11`(`CAN_RX`)을 `SN65HVD230`에 연결하고(`PB8`/`PB9`는 `I2C1` 리맵으로 `BMP280`·`MPU6050`이 사용), `PA5`(`LD2`)를 상태 표시에 사용합니다.
* **보조 UART (`USART2`)**: `PA2`/`PA3` → ST-LINK VCP → RPi `/dev/serial/by-id/usb-STMicroelectronics_STM32_STLink_*-if02` (`115200 8N1`).

---

## 3. 진단 및 안전 설계 원칙

1. **결정적 코드가 판정 책임, LLM은 설명 보조**: 원시 CAN 프레임 디코딩, 경과시간(`age_ms`), `Sequence`/누락 계산, 구간 차분(`Δtxok`, `Δerrcb`), 고장 판정은 RPi 5 Python 코드가 담당합니다. LLM은 제어·정지·리셋·플래싱을 결정하거나 실행하지 않습니다.
2. **SWD 비의존 운용 진단**: 제품 운용(`DIAGNOSTIC_PROFILE=product`)에서는 CAN(및 벤치 보조 UART) 증거만으로 진단 흐름이 완료되도록 하며 SWD 도구 호출을 실행 전에 차단합니다.
3. **UART 누적 카운터 구간 차분 원칙**: STM32 보조 UART의 `txreq`, `txok`, `errcb` 등은 부팅 후 누적 카운터이므로, 단일 스냅샷의 과거 `errcb > 0`만으로 현재 고장으로 단정하지 않고 연속 구간 차분(`errcb_delta`)과 `ewg`/`epv`/`boff` 플래그를 구분해 판정합니다.

---

## 4. CAN 연동 단계별 현황

| 단계 | 범위 | 현재 상태 | 비고 |
| :--- | :--- | :--- | :--- |
| **Phase 1 (파일럿)** | `hw_test` F103(`0x100` DLC 4 100 ms + `0x123` RX) + 보조 UART 2-표본 차분 | **구현·실기기 검증 완료** (`PJT-12`, `PJT-26`) | `hw-test-f103-v1` 명세 기준 |
| **Phase 2-A (수동 주기 수신)** | 보드 A·B 주기 프레임(`A_FAN_CMD 0x080`, `A_THERMAL_STATUS 0x180`, `B_FAN_STATUS 0x1C0`) 디코더 + 고장·3-노드 교차 판정 | **AI 코드 구현·PC 테스트 완료** (`PJT-19`, `PJT-20`, `PJT-27`) | `aide-ecu-v1` (`LIVE_SPECIFICATION=aide_ecu`); 2-보드 실기기 연결 검증 대기 |
| **Phase 2-B (능동 진단·DID)** | `DIAG_REQ`/`A_DIAG_RESP`/`B_DIAG_RESP` (`0x380`/`0x300` UDS+ISO-TP vs 8B 단일 프레임), DID 목록·F-10 고장 주입 | **팀 협의 대기** (`PJT-16`, `PJT-19`, `PJT-27`) | 아래 미결 항목 합의 후 착수 |

### Phase 2 잔여 팀 협의 체크리스트 (`PJT-16` · `PJT-19` · `PJT-20`)
1. **보드 B 주기 메시지 최종 ID · 고장 형식**: `PJT-20` 제안(`0x080`/`0x180`/`0x1C0`, `500 kbit/s`) 기준 보드 B 최종 ID 및 단일 `fault_code` vs 비트 플래그 통일, 무회전/RPM 오차 임계치 확정 (`aide-ecu-v1`은 `AIDE_B_FAULT_ENCODING=code|bitmask` 모두 지원).
2. **진단 경로 및 엔디안·패딩 통일**: 8B 단일 프레임 `DIAG_REQ`/`B_DIAG_RESP` (`0x01~0x03`) vs `0x380/0x300` (`UDS + ISO-TP`) 중 최종 방식, 패딩(`0x00`/`0xCC`), DID 데이터 엔디안 확정.
3. **진단 항목(DID) 번호 배정 및 F-10 시험 모드**: 보드 A 명세 8·11절 기준 DID 번호 배정과 `a_state=TEST` 고장 주입 요청 규약 확정.
4. **보조 UART 유지 여부**: 양산형 보드 A/B 펌웨어에서도 `/dev/ttyACM*` 디버그 진단 출력을 유지할지 확정.
5. **실물 고장 주입 검증**: Phase 2 E2E 검증 시 `BMP280` SDA 분리(`0x7FFF`/FAILSAFE 100%), 보드 B CAN 분리(`500 ms` 타임아웃), 팬 구속·과온·GPIO 출력 열화 시나리오 확인 (`ECU_GPIO_출력열화_자가진단_시나리오_설계.md`).
