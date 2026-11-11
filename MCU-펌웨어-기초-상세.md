> - 작성일: 2026-10-30 · 수정일: 2026-11-11 (Edge 장치를 Jetson Nano에서 Raspberry Pi 5로 바꿈)
> - 바탕: 팀 정리 초안 `mcu 정리.md`(2026-10-30)를 검토해 보강했다(F103 주의점 · 프로젝트 연결 · 링크 정리).
> - 대상: MCU·펌웨어를 처음 접하는 팀원. 기준 장비는 보유한 STM32 NUCLEO-F103RB다.
> - 관련 문서: [보드·모듈 후보 비교](보드-모듈-후보-비교)

## 읽는 법

- 사양 숫자는 ST 공식 사양 기준이다.
- **(미확인)** 표시는 우리 보드나 Raspberry Pi 5에서 아직 직접 확인하지 않은 내용이다. 첫 주 실측 때 확인한다.
- 처음이라면 "한눈에 보는 핵심" → 2장(보유 장비) → 6장(펌웨어 개발) → 8장(프로젝트 연결) → 9장(실습 순서) 순서로 읽는다. 4장(PC 비교)과 7장(아두이노 비교)은 배경 지식이다.

## 한눈에 보는 핵심

1. **MCU(Microcontroller Unit)**는 CPU, 메모리, 제어용 주변장치를 하나의 칩에 통합한 소형 컴퓨터다.
2. **STM32**는 STMicroelectronics가 만드는 MCU 제품군이고, **NUCLEO-F103RB**는 STM32F103RB 칩을 실습하기 위한 *개발보드*다.
3. MCU의 **CPU·Flash·SRAM**은 PC의 CPU·저장장치·RAM과 기능적으로 대응하지만, 기술과 연결 구조는 다르다.
4. **GPIO·Timer·ADC·UART·DMA** 등은 MCU 내부의 하드웨어 *주변장치(Peripheral)*다. PC에도 비슷한 기능이 있지만 칩셋, Super I/O, EC, 별도 제어 IC 등에 나뉘어 있는 경우가 많다.
5. **펌웨어 개발**은 주로 C/C++로 MCU에서 실행할 프로그램을 작성하고 빌드해 MCU의 Flash에 기록하는 일이다. 회로를 바꾸는 일이 아니라, 이미 있는 주변장치를 레지스터로 설정하는 일이다.
6. **아두이노도 MCU 펌웨어 개발 플랫폼**이다. STM32만 레지스터나 타이머를 세밀하게 제어할 수 있는 것은 아니다. 차이는 *보드에 탑재된 MCU의 하드웨어 기능과 개발 도구*에 있다.
7. NUCLEO-F103RB는 **USB 케이블 하나**로 펌웨어 기록·디버깅(ST-LINK)과 UART 통신(가상 COM 포트)을 함께 쓴다.

---

## 1. MCU와 STM32의 관계

### 1.1 MCU의 정의

**MCU(Microcontroller Unit)**: 특정 전자기기를 제어하기 위해 CPU, 프로그램 저장 메모리, 작업 메모리, 각종 입출력·통신·타이밍 회로를 하나의 반도체 칩에 집적한 장치.

- **CPU**는 코드를 실행하고 계산·조건 판단을 담당한다.
- **메모리**는 펌웨어와 실행 중 필요한 데이터를 보관한다.
- **주변장치**는 센서 측정, 핀 입출력, 통신, 시간 측정 같은 일을 하드웨어로 처리한다.
- MCU는 **운영체제 없이(Bare-metal)** 동작하는 경우가 많고, 필요하면 **RTOS**를 사용할 수도 있다.

활용 예: 세탁기, 냉장고, 리모컨, 키보드, 마우스, 모터 제어기, 산업용 센서 장치 등. 단순한 손전등·온도 스위치처럼 MCU 없이도 구현할 수 있는 전자제품도 있다.

### 1.2 STM32 / Nucleo / Arduino / Raspberry Pi 구분

| 용어 | 정확한 의미 | 예시 |
|---|---|---|
| **MCU** | 제어 기능을 갖춘 칩의 종류 | STM32F103RB, ATmega328P, RA4M1 |
| **STM32** | ST사의 MCU 제품군 | STM32F1, F4, G4, H7 등 |
| **Nucleo** | STM32로 실험하도록 만든 개발보드 제품군 | NUCLEO-F103RB |
| **Arduino** | 여러 종류의 MCU 보드와 라이브러리·IDE를 포함하는 플랫폼 | Uno R3, Uno R4 |
| **Raspberry Pi 5** | Linux 실행이 가능한 소형 컴퓨터(SBC) | Raspberry Pi 5 |
| **Raspberry Pi Pico** | Linux SBC가 아닌 MCU 개발보드 | Pico / Pico 2 |

**주의:** ‘Arduino vs STM32’는 정확히 같은 범주끼리의 비교가 아니다. Arduino 보드 중에는 STM32 MCU를 사용하는 제품도 있다. 따라서 비교할 때는 **구체적인 보드/MCU 모델명**을 확인해야 한다.

### 1.3 센서와 MCU는 서로 다르다

- **센서:** 온도, 빛, 압력, 움직임 등 물리적 현상을 감지하는 장치.
- **MCU:** 센서·버튼 등의 입력을 읽고, 판단하고, 모터 드라이버·LED 등의 출력을 제어하는 장치.
- **액추에이터/구동기:** 모터, 밸브, 릴레이처럼 물리적으로 동작하는 요소.

예: `온도 센서 → MCU(온도 판단) → 모터 드라이버 → 팬`.

센서에 자체 디지털 처리 회로가 들어 있거나, 센서/MCU/통신 기능이 하나의 칩에 통합되기도 한다. 모든 제품에 별도 MCU 칩과 별도 센서 칩이 하나씩 필요한 것은 아니다.

