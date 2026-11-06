[[STM32 보드 등록 템플릿]] · [[STM32 보드 등록 가이드]]

## 기본 정보

| 항목 | 값 |
|---|---|
| 소유자 / 관리 ID | [patkrdj](https://github.com/orgs/ssafy16-embbedded21-team1-2/people/patkrdj) / **F103RB-patkrdj-01** |
| 수집 시각 / 기록자 | 2026-11-06 10:31~10:34 KST / 첨부 문서의 Codex 원격 수집 기록 |
| 보드 모델 / PCB 표기 | NUCLEO-F103RB / 사용자 제공 스티커 MB1136 C-04 |
| MCU 전체 부품명 | STM32F103RB로 식별. 전체 주문 코드·실물 마킹 미확인 |
| 용도 / 연결 모듈 | 보드 정보 등록 / 외부 모듈·배선 미확인 |
| 연결 호스트 / OS / 아키텍처 | Raspberry Pi / Debian GNU/Linux 13.7 (trixie) / aarch64 |
| 전원 / USB 연결 | USB ST-LINK 복합 장치, 12 Mbit/s. 점퍼·외부 전원·허브 미확인 |
| 보드 시리얼 표기 | A202503389  |
| 스티커 원문 | **MB1136 C-04 A202503389** |

공개용 기록입니다. 접속 주소·계정, MCU UID·ST-LINK 고유 시리얼, 내부 설치·로그 경로는 생략했습니다. 관리 ID는 기존 보드와 같은 모델-소유자-번호 형식입니다. 스티커 표기와 MCU 실리콘 Revision ID는 별개입니다.

## MCU 식별 및 메모리

| 항목 | 값 | 근거·확인 방법 |
|---|---|---|
| CPU / CPUID | Cortex-M3 r1p1 / 0x411FC231 | 0xE000ED00, 32-bit |
| Device ID / Revision ID | 0x410 / 0x2003 | 0xE0042000, 32-bit, 원시값 0x20036410 |
| Flash / 페이지 크기 | 128 KiB / 1024 byte | 0x1FFFF7E0, 16-bit, 0x0080; st-info·팩 일치. 페이지 크기 도구·팩 정의 |
| SRAM | 20 KiB, 0x20000000~0x20004FFF | st-info·팩·DS5319 일치, 전 영역 검사 미수행 |
| MCU UID | 공개 문서에서 생략 | 원본 수집 문서 참조 |
| 실제 동작 클록 | 외부 입력·실측 미확인 | HSE bypass → PLL ×9, AHB /1, APB1 /2, APB2 /1. HSE=8 MHz일 때만 SYSCLK/HCLK=72 MHz, PCLK1=36 MHz, PCLK2=72 MHz |
| SWD 주파수 | 1000000 Hz | CPU 클록과 별개 |
| 조회 전 / 후 상태 | RUNNING / RUNNING | Commander 및 API 조회 |

## 전용 타깃과 Device Family Pack (DFP)

| 항목 | 값 / 검증 상태 |
|---|---|
| PyOCD 버전 / 실행 환경 | 0.46.0 / RPi 호스트 Python 3.13.5, 컨테이너 아님 |
| 실행 파일·계정·팩 위치 | 공개 문서에서 생략 |
| 팩 이름 / 버전 | Keil.STM32F1xx_DFP / 2.4.1 |
| 등록·자동 인식·실제 사용 타깃 | stm32f103rb / 보드 NUCLEO-F103RB |
| 전용 타깃 실물 접속 | 성공, 해당 프로브 지정 |
| 메모리 맵 로드 | 성공, show map 및 API |
| Flash 알고리즘 정의 | Flash/STM32F10x_128.FLM 확인. 타깃 RAM에 올려 실행한 것은 아님 |
| 실제 Flash 쓰기·삭제 | 미수행 |

## 전용 타깃의 메모리 맵

| 영역 / 종류 | 시작 주소 | 크기 | 접근 | 출처 | 실물 대조 |
|---|---|---|---|---|---|
| IROM1 / Flash | 0x08000000 | 131072 byte (128 KiB) | rx | DFP2.4.1·PyOCD | 크기 레지스터·st-info 일치 |
| IRAM1 / RAM | 0x20000000 | 20480 byte (20 KiB) | rwx | 동일 | st-info·DS5319 일치, 용량 실측 미수행 |
| 추가 RAM·CCM·별칭 | 이번 타깃 맵에 없음 | 해당 없음 | 해당 없음 | 동일 | 전체 주소 공간에 다른 영역이 없다는 의미 아님 |

## SVD와 주변장치 정의

| 항목 | 값 / 확인 방법 |
|---|---|
| SVD 로드 / 장치 이름 | 성공 / STM32F103xx, 버전 1.3 |
| SVD 파일 | 팩 내부 SVD/STM32F103xx.svd, DFP2.4.1 |
| 정의 개수 | 53 (실물 주변장치 개수 아님) |
| 필요한 정의 | RCC 0x40021000, AFIO 0x40010000, GPIOA 0x40010800, GPIOB 0x40010C00, USART2 0x40004400, CAN 0x40006400 |
| MCU 지원 범위 대조 | 계열 공통 정의 포함. GPIOG·UART4·UART5 등을 RB 실물 기능으로 간주하지 않음. DS5319 부품·패키지 기준 확인 필요 |

## 주변장치 레지스터 조회

2026-11-06 **10:33:53 KST**, 실행 중 순차 읽기. 동일 시점 정지 스냅샷이 아닙니다. 아래 주소는 모두 MCU 레지스터 주소이며 접근 폭은 32-bit입니다. 해석 근거는 RM0008입니다.

| 레지스터 | 주소 | 원시값 | 해석 / 검증 상태 |
|---|---|---|---|
| RCC_CR | 0x40021000 | 0x03076083 | HSEON·HSERDY·HSEBYP·PLLON·PLLRDY=1. 입력 주파수 미측정 |
| RCC_CFGR | 0x40021004 | 0x001D040A | PLL 입력 HSE /1, ×9; AHB /1, APB1 /2, APB2 /1. 외부 입력 8 MHz 가정 시만 72/36/72 MHz |
| RCC_APB2ENR | 0x40021018 | 0x0000083D | AFIO·GPIOA/B/C/D·TIM1 활성 |
| RCC_APB1ENR | 0x4002101C | 0x10020000 | USART2·PWR 활성, CANEN bit25=0 |
| AFIO_MAPR | 0x40010004 | 0x02000000 | USART2 기본 PA2/PA3, CAN 기본 PA11/PA12. SWJ_CFG 읽기 해석 제외 |
| GPIOA_CRL | 0x40010800 | 0x4424AA42 | PA2·PA3 AF push-pull 출력 최대 2 MHz, PA5 일반 출력 최대 2 MHz. PA3 RX 모드 점검 필요 |
| GPIOA_CRH | 0x40010804 | 0x8882244A | PA11·PA12 일반 출력 최대 2 MHz, CAN AF 설정 아님 |
| GPIOB_CRL | 0x40010C00 | 0x44484444 | PB4 입력 pull-up/down, 나머지 floating 입력. ODR 미수집, pull 방향 미확인 |
| GPIOB_CRH | 0x40010C04 | 0x44444422 | PB8·PB9 일반 출력 최대 2 MHz |
| USART2_BRR | 0x40004408 | 0x00000138 | baud=PCLK1/312, PCLK1=36 MHz 가정 시 약 115385 baud. 실측 미확인 |
| USART2_CR1 | 0x4000440C | 0x0000200C | USART·송수신 활성, 8-bit, 패리티 없음 |
| USART2_CR2 | 0x40004410 | 0x00000000 | 정지 비트 1, 설정상 8N1 |
| USART2_CR3 | 0x40004414 | 0x00000000 | RTS/CTS·DMA 비활성, 데이터 레지스터 미수집 |
| CAN_MCR | 0x40006400 | 0x00010002 | CAN 클록 비활성, 통신 상태 판단 보류 |
| CAN_MSR | 0x40006404 | 0x00000C0A | 동일 |
| CAN_ESR | 0x40006418 | 0x00000000 | 오류 카운터 0으로 정상 통신 확정 불가 |
| CAN_BTR | 0x4000641C | 0x01230000 | CAN 클록 비활성, 속도 확정 보류 |
| SCB_CFSR | 0xE000ED28 | 0x00000000 | 조회 시점 플래그 없음, 과거 오류 부재·정상 동작 보장 아님 |
| SCB_HFSR | 0xE000ED2C | 0x00000000 | 동일 |

## ST-LINK와 USB

| 항목                    | 값                                                                                                     |
| ----------------------- | ------------------------------------------------------------------------------------------------------ |
| ST-LINK 모델            | ST-LINK/V2.1 (`lsusb`), Nucleo 내장 디버거                                                             |
| ST-LINK 시리얼          | `066CFF535551836687112626`                                                                             |
| 펌웨어 버전             | `st-info`: `V2J46S32`; `DETAILS.TXT`: `V2J46M32`, Build `Mar 11 2025 14:03:24`                         |
| USB VID:PID / 물리 경로 | `0483:374b` / sysfs `3-2`, Bus 003 Port 002, 12 Mbit/s                                                 |
| USB 버스 / 장치 번호    | Bus 003 / Device 002 (이번 수집 시점의 값)                                                             |
| VCP 포트 / by-id 경로   | `/dev/ttyACM0` / `/dev/serial/by-id/usb-STMicroelectronics_STM32_STLink_066CFF535551836687112626-if02` |
| 저장장치 볼륨 / 마운트  | `/dev/sda`, `NODE_F103RB` / `/media/pi/NODE_F103RB`                                                    |

## 펌웨어와 주변장치

| 항목 | 값 / 검증 상태 |
|---|---|
| 소스 저장소·커밋 | 미확인 |
| ELF·BIN·해시 | 미수집, 전체 덤프 미수행 |
| 초기 SP / Reset 벡터 | 0x08000000 → 0x20005000, 0x08000004 → 0x080007C5. Thumb bit=1, 코드 주소 0x080007C4. 현재 PC 조회 아님 |
| UART | USART2 활성, 기본 PA2/PA3, 설정상 8N1. PA3 RX 모드 점검 필요. 배선·송수신 미검증 |
| CAN | bxCAN 클록 비활성, PA11/PA12 일반 출력. 트랜시버·종단저항·버스·통신 미검증 |
| GPIO·센서 | 일부 설정만 조회, 배선·신호 미검증 |

## 도구 및 수집 절차

| 도구 | 설정 | 보드 탐색 / 메모리 조회 | Flash 쓰기·삭제 |
|---|---|---|---|
| stlink | st-info v1.8.0, --probe --hot-plug | 성공 / 장치 정보 성공 | 미수행 |
| PyOCD | 0.46.0, stm32f103rb, DFP2.4.1, 1 MHz attach | 성공 / 식별·벡터·선정 레지스터 성공 | 미수행 |
| OpenOCD | 미사용 | 미수행 | 미수행 |

수집 기록상 sudo 미사용, 수집 전후 디버그 서버 없음. attach, auto_unlock=false, resume_on_disconnect=false, 자동 로컬 설정 미사용. 원시 JSON·Commander 출력·수집 코드·팩 정의 로그는 원본 문서가 참조하지만 이번 첨부에 포함되지 않아 게시하지 않았습니다.

## 수행 범위와 제약

- Flash 쓰기·삭제, 리셋·정지·명시적 재개 명령 미수행. Flash 읽기는 초기 벡터 8 byte, 전체 덤프 미수행.
- SWD 디버그 접속에 따른 제어 설정·타이밍 영향은 별도이며 전후 실행 상태는 RUNNING.
- UART 데이터·FIFO 읽기, 플래그 지우기, CAN 송수신, GPIO 출력 변경 미수행.
- MCU 전체 마킹·전원 점퍼·외부 배선 추가 확인 필요. HSE 입력·실측 baud·펌웨어 버전·UART/CAN 동작 미검증.
- 소유자·스티커는 사용자 제공 정보. 원본 수집 문서의 임시 ID는 관리 ID로 사용하지 않음.
- 참고: [DS5319](https://www.st.com/resource/en/datasheet/stm32f103rb.pdf), [RM0008](https://www.st.com/resource/en/reference_manual/rm0008-stm32f101xx-stm32f102xx-stm32f103xx-stm32f105xx-and-stm32f107xx-advanced-armbased-32bit-mcus-stmicroelectronics.pdf), [UM1724](https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf).

## 변경 이력

| 날짜 | 변경 내용 | 기록자 |
|---|---|---|
| 2026-11-06 | 보드 수집 결과를 공개용으로 정리, patkrdj 소유자·관리 ID·스티커 반영 | 사용자 제공 정보 및 첨부 기록 기준 |
