# Hoyneed NUCLEO-F103RB 보드 기록

[[STM32 보드 등록 템플릿]] · [[STM32 보드 등록 가이드]]

## 기본 정보

| 항목 | 값 |
|---|---|
| 소유자 / 관리 ID | Hoyneed / F103RB-Hoyneed-01 |
| 수집 시각 / 기록자 | 최초 2026-11-05 15:44 KST / Hoyneed 제공 기록; 전용 타깃 후속 확인 15:57 KST |
| 보드 모델 / PCB 리비전 | NUCLEO-F103RB / PCB C, 조립 04 (MB1136 C-04) |
| MCU 전체 부품명 | STM32F103RB로 식별; 전체 패키지 표기 미확인 (PyOCD 보드 식별, ST-LINK 볼륨, MCU 조회) |
| 용도 / 연결 모듈 | RPi5를 통한 보드 정보 수집 / 추가 모듈·배선 사진 미수집 |
| 연결 호스트 / OS / 아키텍처 | pi32 / OS 버전 미확인 / aarch64 |
| SSH 접속 정보 | pi@100.92.169.70 (수집 당시) |
| 전원 / USB 연결 | USB /sys/bus/usb/devices/1-1; 전원·허브·점퍼 세부 미확인 |
| 보드 시리얼 번호            | `A202503814`                     |
| 스티커 원문                 | `MB1136 C-04 A202503814`                         |

## MCU 식별 및 메모리

| 항목 | 값 | 근거·확인 방법 |
|---|---|---|
| CPU / CPUID | Arm Cortex-M3 r1p1 / 0x411FC231 | SWD, 0xE000ED00, 32비트 |
| Device ID / Revision ID | 0x410 / 0x2003 | 0xE0042000, 32비트, 원시값 0x20036410 |
| Flash / 페이지 크기 | 128 KiB (131072 B) / 1024 B | st-info; 0x1FFFF7E0, 16비트, 값 128 KiB; 전용 타깃 후속 결과 일치 |
| SRAM 및 영역별 크기 | 20 KiB (20480 B) | st-info, 팩 IRAM1 정의와 일치; 전체 영역 읽기 검증은 미수행 |
| MCU UID | 0x066EFF50 / 0x52498366 / 0x87104206 | 주소 증가 순 32비트 워드; 0x1FFFF7E8 / EC / F0, 최초 수집 |
| 실제 동작 클록 | 미확인 | 측정 미수행 |
| 수집 시 SWD 주파수 | 1000000 Hz | 접속 설정 |
| 조회 전 / 후 상태 | RUNNING / RUNNING | 최초 및 15:57 후속 PyOCD attach 조회 |

## 전용 타깃과 Device Family Pack (DFP)

| 항목 | 값 | 근거·검증 상태 |
|---|---|---|
| PyOCD 버전 / 실행 파일 | 0.46.0 / 경로 미수집 | RPi 호스트 환경 |
| 실행 환경 / 계정 | RPi 호스트 / pi | 팩 설치·조회 동일 사용자 환경; 컨테이너 검증 미수행 |
| 팩 이름 / 버전 | Keil.STM32F1xx_DFP / 2.4.1 | 2026-11-05 15:57 설치·타깃 확인 기록 |
| 팩 파일 또는 설치 위치 | 미수집 / 해시 미수집 | 버전은 확인, 파일 단위 재현 근거 미수집 |
| 등록된 전용 타깃 이름 | stm32f103rb | 설치 후 타깃 등록 확인 |
| 탐색 시 자동 인식 타깃 | stm32f103rb | pyocd list: ✔︎; 프로브 066AFF545052836687064157 |
| 이번 접속에 실제 사용한 타깃 | 후속: stm32f103rb / 최초: cortex_m | 전용 타깃 설치 전후 구분 |
| 전용 타깃으로 실물 접속 | 성공 | 동일 프로브, 15:57 KST 후속 수집 |
| 메모리 맵 로드 | 성공 | IROM1 / IRAM1 조회 기록 |
| Flash 알고리즘 정의 | 확인 | 팩 정의 존재; 상세 파일명 미수집 |
| 실제 Flash 쓰기·삭제 검증 | 미수행 | 정의 존재와 실제 성공을 구분 |