---

## 2. 보유 장비: NUCLEO-F103RB

| 항목 | 내용 |
|---|---|
| 개발보드 | **NUCLEO-F103RB** (Nucleo-64 계열) |
| 탑재 MCU | **STM32F103RB** (보드에는 보통 STM32F103RBT6가 탑재됨) |
| CPU 코어 | **ARM Cortex-M3, 32비트** |
| CPU 최대 클록 | **72 MHz** (실제 동작 클록은 클록 설정에 따름 · 5.2절) |
| 프로그램용 Flash | **128 KB** |
| 작업용 SRAM | **20 KB** |
| ADC | **12비트 ADC 2개** (최대 16채널) |
| 타이머 | 고급 제어 TIM1 · 범용 TIM2~TIM4 · SysTick · 워치독 2개(IWDG · WWDG) |
| 통신 | **USART 3 · SPI 2 · I2C 2 · CAN(bxCAN) 1 · USB 1** |
| DMA | 7채널 |
| DAC | **없음** |
| 온보드 디버거 | **ST-LINK/V2-1** (별도 ST-LINK 구매 없이 시작 가능) |
| PC 연결 UART | **USART2(PA2/PA3)** = ST-LINK **가상 COM 포트** |
| 사용자 LED | **LD2, PA5** |
| 사용자 버튼 | **B1, PC13** |
| 확장 핀 | Arduino Uno V3 호환 헤더 · ST Morpho 헤더 |

### MCU 칩과 개발보드의 차이

- **STM32F103RB**: 코드를 실행하는 **반도체 칩**.
- **NUCLEO-F103RB**: STM32 칩 외에 전원·USB·디버거·버튼·LED·확장핀을 넣은 **실습용 기판**.
- **MB1136 Rev C 등**: 기판 설계/리비전 표기. 실제 보드의 리비전은 실물 인쇄를 확인한다.

### 보드의 USB 하나로 하는 일

보드의 USB 커넥터는 MCU가 아니라 **ST-LINK**에 연결돼 있다. PC나 Raspberry Pi 5에 꽂으면 세 기능이 함께 잡힌다.

| 기능 | PC·Raspberry Pi 5에서 보이는 모습 | 용도 |
|---|---|---|
| 디버거(ST-LINK) | STM32CubeIDE · OpenOCD 같은 도구가 사용 | 펌웨어 기록 · 중단점 디버깅 |
| 가상 COM 포트 | Windows `COMx` · Linux `/dev/ttyACM0` 등 | MCU의 USART2와 문자 송수신 |
| USB 드라이브 | `NODE_F103RB` 드라이브 | `.bin` 파일을 복사하면 기록됨(드래그앤드롭) |

MCU에 내장된 USB(PA11/PA12)는 이것과 **별개**다. 보드에 USB 커넥터로 연결돼 있지 않고 Morpho 헤더로만 나와 있다. 또 F103의 내장 USB는 **Full-speed 디바이스 전용**이라 USB 호스트로는 쓸 수 없다.

### CAN 주의 (F103 공통)

- MCU 안에 CAN 컨트롤러(bxCAN)가 있어도 CAN 버스에 바로 연결할 수는 없다. **CAN 트랜시버**(예: 3.3V용 SN65HVD230)가 필요하고, 버스 양 끝에 120Ω 종단저항이 필요하다.
- F103은 MCU 내장 USB와 CAN이 전용 SRAM(512 B)을 함께 쓴다. 그래서 **두 기능을 동시에 쓸 수 없다**. 기본 핀도 PA11/PA12로 겹친다(CAN은 PB8/PB9로 옮길 수 있다).
- Nucleo는 PC와 ST-LINK USB로 연결하므로, CAN을 쓰는 데 문제가 없다.

### 전기적 주의

- STM32F103RB는 **3.3V 계열** MCU다. 5V 허용(FT) 핀의 범위·조건은 데이터시트에서 확인한다(출처의 ST 제품 페이지).
- **산업용 24V 신호를 GPIO에 직접 연결하면 안 된다.** 레벨 변환·절연·보호 회로가 필요하다.
- GPIO 핀 하나의 전류는 절대 최대 정격이 25 mA다. 모터·릴레이는 드라이버나 트랜지스터를 거쳐 구동한다.
- 다른 보드(Raspberry Pi 5 등)와 UART 핀으로 직접 연결할 때는 신호 전압(3.3V)을 맞추고 **GND를 공통으로 묶는다**. USB로 연결하면 USB 케이블이 GND를 함께 잇는다.

---

## 3. STM32 MCU 내부 구조

아래는 학습용으로 단순화한 구조도다. 실제 내부 버스 구조와 모든 주변장치를 그대로 표현한 회로도는 아니다.

```mermaid
%%{init: {"themeVariables": {"lineColor": "#d9480f", "clusterBkg": "rgba(128,128,128,0.08)"}}}%%
flowchart TB
    subgraph MCU["STM32F103RB MCU"]
      CPU["CPU<br>ARM Cortex-M3"]
      FLASH["Flash<br>펌웨어 저장"]
      SRAM["SRAM<br>변수·버퍼 저장"]
      BUS["내부 버스<br>AHB / APB"]
      GPIO["GPIO<br>디지털 입출력"]
      TIMER["Timer / Counter / PWM"]
      ADC["ADC<br>아날로그 측정"]
      COMM["USART / SPI / I2C / CAN / USB"]
      DMA["DMA<br>데이터 전송"]
      NVIC["NVIC<br>인터럽트 관리"]
      CLOCK["RCC / Clock<br>클록 공급·설정"]
      CPU --- BUS
      FLASH --- BUS
      SRAM --- BUS
      BUS --- GPIO
      BUS --- TIMER
      BUS --- ADC
      BUS --- COMM
      BUS --- DMA
      NVIC --- CPU
      CLOCK --- BUS
    end
    GPIO --> IO["버튼 / LED / 드라이버"]
    ADC --> SENSOR["아날로그 센서"]
    COMM --> EXTERNAL["PC / 다른 MCU / 통신 장치"]
    linkStyle default stroke-width:2.5px
```

