소유자: **Hoyneed** · 관리 ID: **F103RB-Hoyneed-01**

수집 시각: **2026-11-05 15:44 KST**. 첨부된 RPi5_STM32_연결_정보.md의 실측 기록을 옮겼습니다. 재연결 시 USB 장치 번호와 포트명이 바뀔 수 있습니다. [[STM32 보드 등록 템플릿]]

## 보드와 연결 호스트

| 항목 | 수집 결과 | 근거 |
|---|---|---|
| 보드 / MCU | NUCLEO-F103RB / STM32F103RB | PyOCD 보드 식별, ST-LINK 볼륨 및 MCU 조회 |
| RPi | pi32 / aarch64 | hostname, uname -m |
| SSH | pi@100.92.169.70 | 수집 당시 접속 주소 |
| CPU | Arm Cortex-M3 r1p1 | CPUID 0x411FC231 |
| Flash / 페이지 | 128 KiB (131072 B) / 1024 B | st-info, Flash 크기 레지스터 |
| SRAM | 20 KiB (20480 B) | st-info |
| Device / Revision ID | 0x410 / 0x2003 | DBGMCU_IDCODE |
| 실행 상태 | 조회 전후 RUNNING | PyOCD attach |
| 조회 SWD 주파수 | 1 MHz | 접속 설정 (MCU 동작 클록 아님) |

MCU 실제 동작 클록, UART 배선·속도·송수신, 펌웨어 이름·버전은 **미확인**입니다. 쓰기·삭제·리셋·정지와 전체 Flash 덤프는 수행하지 않았습니다.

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
| 가상 COM | /dev/ttyACM0 (再연결 시 변경 가능) |
| 고정 식별용 경로 | /dev/serial/by-id/usb-STMicroelectronics_STM32_STLink_066AFF545052836687064157-if02 |
| 가상 저장장치 | /dev/sda · NODE_F103RB |
| 마운트 경로 | /media/pi/NODE_F103RB |

두 도구의 펌웨어 버전 문자열은 원문 그대로 보존했습니다. ST-LINK 저장장치 용량과 MCU Flash 용량은 별개이며 MCU UID와 ST-LINK 시리얼도 별도 식별자입니다.

## MCU에서 읽은 값

UID는 주소 증가 순서의 32비트 워드입니다.

| 주소 | 내용 | 값 |
|---|---|---|
| 0xE000ED00 | CPUID | 0x411FC231 |
| 0xE0042000 | DBGMCU_IDCODE | 0x20036410 |
| 0x1FFFF7E0 | Flash 크기 (16비트, KiB) | 128 |
| 0x1FFFF7E8 | UID 워드 0 | 0x066EFF50 |
| 0x1FFFF7EC | UID 워드 1 | 0x52498366 |
| 0x1FFFF7F0 | UID 워드 2 | 0x87104206 |
| 0x08000000 | 초기 SP | 0x20005000 |
| 0x08000004 | Reset 벡터 | 0x0800361D |

벡터 값만으로 정상 동작 여부나 펌웨어 버전을 판단하지 않습니다.

## 도구와 수집 방법

| 항목 | 결과 |
|---|---|
| st-info | v1.8.0 · 조회 성공 |
| PyOCD | 0.46.0 · 일반 Cortex-M 타깃으로 읽기 성공 |
| OpenOCD | /usr/bin/openocd 설치 확인 · 이번에 실행하지 않음 |
| 디버그 서버 | 수집 전후 OpenOCD, PyOCD GDB server, ST-LINK GDB server, st-util 없음 |
| 권한 | pi 계정 dialout / plugdev · sudo 없이 조회 성공 |

```bash
lsusb
pyocd list
st-info --probe --hot-plug
ls -l /dev/serial/by-id/
cat /media/pi/NODE_F103RB/DETAILS.TXT
```

이 환경에서 --hot-plug 지원을 확인했습니다. 메모리 조회의 PyOCD 세션 옵션은 target_override=cortex_m, connect_mode=attach, auto_unlock=false, resume_on_disconnect=false, no_config=true, frequency=1000000이었습니다.

PyOCD 탐색에서 보드 이름은 인식됐지만 stm32f103rb 전용 타깃은 사용 불가였고 타깃 목록에도 없었습니다. 일반 Cortex-M 읽기 성공이 Flash 프로그래밍 지원을 뜻하지 않습니다. 전용 타깃 팩 설치·인식은 후속 확인 사항입니다.

## 후속 확인과 변경 이력

- UART 송수신 및 baud rate, 실제 MCU 클록 확인
- 펌웨어 ELF/소스 커밋/버전 연결
- 보드 전용 PyOCD 타깃 지원 확인
- 2026-11-05: 최초 수집 결과 등록

참고: [STM32F103RB 제품 정보](https://www.st.com/en/microcontrollers-microprocessors/stm32f103rb.html), [RM0008](https://www.st.com/resource/en/reference_manual/cd00171190.pdf), [PyOCD 옵션](https://pyocd.io/docs/options.html).