같은 RPi에 Keil.STM32G4xx_DFP 2.2.0의 stm32g474retx도 등록했습니다. **G474RE 실물은 미연결**이며 팩 메모리 맵·SVD 정의 존재까지만 확인했습니다. 기존 Keil.STM32F4xx_DFP 3.1.1은 유지했으며 전역 타깃 강제 설정은 추가하지 않았습니다.

## 전용 타깃의 메모리 맵

| 영역 이름 / 종류 | 시작 주소 | 크기 / 단위 | 접근 속성 | 출처 | 실물 대조 결과 |
|---|---|---|---|---|---|
| IROM1 / Flash | 0x08000000 | 128 KiB | 미수집 | Keil.STM32F1xx_DFP 2.4.1 / 후속 조회 | Flash 크기 레지스터 128 KiB와 일치 |
| IRAM1 / RAM | 0x20000000 | 20 KiB | 미수집 | 동일 팩 / 후속 조회 | st-info 보고값 20 KiB와 일치; 전 영역 검증 미수행 |
| 추가 RAM·CCM·별칭 영역 | 미수집 | 미수집 | 미수집 | 추가 목록 미수집 | 미확인 |

## SVD와 주변장치 정의

| 항목 | 값 | 확인 방법 |
|---|---|---|
| SVD 로드 여부 | 성공 | 후속 정의 조회 |
| SVD 장치 이름 | STM32F103xx | SVD 메타데이터 |
| SVD 파일 / 버전 근거 | 팩 2.4.1 / 내부 경로·해시 미수집 | Keil.STM32F1xx_DFP |
| 주변장치 정의 개수 | 53 | 정의 목록 조회 (실물 개수 측정 아님) |
| 필요한 주변장치 정의 | RCC, GPIOA, USART2, CAN 포함 / 주소 미수집 | SVD 목록 |
| 실제 MCU 지원 범위 대조 | 미확인 | 계열 공통 정의 전체와 개별 MCU의 대조 미수행 |

## 주변장치 레지스터 조회

| 목적 | 주변장치 / 레지스터 | 주소 / 접근 폭 | 원시값 / 조회 시각 | 해석 결과 | 해석 근거 / 검증 상태 |
|---|---|---|---|---|---|
| 클록 구성 | RCC | 미수집 | 미수집 | 미해석 | 실제 클록 미확인 |
| 핀 모드·리맵 | GPIO / AFIO | 미수집 | 미수집 | 미해석 | 배선 대조 미검증 |
| UART 설정·상태 | USART2 | 미수집 | 미수집 | 미해석 | 송수신 미검증 |
| CAN / FDCAN 상태 | CAN | 미수집 | 미수집 | 미해석 | 트랜시버·통신 미검증 |
| Fault 상태 | SCB 상태 레지스터 | 미수집 | 미수집 | 미해석 | CPUID 조회와 Fault 상태 조회는 별개 |

## ST-LINK와 USB

| 항목 | 결과 |
|---|---|
| 디버거 | ST-LINK/V2.1 |
| USB VID:PID | 0483:374b |
| ST-LINK 시리얼 | 066AFF545052836687064157 |
| USB 경로 | /sys/bus/usb/devices/1-1 |
| USB 버스 / 장치 | Bus 001 / Device 002 (수집 시점) |
| 인터페이스 | Debug / Mass Storage / Virtual COM Port |
| 펌웨어 버전 (st-info) | V2J49S36 |
| 펌웨어 버전 (DETAILS.TXT) | V2J49M36 |
| DETAILS.TXT 빌드 문자열 | Sep 11 2026 09:12:02 |
| 가상 COM | /dev/ttyACM0 (재연결 시 변경 가능) |
| 고정 식별용 경로 | /dev/serial/by-id/usb-STMicroelectronics_STM32_STLink_066AFF545052836687064157-if02 |
| 가상 저장장치 | /dev/sda · NODE_F103RB |
| 마운트 경로 | /media/pi/NODE_F103RB |