### 3.1 CPU, 메모리, 레지스터, 버스

| 구성요소 | MCU에서 하는 일 | 비유 |
|---|---|---|
| **CPU** | 프로그램 명령 실행, 연산, 분기 | 일하는 사람 |
| **Flash** | 전원을 꺼도 지워지지 않는 펌웨어 저장 | 프로그램 보관함 |
| **SRAM** | 실행 중 변수·스택·버퍼 저장, 전원 OFF 시 소멸 | 작업 책상 |
| **CPU 레지스터** | CPU 안의 아주 빠른 임시 저장 칸(R0~R15 등) | 손에 든 메모 |
| **주변장치 레지스터** | GPIO·Timer 등의 설정·상태를 담는 칸. 정해진 메모리 주소에 있다 | 제어판 스위치·상태표 |
| **Bus** | CPU·메모리·주변장치를 연결하는 내부 데이터 통로 | 이동 통로 |
| **Clock** | 디지털 회로의 동작 타이밍 기준 | 박자 |
| **RCC** | 클록 공급·리셋 설정(Reset and Clock Control) | 클록 배분 담당 |

**메모리 맵 I/O:** 주변장치 레지스터는 정해진 메모리 주소에 배치돼 있어서, 코드에서 변수처럼 읽고 쓴다. 예를 들어 `GPIOA->BSRR = (1U << 5);`는 GPIOA 포트의 BSRR 레지스터에 값을 써서 PA5를 HIGH로 만든다(6.4절). 펌웨어가 하드웨어를 "설정한다"는 말은 대부분 이런 레지스터에 값을 쓰는 일이다.

**72 MHz**는 초당 7,200만 *클록 주기*를 뜻하며, 정확히 초당 7,200만 개의 명령어를 실행한다는 뜻은 아니다.

---

## 4. MCU와 일반 PC 비교

### 4.1 CPU / Flash / SRAM

| 역할 | STM32F103RB | 일반 PC |
|---|---|---|
| 명령 실행 | Cortex-M3 CPU | Intel Core / AMD Ryzen 등 |
| 프로그램 장기 보관 | MCU 내장 Flash | SSD / HDD |
| 실행 중 작업 공간 | MCU 내장 **SRAM** | 메인 메모리 **DRAM** (DDR4/DDR5 등) |
| CPU 내부 고속 임시 저장 | CPU 레지스터, 일부 MCU는 캐시도 제공 | CPU 레지스터, L1/L2/L3 캐시(SRAM 기반) |
| 펌웨어 보관의 유사 사례 | MCU Flash에 펌웨어 기록 | 메인보드 UEFI/BIOS용 SPI NOR Flash |

**정확하게 구별할 점**

- MCU SRAM과 PC DDR RAM은 **역할은 비슷하지만 기술은 다르다**. PC의 DDR은 DRAM이고, SRAM은 주로 CPU 캐시 등에서 활용된다.
- STM32의 내장 Flash는 PC SSD와 모두 비휘발성이라는 공통점이 있지만, 용도와 메모리 구조가 다르다. MCU는 저장된 펌웨어를 내부 Flash에서 실행할 수 있다.
- 일반 PC는 OS가 파일·프로세스·가상 메모리 등을 관리하지만, MCU의 Bare-metal 펌웨어는 하드웨어 자원과 메모리를 직접 관리하는 비중이 크다.

### 4.2 GPIO·Timer 같은 주변장치가 PC에도 있을까?

**있다.** 다만 일반 PC에서는 CPU, 칩셋(PCH), Super I/O, 노트북의 Embedded Controller(EC), 전용 모니터링 IC 등에 나누어 구현되는 경우가 많다.

| MCU 기능 | PC에서 비슷한 기능을 맡는 하드웨어 | 사용 예 |
|---|---|---|
| GPIO | 칩셋/EC/Super I/O의 GPIO | 전원 버튼, 상태 LED |
| Timer / Counter | CPU 타이머, HPET, 각종 카운터 | 시간 측정, 이벤트 발생 |
| PWM | 메인보드 팬 제어 회로 | 4핀 팬 속도 제어 |
| ADC | 하드웨어 모니터링 IC 등 | 전압·온도 확인 |
| UART | 칩셋/별도 시리얼 제어기 | 디버그 시리얼 |
| I2C | SMBus/I2C 컨트롤러 | 센서, 일부 부품 정보 읽기 |
| DMA | 저장장치/네트워크 컨트롤러 등의 DMA | 장치와 메모리 사이 데이터 이동 |
| Watchdog | EC/칩셋/감시 회로 | 응답 없음 감지 후 복구 |
| RTC | 메인보드 RTC | 날짜와 시간 유지 |

**사례: PC 팬 제어**  
`온도 정보 → 팬 제어 회로 → PWM 신호 → 4핀 팬`  
팬의 회전수(Tachometer) 신호를 받아 다시 상태를 확인할 수 있다. STM32 타이머/PWM 실습과 원리상 연결되는 사례다.

차이점: PC에서는 이런 GPIO/타이머가 OS·드라이버·BIOS/UEFI에서 관리되거나 핀이 외부에 노출되지 않는 경우가 많다. Nucleo는 개발자가 MCU 주변장치를 직접 실습하도록 핀과 디버깅 기능을 제공한다.

---

## 5. 주변장치(Peripheral) 핵심 용어

### 5.1 입력·출력 관련

| 용어 | 의미 | 예시 |
|---|---|---|
| **Pin** | 칩 외부와 전기적으로 연결되는 단자 | PA5, PC13 |
| **GPIO** | 범용 디지털 입출력 핀 제어 | 버튼 감지, LED 켜기 |
| **Digital** | HIGH/LOW 등 이산적인 상태 | 스위치 ON/OFF |
| **Analog** | 연속적인 전압 등의 신호 | 0~3.3V 센서 출력 |
| **ADC** | 아날로그 전압 → 디지털 숫자 변환 | 전위차계/센서 측정 |
| **DAC** | 디지털 숫자 → 아날로그 신호 변환 | 일부 MCU의 아날로그 출력(※ F103RB 내장 DAC 없음) |
| **PWM** | 디지털 펄스의 ON 시간 비율 조절 | LED 밝기, 모터 제어용 신호 |
| **Input Capture** | 입력 이벤트가 발생한 순간 카운터 값 저장 | 펄스 폭/주기 측정 |

GPIO는 센서나 모터 자체가 아니다. MCU GPIO로 모터를 **직접** 구동하지 않고 드라이버/트랜지스터/보호회로를 거친다(2장 전기적 주의).

### 5.2 시간 제어: Clock → Timer → Counter → PWM

**Clock(클록)**: 전자회로의 타이밍 기준이 되는 주기적 신호.

**Counter(카운터)**: 클록이나 외부 펄스 등에 맞춰 숫자를 증가/감소시키는 회로.

**Timer(타이머)**: 카운터를 기반으로 일정 주기, 시점, 신호 폭, 이벤트 횟수 등을 측정하거나 생성하는 주변장치.

**PWM(Pulse Width Modulation)**: 일정 주기의 디지털 신호에서 HIGH 구간의 비율을 바꾸는 방식.

```text
PWM 예시 (개념도)
시간 →
25%  ┌─┐   ┌─┐   ┌─┐
     ─┘ └───┘ └───┘ └───

50%  ┌──┐  ┌──┐  ┌──┐
     ─┘  └──┘  └──┘  └──

75%  ┌───┐ ┌───┐ ┌───┐
     ─┘   └─┘   └─┘   └─
```

- **주파수(Frequency)**: 1초 동안 신호가 반복되는 횟수. 단위 Hz.
- **주기(Period)**: 한 번 반복되는 데 걸리는 시간. `주기 = 1 / 주파수`.
- **듀티비(Duty cycle)**: `HIGH 시간 / 전체 주기 × 100%`.
- **Prescaler(PSC)**: 타이머 입력 클록을 분주하여 카운터 증가 속도를 낮추는 값.
- **CNT**: 현재 카운터 값.
- **Auto-reload(ARR)**: 카운터가 반복되는 범위/주기를 정하는 값.
- **Capture/Compare(CCR)**: 카운터와 비교하거나 캡처된 값의 저장에 사용되는 레지스터.

**숫자 예시(업카운팅·PWM mode 1·단순화)**

- 타이머 입력 클록을 **72 MHz로 가정**한다.
- `PSC = 71` → 카운터 증가 주파수 `72 MHz / (71+1) = 1 MHz`.
- `ARR = 999` → PWM 주파수 `1 MHz / (999+1) = 1 kHz`.
- `CCR = 250` → 듀티비 `250 / 1000 = 25%`.

**실제 타이머 클록은 먼저 확인한다.**

- NUCLEO-F103RB에는 외부 크리스털이 기본으로 달려 있지 않다. 그래서 CubeMX 보드 기본 설정이 내부 클록(HSI) 기반 **64 MHz**로 잡히는 경우가 흔하다 **(미확인)**.
- 64 MHz라면 1 MHz를 얻기 위해 `PSC = 63`을 쓴다. `PSC = 71`을 그대로 쓰면 PWM은 약 889 Hz가 된다.
- F103의 TIM2~TIM4는 APB1, TIM1은 APB2 클록을 쓴다. APB 분주값이 1이 아니면 타이머 클록은 그 APB 클록의 2배가 된다.
- 실제 값은 STM32CubeMX의 **Clock Configuration** 탭에서 확인한다.

PWM은 디지털 신호이며 그 자체가 연속적인 아날로그 전압 출력은 아니다.

### 5.3 CPU의 일을 보조하는 회로

| 용어 | 의미 | 예시 |
|---|---|---|
| **Polling** | CPU가 상태를 반복 확인 | 센서 준비 여부 계속 읽기 |
| **Interrupt** | 특정 이벤트 때 CPU에 처리 요청 | 버튼 눌림, 데이터 수신 |
| **ISR** | 인터럽트 발생 시 실행되는 처리 함수 | UART 수신 완료 핸들러 |
| **NVIC** | ARM Cortex-M의 인터럽트 우선순위·활성화 관리 | 여러 인터럽트 중 처리 순서 결정 |
| **DMA** | CPU가 매 데이터 단위를 직접 복사하지 않아도 주변장치↔메모리 전송 수행 | ADC 결과를 SRAM 버퍼에 저장 |
| **Watchdog** | 프로그램 응답 이상 시 리셋 등을 유도하는 회로 | 무한 대기/멈춤 복구 |
| **RTC** | 날짜·시간 추적 회로 | 장비 시간 유지 |

예를 들어 10ms마다 ADC를 측정하도록 구성할 때:

```text
Timer가 10ms마다 이벤트 생성
           ↓
ADC가 아날로그 신호 측정
           ↓
DMA가 ADC 결과를 SRAM 버퍼로 이동
           ↓
CPU가 버퍼 값을 분석
           ↓
GPIO 경고 출력 / UART 상태 전송
```

DMA를 사용해도 CPU가 분석·설정·완료 처리 등에서 필요할 수 있다. Interrupt는 DMA와 경쟁하는 완전한 대체 기술이 아니라 함께 사용되기도 한다.

### 5.4 통신 주변장치