두 도구의 펌웨어 버전 문자열은 원문 그대로 보존했습니다. ST-LINK 저장장치 용량과 MCU Flash 용량은 별개이며 MCU UID와 ST-LINK 시리얼도 별도 식별자입니다.

## 펌웨어와 주변장치

| 항목 | 값 | 검증 상태 |
|---|---|---|
| 소스 저장소 / 커밋 | 미확인 | 탑재 이미지와 연결 미검증 |
| ELF / BIN / 해시 | 미수집 | 이미지 일치 미검증 |
| 초기 SP / Reset 벡터 | 0x08000000 → 0x20005000; 0x08000004 → 0x0800361D | 최초 32비트 읽기; 펌웨어 이름·버전·정상 동작을 확정하지 않음 |
| UART | 배선·baud·프레임 설정 미확인 | 송수신 미검증 |
| CAN 또는 FDCAN | 인스턴스·핀·트랜시버·종단저항·속도 미확인 | 통신 미검증 |
| GPIO / 센서 / 기타 | 핀맵·연결 미확인 | 미검증 |

## 도구 및 수집 절차

| 도구 | 버전 / 이번 접속 설정 | 보드 탐색 | 메모리 읽기 | Flash 쓰기·삭제 실증 |
|---|---|---|---|---|
| stlink | st-info v1.8.0 / --hot-plug | 성공 | Flash 크기 등 조회 | 미수행 |
| PyOCD | 0.46.0 / 후속 stm32f103rb / 팩 2.4.1 | 자동 인식 성공 | 성공 | 미수행 |
| OpenOCD | /usr/bin/openocd / 버전 미수집 | 미수행 | 미수행 | 미수행 |

- 실행 사용자: pi; dialout / plugdev; 조회 sudo 미사용
- 수집 전후 디버그 서버: OpenOCD, PyOCD GDB server, ST-LINK GDB server, st-util 없음
- 접속 모드: attach; auto_unlock=false, resume_on_disconnect=false, no_config=true, frequency=1000000. 최초 target_override=cortex_m, 후속 전용 타깃 stm32f103rb.
- 원시 로그 파일 경로: 미수집. 첨부 수집 기록의 결과를 근거로 작성.

실행 기록:

~~~bash
lsusb
pyocd list
st-info --probe --hot-plug
ls -l /dev/serial/by-id/
cat /media/pi/NODE_F103RB/DETAILS.TXT
# 후속 팩 설치
pyocd pack install stm32f103rb
pyocd pack install stm32g474re
~~~

## 수행 범위와 제약

- 최초 및 전용 타깃 후속 조회에서 쓰기·삭제·리셋·정지·전체 Flash 덤프 모두 미수행. 조회 전후 RUNNING.
- Flash 알고리즘 정의와 실제 쓰기 성공, SVD 정의와 실물 주변장치 동작은 별개입니다.
- UART·CAN 실시간 레지스터, 송수신, 실제 클록, PCB 리비전, 펌웨어 식별은 후속 확인 사항입니다.
- 참고: [STM32F103RB](https://www.st.com/en/microcontrollers-microprocessors/stm32f103rb.html), [RM0008](https://www.st.com/resource/en/reference_manual/cd00171190.pdf), [PyOCD 옵션](https://pyocd.io/docs/options.html).

## 변경 이력

| 날짜 | 변경 내용 | 기록자 |
|---|---|---|
| 2026-11-05 | 최초 일반 Cortex-M 수집 결과 등록 | Hoyneed 제공 기록 |
| 2026-11-05 | 15:57 전용 타깃 검증 결과 반영, 최신 템플릿 구조 적용 | Hoyneed 제공 기록 |