| 용어 | 설명 | 사용 예 |
|---|---|---|
| **UART/USART** | 직렬 송수신 통신 | PC와 로그 교환. Nucleo는 USART2가 가상 COM 포트 |
| **SPI** | 클록을 동반하는 동기식 직렬 통신 | 고속 센서·Flash |
| **I2C** | 보통 두 신호선(SCL/SDA)을 사용하는 통신 | 온도 센서, EEPROM |
| **CAN** | 여러 노드가 공유 버스로 통신 | 산업/자동차 제어망. F103RB = bxCAN 1개(CAN 2.0B) |
| **USB** | 표준화된 USB 장치/호스트 통신 | PC 주변장치. F103RB 내장 USB는 디바이스 전용 |
| **RS-485** | UART 신호를 차동 신호로 바꿔 먼 거리·여러 장치를 잇는 물리 규격 | 산업 장비. MCU에서는 UART + RS-485 트랜시버로 쓴다 |
| **Modbus RTU** | 주로 RS-485 위에서 쓰는 요청·응답 프로토콜(CRC로 오류 검사) | 산업용 I/O 모듈(보드 후보 B·C. D는 Ethernet 위 Modbus TCP) |

주의: **CAN 컨트롤러와 CAN 트랜시버는 별개**다(2장 CAN 주의). RS-485도 트랜시버가 필요하다. USB는 MCU의 지원 기능과 개발보드에 실제 연결된 커넥터/회로를 구분해야 한다.

---

## 6. 펌웨어 개발이란?

### 6.1 정확한 의미

**펌웨어(Firmware)**는 MCU 같은 장치의 동작을 직접 제어하는 소프트웨어를 말한다. **펌웨어 개발**은 이 프로그램을 작성·빌드·기록·디버깅하는 일이다.

MCU를 **물리적으로 재설계**하는 것이 아니라, MCU에 이미 있는 하드웨어 자원과 레지스터의 설정을 프로그램으로 제어한다.

- **주 사용 언어:** C, C++
- **그 외:** Assembly, Rust 등. MicroPython은 F103RB급(SRAM 20 KB)에서는 현실적이지 않다.
- **실행 장소:** PC가 아니라 **STM32 MCU의 CPU**
- **OS:** 반드시 필요하지 않다. Bare-metal 또는 FreeRTOS 같은 RTOS 환경을 고를 수 있다.

### 6.2 개발 흐름

```mermaid
%%{init: {"themeVariables": {"lineColor": "#d9480f", "clusterBkg": "rgba(128,128,128,0.08)"}}}%%
flowchart TD
    A["PC에서 C/C++ 코드 작성<br>STM32CubeIDE 등"] --> B["MCU용 컴파일·링크<br>.o / .elf 생성, 필요 시 .bin / .hex"]
    B --> C["ST-LINK를 이용한 기록(Flashing)"]
    C --> D["STM32 내부 Flash에 펌웨어 저장"]
    D --> E["전원 인가 또는 리셋 후 MCU가 프로그램 실행"]
    E --> F["디버깅/로그 확인 → 수정·재기록"]
    F --> A
    linkStyle default stroke-width:2.5px
```

STM32는 전원을 껐다 켜도 내장 Flash의 펌웨어가 유지된다. 전원이 들어오면 부트 설정과 초기화 과정을 거쳐 프로그램이 실행된다.

**기록(Flashing) 방법** — 보드에 ST-LINK가 있어 세 가지 길이 있다.

| 방법 | 어디서 | 특징 |
|---|---|---|
| STM32CubeIDE Run/Debug | PC | 가장 쉽다. 중단점·변수 보기까지 된다 |
| 드래그앤드롭 | PC · Raspberry Pi 5(미확인) | `NODE_F103RB` 드라이브에 `.bin`을 복사하면 기록된다. 별도 도구가 필요 없다 |
| OpenOCD 등 명령줄 도구 | PC · Raspberry Pi 5(미확인) | 스크립트로 자동화할 수 있다. Agent의 펌웨어 배포 Tool 후보(8.1절) |

### 6.3 NUCLEO-F103RB: LED 점멸 예제 (HAL)

```c
// STM32Cube 도구가 생성한 프로젝트를 전제로 한 main() 핵심 부분.
// HAL_Init, SystemClock_Config, MX_GPIO_Init 함수 및
// PA5 출력 설정이 프로젝트에 준비돼 있어야 한다.

int main(void)
{
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();

    while (1)
    {
        HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_5);  // LD2 (PA5) 반전
        HAL_Delay(500);                         // 약 500ms 대기
    }
}
```

- **HAL**: ST에서 제공하는 하드웨어 제어 C 라이브러리. 내부적으로 레지스터를 설정한다.
- **`while (1)`**: MCU가 계속 동작하도록 반복한다.
- **`HAL_GPIO_TogglePin()`**: 지정한 GPIO 출력 상태를 반전한다.
- **`HAL_Delay(500)`**: HAL 타임베이스 기준으로 지연을 수행한다.

**이 코드는 전체 `main.c` 파일이 아닌 핵심 예시**다. 생성된 프로젝트의 초기화 설정과 함수 정의가 필요하다. CubeMX에서 보드를 NUCLEO-F103RB로 고르면 PA5에 `LD2` 이름이 붙어, `LD2_GPIO_Port`·`LD2_Pin`으로도 쓸 수 있다.

### 6.4 레지스터 직접 제어와 HAL의 차이

동일한 PA5 출력을 HIGH로 설정하는 코드(해당 GPIO가 이미 출력으로 초기화되어 있다고 가정):

```c
// HAL 방식
HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET);

// STM32F103RB 레지스터 직접 제어 방식
GPIOA->BSRR = (1U << 5);
```

- **HAL:** 함수 호출로 기능을 이해하고 개발하기 좋다.
- **LL(Low Layer):** 주변장치에 더 가까운 API를 제공한다.
- **레지스터 직접 접근:** MCU의 제어 레지스터 비트 등을 더 직접적으로 다룬다(3.1절 메모리 맵 I/O).
- **CMSIS:** ARM Cortex-M 프로세서 공통 인터페이스와 디바이스 헤더 등을 제공한다.

하드웨어가 제공하지 않는 기능을 레지스터 설정만으로 새로 만들 수는 없다. 레지스터 설정은 **존재하는 회로의 동작 방식을 바꾸는 것**이다. 다만 GPIO를 코드로 빠르게 켜고 꺼서 통신을 흉내 내는 방법(bit-banging)은 있다. 이때는 CPU 시간을 쓰고 정확도에 한계가 있다.

---

## 7. Arduino와 STM32 개발 비교

### 7.1 비교할 때 기준을 맞추기

| 항목 | Arduino Uno R3 | NUCLEO-F103RB | Arduino Uno R4 Minima |
|---|---:|---:|---:|
| 한 줄 요약 | 8비트 입문용 · 단순 제어 | 32비트 · 주변장치 풍부 · 우리 보유 | 아두이노 생태계 + 32비트 성능 |
| MCU | ATmega328P | STM32F103RB | Renesas RA4M1 |
| CPU | 8비트 AVR | 32비트 Cortex-M3 | 32비트 Cortex-M4 |
| 클록 | 16 MHz | 최대 72 MHz | 48 MHz |
| SRAM | 2 KB | 20 KB | 32 KB |
| Flash | 32 KB | 128 KB | 256 KB |
| 하드웨어 DMA | 없음 | 있음 | 있음 |
| MCU 내부 CAN 컨트롤러 | 없음 | 있음 | 있음 |

※ 비교 수치는 각 보드에 탑재된 MCU 기준이다. 외부 커넥터/트랜시버/드라이버까지 갖추었다는 뜻은 아니다. Uno R4를 보면 **아두이노 = 무조건 성능이 낮다**는 인식이 틀렸음을 알 수 있다.

### 7.2 아두이노에서도 저수준 개발이 가능하다

```cpp
// Arduino Uno R3: 일반 API
pinMode(13, OUTPUT);
digitalWrite(13, HIGH);

// 같은 Uno R3의 ATmega328P 레지스터 직접 제어
DDRB  |= (1 << DDB5);     // PB5 출력
PORTB |= (1 << PORTB5);   // PB5 HIGH
```

Arduino 개발도 MCU에서 실행되는 펌웨어 개발이다. Arduino 라이브러리를 쓰면 복잡한 설정을 감추고 빠르게 동작을 구현하기 쉽고, 필요하면 MCU별 레지스터 직접 접근도 가능하다.

**따라서 실제 차이는** (1) 탑재 MCU의 하드웨어 기능, (2) 라이브러리·IDE·디버거 지원, (3) 프로젝트가 요구하는 정확도·실시간성·자원 제약 등에 있다.

### 7.3 MCU 개발 vs Linux 컴퓨터 개발

- **STM32/Arduino MCU:** 전원을 켜면 MCU 펌웨어를 실행하고 센서·모터·핀을 제어하는 데 적합.
- **일반 Raspberry Pi:** Linux 위에서 Python/C++ 애플리케이션, 네트워크 서비스, 로그 처리, 대시보드 등을 실행하는 데 적합. 우리 프로젝트의 Edge 장치다(Raspberry Pi 5).
- **Jetson Nano:** Linux 기반으로 영상 처리/경량 Edge AI 같은 역할에 활용 가능.

실제 시스템은 두 계층을 함께 사용하는 경우가 많다.

---

## 8. 우리 프로젝트에 연결하기

STM32는 Agent가 다루는 **현장 장비 중 하나**다. 실제 현장 장비를 처음부터 바로 다루기는 부담이 커서, STM32에 장비처럼 동작하는 펌웨어를 올려 대신 쓴다. Raspberry Pi 5와 서버 LLM은 이 장비의 상태 수집·진단·테스트를 돕는다. AI는 진단과 작업 계획 초안을 맡고, 장비 상태를 바꾸는 실행은 Raspberry Pi 5의 검증과 사용자 승인을 거친다. 주제와 구성은 바뀔 수 있다.

```mermaid
%%{init: {"themeVariables": {"lineColor": "#d9480f", "clusterBkg": "rgba(128,128,128,0.08)"}}}%%
flowchart TD
    subgraph FIELD["현장 장비"]
      S["센서 / 버튼 / 모의 오류 입력"] --> M["STM32F103RB<br>장비처럼 동작하는 펌웨어<br>상태 코드 · 명령 처리"]
      X["추가 장비 1종<br>Modbus 모듈 · CAN 세트 등"]
    end
    M <-->|"USB 1개: 가상 COM 포트 + ST-LINK"| E["Raspberry Pi 5<br>장비 연결 · 로그 수집 · 이상 감지<br>명령 검증 · 펌웨어 배포 · 테스트"]
    X <-->|"RS-485 · CAN · Ethernet"| E
    E <-->|"네트워크 API"| A["서버 LLM<br>매뉴얼 기반 진단 · 작업 계획 초안"]
    U["사용자<br>결과 검수 · 실행 승인"] --> E
    A --> U
    linkStyle default stroke-width:2.5px
```

### 8.1 Agent가 STM32로 하는 일

| 작업 | 경로 | 상태 |
|---|---|---|
| 상태·로그 수집 | USART2 → 가상 COM 포트 → Raspberry Pi 5 | Pi 5에서 미확인 |
| 명령 전달·결과 확인 | 같은 UART · 승인된 명령 목록만 | 메시지 형식 미정 |
| 펌웨어 배포 | 드래그앤드롭(`NODE_F103RB`) 또는 OpenOCD | Pi 5에서 미확인 |
| 디버깅 | OpenOCD + GDB(중단점 · 메모리 읽기) | Pi 5에서 미확인 |
| GPIO·주변장치 테스트 | 테스트용 펌웨어 기록 → UART로 결과 보고 | 9장 실습 뒤 |

### 8.2 MVP 시나리오 예시

1. STM32가 100ms 간격으로 아날로그 센서 또는 가변저항 값을 읽는다.
2. STM32가 현재 값, 오류 코드, 동작 상태를 UART(가상 COM 포트)로 보낸다.
3. Raspberry Pi 5 프로그램이 로그를 저장하고 임계치 초과를 감지한다.
4. AI가 사전에 등록된 장비 설명서/점검 절차를 참고해 원인 후보와 점검 명령 **초안**을 제시한다.
5. 사용자가 명령을 검수·승인하면 제한된 명령 집합으로 STM32에 요청한다.
6. STM32가 유효한 명령인지 검사하고 실행 결과를 다시 보낸다.
7. (확장) Agent가 테스트용 펌웨어를 STM32에 기록하고, UART 결과로 통과·실패를 판정한다.

### 8.3 역할 분리

| 구성 | 담당 역할 |
|---|---|
| STM32 펌웨어(현장 장비 역할) | 장비 흉내: 센서 수집, 장치 제어, 상태·오류 코드, 명령 처리, 통신 |
| Raspberry Pi 5(Edge) 프로그램 | 장비 연결, 데이터 축적, 모니터링, 간단한 이상 감지, 명령 검증, 펌웨어 배포·테스트 실행 |
| 서버 LLM | 매뉴얼/규칙 기반 진단 보조, 복잡한 절차 설명, 명령 초안 |
| 사용자 | 실행 승인, 점검 결과 검수 |

**안전 설계 원칙:** AI가 생성한 자유 형식 코드나 명령을 장비에 무검증으로 보내지 않는다. 승인된 명령 목록·파라미터 범위 검사·타임아웃은 AI와 별도로 Raspberry Pi 5(Agent) 쪽에 둔다. 실제 현장 장비는 내부 펌웨어를 우리가 고칠 수 없는 경우가 많기 때문이다. STM32 펌웨어에는 실제 장비처럼 비상 정지·워치독(5.3절) 같은 장비 쪽 보호도 넣는다. 초기 실습은 저전압 LED·버튼·가변저항 등으로 시작한다.

### 8.4 추가 장비와 함께 쓸 때

추가 장비 1종은 [보드·모듈 후보 비교](보드-모듈-후보-비교)에서 고른다. 고른 장비에 따라 STM32의 위치가 달라진다.

| 추가 장비(후보) | STM32와의 관계 |
|---|---|
| H. CAN 실험 세트 | STM32 bxCAN + SN65HVD230 ↔ CAN 버스 ↔ USB-CAN-A ↔ Raspberry Pi 5. STM32가 CAN 노드가 된다. 120Ω 종단저항은 모듈 내장 여부 확인 |
| B·C. Modbus RTU 모듈(RS485) | Raspberry Pi 5가 USB-RS485로 모듈을 직접 다룬다. STM32는 별도 장비로 남는다. 필요하면 STM32에 RS-485 트랜시버를 달아 Modbus RTU 장치로 만들 수도 있다 |
| D. Modbus PoE ETH 모듈 | Raspberry Pi 5가 Ethernet(Modbus TCP)으로 직접 다룬다. STM32는 별도 장비로 남는다 |

장비가 정해지면 이 절을 구체화한다.

---

## 9. 처음 시작할 때의 실습 순서

실제 공부는 [STM32 입문 강의 몰아보기 | ARM, GPIO, ADC, UART까지 한 번에](https://www.youtube.com/watch?v=XOsyrZGZtR8)(인사이드 임베디드)를 기반으로 진행할 예정이다(영상 정리는 따로 올린다). 아래 표는 참고용 실습 예시다.

| 단계 | 실습 | 함께 배우는 개념 | 결과 확인 |
|---|---|---|---|
| 1 | LD2 LED 500ms 점멸 | Flash, CPU, GPIO, HAL | LED가 주기적으로 켜지고 꺼짐 |
| 2 | B1 버튼으로 LED 토글 | 디지털 입력, Polling | 버튼 입력 반응 |
| 3 | 버튼 인터럽트 실습 | EXTI, NVIC, ISR | 이벤트 기반 처리 |
| 4 | UART로 상태 메시지 전송 | USART2(가상 COM 포트), Baud rate | PC 터미널(Tera Term·PuTTY 등)에서 문자열 확인 |
| 5 | ADC로 가변저항 측정 | Analog/ADC, 샘플링 | 숫자 변화 확인 |
| 6 | Timer로 주기 측정 및 PWM | PSC, CNT, ARR, CCR, 클록 설정 | LED 밝기/출력 파형 변화 |
| 7 | Timer + ADC + DMA | 주변장치 연계, 버퍼 | CPU 반복 복사 없이 값 수집 |
| 8 | PC·Raspberry Pi 5 Python과 명령·상태 통신 | 프로토콜, 오류 처리, pyserial | 장비 점검 MVP 연결 |
| 9 | Raspberry Pi 5에서 펌웨어 기록 | 드래그앤드롭·OpenOCD, 배포 자동화 | 기록 뒤 LED 동작 변화 |

**가장 먼저 할 일:** STM32CubeIDE/STM32CubeMX에서 `NUCLEO-F103RB`를 선택해 프로젝트를 만든다. Clock Configuration 탭에서 실제 SYSCLK·타이머 클록을 확인하고, **LD2(PA5) 점멸**부터 확인한다. 이후 B1(PC13), UART, ADC 순으로 넓힌다. 디버깅은 보드에 내장된 ST-LINK를 쓴다.

---

## 10. 용어 미니 사전

| 용어 | 한 줄 정의 |
|---|---|
| MCU | CPU·메모리·제어 주변장치를 통합한 마이크로컨트롤러 |
| SoC | 다양한 시스템 기능을 하나의 칩에 통합한 반도체(범주가 MCU와 일부 겹침) |
| SBC | CPU·RAM·입출력 등이 탑재된 소형 단일 기판 컴퓨터 |
| Firmware | 장치 내부에서 하드웨어 동작을 담당하는 소프트웨어 |
| Bare-metal | 일반 OS 없이 하드웨어 위에서 직접 펌웨어를 실행하는 개발 방식 |
| RTOS | 임베디드 시스템의 태스크·시점 관리에 중점을 둔 운영체제 |
| Peripheral | GPIO, UART, ADC 등 CPU 외 하드웨어 기능 블록 |
| GPIO | 범용 디지털 입출력 |
| ADC | 아날로그→디지털 변환기 |
| DAC | 디지털→아날로그 변환기 |
| Timer | 시간·횟수·출력 이벤트를 관리하는 하드웨어 |
| Counter | 펄스나 기준 클록에 맞춰 숫자를 세는 회로 |
| PSC | 타이머 입력 클록을 나누는 값 |
| ARR | 타이머 카운터의 반복 주기 결정 값 |
| CCR | 비교값 설정 또는 입력 캡처값 보관용 레지스터 |
| PWM | ON 시간 비율을 조절하는 주기적인 디지털 펄스 |
| HSI / HSE | MCU 내부 클록 / 외부 클록(크리스털 등) |
| Interrupt | 사건 발생 시 CPU에 처리 요청하는 구조 |
| ISR | 인터럽트 처리 함수 |
| NVIC | Cortex-M 인터럽트 우선순위·활성화 컨트롤러 |
| DMA | CPU 개입을 줄여 장치와 메모리 간 데이터를 전송하는 하드웨어 |
| UART/USART | 직렬 데이터 송수신 하드웨어 |
| 가상 COM 포트(VCP) | USB로 연결된 UART. Windows는 `COMx`, Linux는 `/dev/ttyACM0` 등으로 보인다 |
| SPI / I2C | 센서·메모리 등의 주변장치와 통신하는 인터페이스 |
| CAN | 여러 제어 장치가 공유하는 통신 버스/프로토콜 |
| RS-485 | 차동 신호로 먼 거리·여러 장치를 잇는 물리 규격 |
| Modbus RTU | 주로 RS-485 위에서 쓰는 산업용 요청·응답 프로토콜 |
| 트랜시버 | 컨트롤러의 신호를 버스의 전기 신호로 바꾸는 칩(CAN·RS-485 등) |
| HAL | 제조사가 제공하는 하드웨어 추상화용 API |
| LL | 주변장치를 상대적으로 낮은 수준에서 제어하는 라이브러리 |
| CPU 레지스터 | CPU 안의 아주 빠른 임시 저장 칸 |
| 주변장치 레지스터 | 주변장치의 설정·상태를 담는 칸(정해진 메모리 주소) |
| 메모리 맵 I/O | 주변장치 레지스터를 메모리 주소로 읽고 쓰는 방식 |
| ST-LINK | STM32를 프로그래밍·디버깅하는 장치 |
| OpenOCD | ST-LINK 같은 디버거로 기록·디버깅하는 오픈소스 명령줄 도구 |
| Flashing | 빌드한 펌웨어를 MCU의 비휘발성 메모리에 기록하는 과정 |

---

## 마지막 정리

**MCU는 전자기기를 제어하기 위한 소형 컴퓨터이고, STM32는 그 MCU의 한 제품군이다.** STM32 펌웨어 개발자는 C/C++ 등으로 MCU의 동작을 정의하고 GPIO·Timer·ADC·통신 등의 주변장치를 레지스터로 설정한다. 보유한 NUCLEO-F103RB로 이 과정을 실습한 뒤, USB 하나로 Raspberry Pi 5와 연결해 상태 수집·펌웨어 배포·테스트를 붙이면 팀 프로젝트의 기초 시스템이 된다.

## 확인할 것 (첫 주 실측 후보)

- [ ] CubeMX에서 NUCLEO-F103RB 기본 클록이 64 MHz(HSI)인지 72 MHz인지
- [ ] Raspberry Pi 5에서 가상 COM 포트(`/dev/ttyACM0` 등)가 잡히는지
- [ ] Raspberry Pi 5에서 펌웨어 기록이 되는지 (드래그앤드롭 · OpenOCD)
- [ ] (H 선택 시) Raspberry Pi 5에서 USB-CAN-A를 쓰는 방식

## 출처

- [ST — NUCLEO-F103RB 개발보드](https://www.st.com/en/evaluation-tools/nucleo-f103rb.html): 문서 탭에 사용자 매뉴얼(UM1724)·회로도
- [ST — STM32F103RB MCU](https://www.st.com/en/microcontrollers-microprocessors/stm32f103rb.html): 문서 탭에 데이터시트(DS5319)·레퍼런스 매뉴얼(RM0008)
- [ST — STM32CubeIDE](https://www.st.com/en/development-tools/stm32cubeide.html)
- [ST — STM32CubeMX](https://www.st.com/en/development-tools/stm32cubemx.html)
- [Arduino — Uno R4 Minima](https://docs.arduino.cc/hardware/uno-r4-minima/)
- [Arduino — Uno R3](https://docs.arduino.cc/hardware/uno-rev3/)
- [STM32duino — Arduino Core for STM32](https://github.com/stm32duino/Arduino_Core_STM32)
- [OpenOCD](https://openocd.org/)

링크 확인(2026-10-30): Arduino·GitHub·OpenOCD 페이지는 접속을 확인했다. ST 페이지는 자동 접속이 막혀 확인하지 못했다. 초안에 있던 PDF 직접 링크(UM1724·RM0008)는 주소가 맞는지 확인할 수 없어 제품 페이지로 대신했다.
