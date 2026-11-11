> - 작성일: 2026-11-01
> - 바탕: 인사이드 임베디드 「STM32 입문 강의 몰아보기」의 첫 챕터 "ARM이란?"(0:00\~13:32). 강의 내용을 처음 공부하는 사람 기준으로 풀어 쓰고, 정의·비유·예시를 보탰다.
> - 대상: MCU를 처음 공부하는 팀원. 강의 칩은 **STM32F767**(Cortex-M7), 우리 보드는 **NUCLEO-F103RB**(STM32F103RB · Cortex-M3)다. 둘이 다른 점은 4장에 모았다.
> - 관련 문서: [MCU 펌웨어 기초](MCU-펌웨어-기초) · [MCU 펌웨어 기초 상세](MCU-펌웨어-기초-상세)

## 읽는 법

- 1장(ARM과 STM32의 관계) → 2장(내부 구조도) → 3장(구성요소별 정의·비유·예시) 순서로 읽는다. 4장은 강의 칩과 우리 보드의 차이, 5장은 문서 읽는 법이다.
- 1.1·1.3의 자세한 내용(반도체 회사 형태, Cortex-M 라인업, STM32 이름 읽기)은 [구조와 ARM 상세](STM32-입문-1-구조와-ARM-상세)에 있다. 처음 읽을 때는 건너뛰어도 된다.
- 3장의 각 구성요소에서 **강의에서** 줄은 강의 설명을 옮긴 것이다. 정의·비유·예시는 이해를 돕기 위해 이 문서가 보탠 것이다.
- 사양 숫자는 ST 공식 사양 기준이다.

## 강의 구간 안내

| 영상 위치 | 내용 | 이 문서 |
|---|---|---|
| [0:00](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=0s) | MCU란? 주변장치를 칩 하나에 묶은 것 | 2장 |
| [0:39](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=39s) | MCU 그림: ARM 코어 + 주변장치 + 버스 | 2장 |
| [1:10](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=70s) | ARM은 코어를, ST는 MCU를 만든다 | 1.1 |
| [2:01](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=121s) | 버스와 클록 동기화 | 3.2 |
| [2:45](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=165s) | Cortex-A·R·M 세 계열 | 1.2 |
| [4:44](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=284s) | Cortex-M 라인업 · F7을 고른 이유 · MHz의 뜻 | 1.3 |
| [6:18](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=378s) | 데이터시트·레퍼런스 매뉴얼 읽는 법 | 5장 |
| [8:27](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=507s) | F7 블록 다이어그램(데이터시트 20쪽) | 2장 · 5장 |
| [9:28](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=568s) | AHB1·APB2·APB1 버스와 주파수 | 3.2 |
| [11:50](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=710s) | 버스 구조 다시 정리(메모리 제어기 · APB 브리지) | 3.2 · 3.3 |
| [13:32](https://www.youtube.com/watch?v=XOsyrZGZtR8&t=812s) | 다음 챕터: LED 켜고 끄기(GPIO) | — |

## 한눈에 보는 핵심

1. **MCU**는 CPU·메모리·주변장치(GPIO·타이머·ADC·통신 등)를 칩 하나에 넣은 작은 컴퓨터다. 강의는 이 중 **주변장치를 다루는 법**에 집중한다.
2. **ARM은 CPU 코어를 설계**해 라이선스로 팔고, **ST는 그 코어에 메모리·주변장치를 붙여 STM32 칩을 만들어 판다.** 그래서 같은 Cortex-M7 코어가 다른 회사 MCU에도 들어간다.
3. ARM 코어는 **Cortex-A**(고성능·운영체제), **Cortex-R**(실시간), **Cortex-M**(MCU·저전력) 세 계열이다. STM32 MCU는 Cortex-M을 쓴다(Linux용 STM32MP 시리즈만 예외로 Cortex-A).
4. CPU와 주변장치는 **버스**로 데이터를 주고받고, 모든 전송은 **클록** 박자에 맞춰 일어난다. 클록이 빠를수록 전송도 빠르다.
5. 버스는 빠른 **AHB**와 느린 **APB2·APB1**로 나뉜다. 주변장치마다 붙은 버스가 다르므로, 타이머·UART를 설정할 때는 **그 버스의 클록**에서 출발해 계산한다.
6. 볼 문서는 **데이터시트**(전기 특성·핀·블록 다이어그램)와 **레퍼런스 매뉴얼**(주변장치·레지스터)이다. 강의는 배운 주변장치의 장만 골라 정독하라고 권한다.
7. 강의 칩 F767과 우리 F103RB는 코어·클록·버스 배치가 다르다. 특히 **GPIO가 붙은 버스가 다르다**(F767 = AHB1, F103 = APB2).

---

## 1. ARM과 STM32의 관계

### 1.1 ARM과 ST의 역할

- **ARM**은 CPU 코어 설계도를 만들어 칩 회사에 라이선스로 판다. 칩을 직접 생산하지는 않는다.
- **ST**(STMicroelectronics)는 ARM 코어에 메모리·주변장치를 붙여 STM32 칩을 설계하고, 주로 자체 공장(팹)에서 생산해 판다.
- **ARM 코어 = MCU 안의 CPU 부분**이다. 정확히는 CPU에 바로 붙는 NVIC·디버그 회로 등도 포함한다(2장 그림의 안쪽 상자).
- 같은 Cortex-M7 코어가 NXP 같은 다른 회사 MCU에도 들어간다. 코어 쪽 지식(명령어·NVIC 등)은 회사를 바꿔도 통하고, 주변장치 레지스터는 회사마다 다르다.
- **강의에서(1:10):** ARM은 코어를 만드는 회사이고, ST는 ARM 코어와 주변장치를 한 번에 설계한 MCU(STM32 시리즈)를 판다. 강의는 코어 자체가 아니라 코어에 연결된 주변장치를 다룬다.

> 자세히: ARM 코어에 들어 있는 것, 팹리스·파운드리·IDM의 차이, 삼성전자·TSMC 같은 실제 회사의 위치는 [구조와 ARM 상세 1·2장](STM32-입문-1-구조와-ARM-상세)에 있다.

### 1.2 ARM 코어의 세 계열: Cortex-A · R · M

| 계열 | 정의 | 비유 | 예시 |
|---|---|---|---|
| **Cortex-A** (Application) | 고성능 코어. 여러 코어(멀티코어)로 Linux·Android 같은 운영체제를 돌린다 | 많이 싣고 힘센 **대형 트럭** | 스마트폰·태블릿 · 팀이 테스트한 **Jetson Nano**(Cortex-A57 4코어)·**Raspberry Pi 5**(Cortex-A76 4코어) |
| **Cortex-R** (Real-time) | 정해진 시간 안에 반드시 응답해야 하는 일을 위한 고성능 코어 | 늦으면 안 되는 **구급차** | 의료기기 · 항공우주 · 자동차 제어 |
| **Cortex-M** (Microcontroller) | MCU용 코어. 작고 전력을 적게 쓰고 값이 싸다. 상위 모델은 실시간 처리도 한다 | 작고 연비 좋은 **스쿠터** | STM32 MCU 전체 · 가전 · 센서 · 모터 제어기 |

- **"실시간"은 "빠르다"가 아니라 "늦지 않는다"는 뜻이다.** 예: 에어백 제어는 평균적으로 빠른 것보다 *매번* 정해진 시간 안에 반응하는 것이 중요하다.
- **강의에서(2:45):** A는 스마트폰·태블릿·PC용 고성능 멀티코어, R은 실시간 처리용(의료기기·항공우주·자동차), M은 MCU 기반 임베디드용 초저전력 계열이다. 임베디드 업계에서 가장 널리 쓰는 것은 M 계열이다.

### 1.3 Cortex-M 안의 등급

- Cortex-M도 M0·M3·M4·M33·M7 등 여러 코어로 나뉘고, STM32 시리즈마다 쓰는 코어가 다르다. 강의 F767은 고성능 **Cortex-M7**, 우리 F103RB는 기본형 **Cortex-M3**다.
- **강의에서(4:44):** 기능이 많은 F7(M7)을 먼저 익히면 하위 계열이 쉬워져서 골랐다. 전동킥보드의 BLDC 모터(브러시 없는 모터)와 FOC 제어(효율적인 모터 제어 방식)는 M4급으로도 충분하다.

> 자세히: Cortex-M 라인업과 STM32 시리즈 대응표, STM32 이름 읽는 법("32"의 뜻 포함)은 [구조와 ARM 상세 3·4장](STM32-입문-1-구조와-ARM-상세#3-cortex-m-라인업과-stm32-시리즈)에 있다.

---

## <a name="part-map"></a>2. STM32 MCU 내부 구조 (강의 F767 기준)

아래는 강의 그림(0:39)과 데이터시트 블록 다이어그램 설명(8:27\~13:32)을 학습용으로 단순화한 구조도다. 실제 칩의 버스는 더 복잡하다(여러 버스를 교통정리하는 버스 매트릭스, 여러 갈래의 AHB 등). 우리 F103RB 구조도는 [MCU 펌웨어 기초 상세 3장](MCU-펌웨어-기초-상세#3-stm32-mcu-내부-구조)에 있다.

**상자를 누르면 3장의 해당 설명으로 이동한다.** 메모리 상자와 타이머·USART 상자는 글자마다 링크가 따로 있다.

```mermaid
%%{init: {"themeVariables": {"lineColor": "#d9480f", "clusterBkg": "rgba(128,128,128,0.08)"}}}%%
flowchart TB
    subgraph MCU["STM32F767 MCU: ST가 설계·판매하는 칩"]
      subgraph CORE["Cortex-M7 코어: ARM이 설계"]
        CPU["CPU<br>명령 실행·계산"]
        NVIC["NVIC<br>인터럽트 관리"]
        DBG["디버그 회로<br>JTAG / SWD"]
      end
      AHB["AHB 버스 (AHB1)<br>최대 216 MHz"]
      MEM["메모리<br><a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-flash'>Flash</a> = 펌웨어 · <a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-sram'>SRAM</a> = 변수"]
      GPIO["GPIO<br>디지털 입출력"]
      BRIDGE["AHB/APB 브리지<br>버스 갈림길"]
      APB2["APB2 버스<br>최대 108 MHz"]
      APB1["APB1 버스<br>최대 54 MHz"]
      P2["<a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-timer'>TIM1 · TIM8 (고급 타이머)</a><br><a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-uart'>USART1</a> · <a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-adc'>ADC</a>"]
      P1["<a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-timer'>그 밖의 타이머</a><br><a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-uart'>USART2 · USART3</a> · <a href='https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-i2c'>I2C</a>"]
      RCC["RCC<br>클록 생성·분배"]
      NVIC --- CPU
      CPU --- AHB
      AHB --- MEM
      AHB --- GPIO
      AHB --- BRIDGE
      BRIDGE --- APB2
      BRIDGE --- APB1
      APB2 --- P2
      APB1 --- P1
      RCC -.->|박자| AHB
      RCC -.->|박자| APB2
      RCC -.->|박자| APB1
    end
    DBG --- STLINK["ST-LINK<br>PC와 USB 연결"]
    GPIO --> LED["LED · 버튼"]
    P2 --> INV["3상 인버터 · 스로틀"]
    P1 --> EXT["PC · 센서 · 다른 보드"]
    click CPU href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-cpu" "CPU 설명으로 이동"
    click NVIC href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-nvic" "NVIC 설명으로 이동"
    click DBG href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-debug" "디버그 포트 설명으로 이동"
    click STLINK href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-debug" "ST-LINK 설명으로 이동"
    click AHB href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-bus" "버스 설명으로 이동"
    click BRIDGE href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-bus" "버스 설명으로 이동"
    click APB2 href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-bus" "버스 설명으로 이동"
    click APB1 href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-bus" "버스 설명으로 이동"
    click RCC href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-clock" "클록 설명으로 이동"
    click GPIO href "https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/STM32-%EC%9E%85%EB%AC%B8-1-%EA%B5%AC%EC%A1%B0%EC%99%80-ARM#user-content-part-gpio" "GPIO 설명으로 이동"
    linkStyle default stroke-width:2.5px
```

**그림 읽는 법**

- 바깥 상자 전체가 ST가 만든 **MCU 칩**이고, 안쪽 상자가 ARM이 설계한 **Cortex-M7 코어**다. 코어 바깥의 GPIO·타이머·ADC·UART 등은 ST가 설계한 **주변장치**다.
- CPU에서 멀어질수록(AHB → 브리지 → APB) 버스가 느려진다.
- 실선은 데이터가 오가는 버스, 점선은 RCC가 보내는 클록(박자)이다.

### 2.1 실제 보드에서 찾기 (우리 NUCLEO-F103RB)

구조도의 블록은 칩 안에 있어서 눈에 보이지 않는다. 아래 그림은 우리 보드의 구조도(왼쪽)와 보드 사진(오른쪽)을 화살표로 이었다. 구조도 숫자는 F103RB 기준이다(4장 표).

![NUCLEO-F103RB 구조도와 보드 사진: 블록마다 보드에서 이어지는 곳을 화살표로 표시](images/stm32-intro-1/f103rb-board-map.png)

- **칩(U5):** 왼쪽 구조도 전체가 보드 가운데의 칩 하나에 들어 있다.
- **ST-LINK:** 칩의 디버그 회로(SWD)와 이어진 보드 윗부분이다. USB(CN1) 케이블 하나로 펌웨어 기록·디버그·시리얼 통신을 한다.
- **GPIO 핀은 51개다.** 포트 A\~D에 PA0\~PA15 · PB0\~PB15 · PC0\~PC15 · PD0\~PD2가 있다. 이 중 보드에 부품이 달린 핀은 B1 버튼(PC13)과 LD2 LED(PA5) 둘뿐이다. 나머지는 핀 헤더로 나와 있어서 점퍼선으로 부품을 단다. 몇 핀은 보드가 이미 쓴다(예: PA2·PA3 = ST-LINK 시리얼, PA13·PA14 = SWD, PC14·PC15 = X2).
- **GPIO로 하는 일:** 출력은 핀을 3.3 V나 0 V로 만들어 LED를 켜거나, 릴레이 모듈·모터 드라이버에 켜기·방향 신호를 준다. 입력은 핀 전압을 읽어 버튼·리밋 스위치·센서의 디지털 출력을 확인한다. 예: D7(PA8)에 LED와 저항을 달면 PA8을 출력으로 설정해 켠다.
- **핀 하나, 기능 여럿:** 헤더 핀 하나는 설정에 따라 GPIO(디지털)·주변장치(PWM·UART 등의 대체 기능)·아날로그(ADC) 중 하나로 쓴다. 그래서 A0\~A5는 ADC 입력으로, PWM이라고 적힌 D 핀은 타이머 출력으로도 쓴다. 바깥 두 줄 헤더(모르포)에는 칩 핀이 거의 다 나와 있다.
- **X2:** 32.768 kHz 수정이다. 시계(RTC)용 저속 클록(LSE)을 만든다. 메인 클록은 칩 안 HSI(8 MHz)나 ST-LINK가 보내는 8 MHz를 RCC가 받아 쓴다.
- **사진:** NUCLEO-F411RE 사진이다. NUCLEO-F103RB와 같은 보드(MB1136 rev C)이고 가운데 칩만 다르다(출처 참고).

### 2.2 강의 칩 F767에서 찾기 (NUCLEO-F767ZI, AI 생성 그림)

강의 칩 F767이 들어간 ST 공식 보드 NUCLEO-F767ZI로 같은 대응을 그렸다. 자유 라이선스 실물 사진이 없어서 **보드 그림은 Google Gemini로 생성한 뒤 ST 사용자 매뉴얼(UM1974)에 맞춰 고쳤다. 실물 사진이 아니다.** 칩·ST-LINK·LED 3개·버튼·헤더·X2의 배치는 매뉴얼에 맞췄고, 작은 부품과 일부 글자는 실제와 다르다.

![NUCLEO-F767ZI 구조도와 보드 그림(AI 생성 후 수정): 블록마다 보드에서 이어지는 곳을 화살표로 표시](images/stm32-intro-1/f767zi-board-map.png)

- **2.1과 다른 점:** F767은 GPIO가 AHB1(최대 216 MHz)에 바로 붙는다. F103RB는 APB2에 붙는다(4장 표).
- **GPIO:** 이 보드의 칩 STM32F767ZIT6(144핀)는 GPIO 핀이 114개다(포트 A\~G 각 16개 + PH0·PH1). 보드에 부품이 달린 핀은 LED 3개(LD1 = PB0 초록, LD2 = PB7 파랑, LD3 = PB14 빨강)와 B1 버튼(PC13)이다. 나머지는 Zio 헤더(안쪽 검은 헤더)와 모르포 헤더(바깥 두 줄)로 나온다.
- **헤더:** 아두이노 호환 핀은 왼쪽 아래 CN9에 A0\~A5, 오른쪽 CN7·CN10에 D0\~D15가 있다.
- **ST-LINK:** USB(CN1) 하나로 펌웨어 기록·디버그·시리얼(USART3) 통신을 한다.
- **X2:** 32.768 kHz 수정(LSE)이다. 메인 클록은 칩 안 HSI(16 MHz)나 ST-LINK가 보내는 8 MHz를 RCC가 받아 쓴다.
- **강의 보드와 다르다:** 강의는 강의 쪽 키트 보드(칩 STM32F767VIT6, 100핀)를 쓴다. 칩 내부 구조는 같고, 핀 수와 보드 모양이 다르다.
- **아래 큰 커넥터(RJ45)**는 이더넷이다. 이 문서에서는 다루지 않는다.

---

## 3. 구성요소 하나씩 보기

비유는 **"MCU = 작은 공장 하나"**로 통일한다. CPU는 작업자, 메모리는 캐비닛과 작업대, 버스는 공장 안 도로, 클록은 공장의 박자, 주변장치는 각 작업 부서다.

구성요소마다 제목 아래의 **구조 그림 보기**를 누르면 2장 구조도로 간다. 보던 곳으로 돌아올 때는 브라우저의 뒤로 가기를 누른다.

### 3.1 코어 쪽: ARM이 설계한 부분

#### <a name="part-cpu"></a>CPU (Cortex-M7 · Cortex-M3)

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** Flash에 저장된 펌웨어 명령을 하나씩 읽어 계산·비교·분기를 실행하는 회로. MCU의 두뇌다.
- **비유:** 공장의 **작업자**. 지시서(펌웨어)를 한 줄씩 읽고 그대로 일한다.
- **예시:** "스로틀 전압이 기준보다 높으면 모터 출력을 올린다" 같은 판단을 한다. 강의 F767의 Cortex-M7은 최대 216 MHz, 우리 F103RB의 Cortex-M3은 최대 72 MHz로 동작한다.
- **강의에서(0:39):** 그림 가운데의 CPU가 ARM이 만든 Cortex-M7 코어다. 강의는 코어를 직접 건드리지 않고, 코어에 연결된 주변장치를 다룬다.

#### <a name="part-nvic"></a>NVIC (Nested Vectored Interrupt Controller)

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** 주변장치들이 보내는 **인터럽트**(급한 일 알림)를 받아, 우선순위를 정해 CPU에 전달하는 회로.
- **비유:** 공장의 **접수 데스크**. 여러 부서가 동시에 "급해요!"를 외치면 급한 순서대로 작업자에게 전달한다. 더 급한 일이 오면 처리 중인 급한 일도 잠시 멈추게 한다(Nested = 겹쳐서 처리).
- **예시:** 버튼이 눌리면 CPU가 하던 일을 멈추고 버튼 처리 함수를 실행한 뒤 원래 일로 돌아온다. 버튼 상태를 계속 확인(폴링)하지 않아도 된다.
- **강의에서:** 그림에 주변장치들과 함께 나온다. 자세한 내용은 인터럽트 챕터(1:37:25\~)에서 다룬다.
- **참고:** 그림에서는 주변장치처럼 보이지만 NVIC는 ARM이 설계한 **코어의 일부**다. 그래서 NVIC 레지스터 설명은 코어 문서인 **프로그래밍 매뉴얼**에 있고, STM32의 인터럽트 번호표(벡터 테이블)는 레퍼런스 매뉴얼에 있다.

#### <a name="part-debug"></a>디버그 포트(JTAG · SWD)와 ST-LINK

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** JTAG·SWD는 PC가 MCU 안에 접속해 펌웨어를 기록하고, 실행을 멈추거나 메모리 값을 읽는 **디버그 접속 방식**이다. **ST-LINK**는 PC의 USB 신호를 SWD·JTAG 신호로 바꿔 주는 ST의 디버거 장치다.
- **비유:** 공장의 **감독관 출입구**와 **감독관**. 감독관(ST-LINK)은 이 출입구로 들어와 작업을 멈추게 하고, 장부(메모리)를 들여다보고, 캐비닛에 새 지시서(펌웨어)를 넣는다.
- **예시:** NUCLEO-F103RB에는 ST-LINK가 보드에 들어 있어 USB 케이블 하나로 펌웨어 기록과 디버깅을 한다([MCU 펌웨어 기초 상세 2장](MCU-펌웨어-기초-상세#2-보유-장비-nucleo-f103rb)).
- **강의에서(1:48):** JTAG는 이 과정에서 크게 다루지 않는다. ST-LINK로 펌웨어를 올리고 변수 값을 모니터링하는 데 쓴다.

### 3.2 길과 박자: 버스 · 클록

#### <a name="part-bus"></a>버스(Bus): AHB · APB · 브리지

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** CPU·메모리·주변장치가 데이터를 주고받는 칩 안의 **공용 통로**(신호선 묶음). STM32는 ARM이 정한 버스 규격(AMBA)의 두 종류를 쓴다.
  - **AHB**(Advanced High-performance Bus): 빠른 버스. CPU·메모리와 빠른 주변장치가 붙는다.
  - **APB**(Advanced Peripheral Bus): 느린 버스. 대부분의 주변장치가 붙는다. F1·F4·F7 같은 시리즈는 APB2(고속)·APB1(저속) 두 개를 둔다.
  - **AHB/APB 브리지**: AHB에서 APB가 갈라져 나가는 연결 지점.
- **비유:** 공장 단지의 **도로망**. AHB는 고속도로, APB2·APB1은 국도, 브리지는 고속도로 나들목이다. 모든 부서가 고속도로 옆에 있을 필요는 없다.
- **예시(강의 F767):** GPIO = AHB1(최대 216 MHz) · TIM1·TIM8·USART1·ADC = APB2(최대 108 MHz) · 그 밖의 타이머·USART2·USART3·I2C = APB1(최대 54 MHz).
- **강의에서(9:28 · 11:50):** 모든 주변장치가 같은 버스·같은 주파수로 동작하지 않는다. 강의는 타이머·UART 같은 주변장치 하나하나를 **모듈**이라고 부르는데, 모듈을 설정할 때는 그 모듈이 붙은 버스의 주파수가 중요하다.
- **왜 나누나(일반적인 설계 이유):** 빠른 버스는 전력을 많이 쓰고 만들기 어렵다. 느려도 되는 주변장치를 느린 버스에 모으면 전력과 설계 부담이 준다.

#### <a name="part-clock"></a>클록(Clock)과 RCC

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** **클록**은 일정한 간격으로 0과 1을 반복하는 박자 신호다. 디지털 회로는 이 박자의 상승 엣지(0→1)나 하강 엣지(1→0)에 맞춰 데이터를 주고받는다. **RCC**(Reset and Clock Control)는 클록을 만들고 나눠서, 각 버스와 주변장치에 공급하거나 끊는 회로다.
- **비유:** 공장 전체에 울리는 **메트로놈**. 박자가 빠를수록 일이 빨리 진행된다. RCC는 **박자 배분실**이다. 어느 부서에 박자를 보낼지, 몇 배속으로 보낼지 정한다. 박자를 받지 못한 부서는 움직이지 않는다.
- **예시:**
  - 216 MHz는 1초에 2억 1,600만 박자이고, 한 박자는 약 4.63 ns다. 72 MHz(F103RB 최대)는 한 박자가 약 13.9 ns다.
  - 주변장치를 쓰기 전에 RCC에서 그 주변장치의 클록부터 켠다. 켜지 않으면 레지스터에 값을 써도 반응하지 않는다. 강의는 챕터마다 이 단계부터 시작한다.
  - 통신 속도도 버스 클록에서 계산한다. 강의 UART 실습(3:20:21)은 54 MHz ÷ 9600 bps = 5625를 보레이트 레지스터(BRR)에 넣는다.
- **강의에서(2:01 · 5:55):** 코어와 주변장치는 클록에 맞춰 데이터를 주고받는다. 그래서 클록 주파수가 높으면 데이터를 주고받는 속도도 빠르다. 제품 옆의 MHz가 이 클록 주파수다. 클록을 직접 설정하는 법은 클록 챕터(1:07:57\~)에서 다룬다.
- **주의:** 72 MHz는 1초에 7,200만 박자라는 뜻이지, 1초에 7,200만 개 명령을 실행한다는 뜻은 아니다.

### 3.3 기억 장치: Flash · SRAM

#### <a name="part-flash"></a>Flash

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** 펌웨어(프로그램)를 저장하는 메모리. 전원을 꺼도 내용이 남는다.
- **비유:** **지시서 보관 캐비닛**. 공장 문을 닫아도(전원 OFF) 지시서는 그대로 있다.
- **예시:** PC에서 빌드한 펌웨어를 ST-LINK로 Flash에 기록한다. 크기는 F103RB 128 KB, 강의 F767VI 2 MB다.

#### <a name="part-sram"></a>SRAM과 메모리 제어기

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** **SRAM**은 실행 중인 변수·스택·수신 버퍼를 두는 작업용 메모리다. 전원을 끄면 지워진다. **메모리 제어기**는 버스와 메모리 사이에서 읽기·쓰기를 처리하는 회로다.
- **비유:** **작업대**. 일하는 동안 재료를 올려 두고, 퇴근(전원 OFF)하면 모두 치워진다.
- **예시:** UART로 받은 글자를 모아 두는 배열, 센서 값 평균을 내는 변수. 크기는 F103RB 20 KB, 강의 F767 512 KB다.
- **강의에서(12:32):** 메모리 제어기가 AHB 버스를 통해 내부 SRAM과 데이터를 주고받고, 그 데이터가 다시 Cortex 코어로 간다.

### 3.4 주변장치: ST가 설계한 부분

#### <a name="part-gpio"></a>GPIO (General-Purpose Input/Output)

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** 핀 하나를 디지털 **출력**(HIGH = 3.3 V / LOW = 0 V)이나 **입력**(HIGH인지 LOW인지 읽기)으로 쓰는 주변장치.
- **비유:** 공장 벽의 **전등 스위치와 초인종**. 출력은 스위치로 전등을 켜고 끄는 것이고, 입력은 초인종이 눌렸는지 확인하는 것이다.
- **예시:** NUCLEO-F103RB의 초록 LED(LD2)는 PA5에, 파란 버튼(B1)은 PC13에 연결돼 있다. "PA5"는 GPIO 포트 A의 5번 핀이라는 뜻이다.
- **강의에서(9:48):** F767의 GPIO 포트는 AHB1(216 MHz) 버스로 코어와 데이터를 주고받는다. 다음 챕터(13:32\~)의 첫 실습이 LED 켜고 끄기다. C 언어의 "Hello World"에 해당한다.

#### <a name="part-timer"></a>타이머/카운터(Timer/Counter)

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** 클록 박자를 세어 시간을 재거나, 정해진 주기마다 신호·인터럽트를 만드는 주변장치. 켜진 시간의 비율을 바꾸는 **PWM** 신호도 만든다.
- **비유:** **스톱워치 + 알람시계**. 박자를 세다가 정한 수에 이르면 알람(인터럽트)을 울린다. PWM은 스위치를 아주 빠르게 켰다 껐다 하면서 켜 둔 시간의 비율로 밝기나 속도를 조절하는 것이다.
- **예시:** 1 ms마다 센서 읽기, LED 밝기 조절, 모터 속도 조절. 강의의 최종 목표인 **3상 인버터**는 TIM1·TIM8 같은 고급 제어 타이머로 짝을 이룬 PWM 신호(상보 PWM)와 데드타임(두 스위치가 동시에 켜지지 않게 두는 짧은 틈)을 만들어 구동한다(타이머 챕터 2:32:37\~). 우리 F103RB에도 고급 제어 타이머 TIM1이 있다.
- **강의에서(10:57):** TIM1·TIM8(과 TIM9\~TIM11)은 APB2(108 MHz)에, 그 밖의 타이머는 APB1(54 MHz)에 붙어 있다.
- **주의:** 타이머에 실제로 들어가는 클록은 APB 버스 클록의 2배일 수 있다(APB 분주비가 1이 아닐 때). 계산 전에 클록 설정을 확인한다.

#### <a name="part-adc"></a>ADC (Analog-to-Digital Converter)

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** 핀에 들어온 **아날로그 전압**(연속적인 값)을 CPU가 다룰 수 있는 **숫자**로 바꾸는 주변장치.
- **비유:** 온도계·저울 눈금을 읽어 장부에 숫자로 적는 **계량 담당**.
- **예시:** 12비트 ADC는 0 V\~3.3 V를 0\~4095로 나타낸다. 1.65 V가 들어오면 약 2048이 된다. 강의 ADC 챕터(1:58:34\~)는 전동킥보드 스로틀 전압을 읽는다. F103RB에도 12비트 ADC가 2개 있다.
- **강의에서(13:14):** 타이머·UART와 함께 APB 쪽 버스에 붙어 있는 주변장치로 나온다.

#### <a name="part-uart"></a>UART (Universal Asynchronous Receiver/Transmitter)

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** TX(보내기)·RX(받기) 두 선으로 데이터를 1비트씩 차례로 주고받는 직렬 통신 주변장치. 클록 선이 없어서 양쪽이 미리 같은 속도(**보레이트**, 예: 115200 bps)를 정해 둔다.
- **비유:** **전화 통화**. 말하는 선과 듣는 선이 따로 있고, 두 사람이 같은 빠르기로 말하기로 약속해야 알아듣는다.
- **예시:** PC 터미널과 글자를 주고받는다(강의 UART 챕터 3:02:13\~). NUCLEO-F103RB는 USART2(PA2/PA3)가 ST-LINK의 가상 COM 포트로 이어져, USB 케이블만으로 PC·Raspberry Pi 5와 문자를 주고받을 수 있다.
- **강의에서(10:48):** 강의 그림에서 UART는 APB2(108 MHz)에 붙어 있다.
- **참고:** STM32 문서에는 **USART**라고 나온다. UART에 클록 선을 쓰는 동기(Synchronous) 모드를 더한 것이고, 보통은 UART처럼 쓴다. F767에서 APB2에 붙은 것은 USART1·USART6이고, 나머지 USART·UART는 APB1에 붙는다.

#### <a name="part-i2c"></a>I2C (Inter-Integrated Circuit)

[▲ 구조 그림 보기](#user-content-part-map)

- **정의:** SDA(데이터)·SCL(클록) 두 선을 여러 장치가 함께 쓰고, 상대를 **주소**로 불러 통신하는 직렬 통신 방식.
- **비유:** 교실의 **출석 부르기**. 선생님(마스터)이 번호(주소)를 부르면 그 학생만 대답한다. 선 두 개로 여러 명과 이야기할 수 있다.
- **예시:** 작은 OLED 화면(흔히 주소 0x3C)·온도 센서·모터 드라이버 칩을 같은 두 선에 함께 붙인다. F103RB에는 I2C가 2개 있다.
- **강의에서(0:57):** 그림의 주변장치 목록에 나오지만, 강의 실습(인버터 구동)에서는 다루지 않는다.

> 이 구간에 나오지 않은 주요 부품: **DMA**(CPU 대신 데이터를 옮기는 운반 담당), **SPI**·**CAN**(다른 통신 방식). [MCU 펌웨어 기초 상세 5장](MCU-펌웨어-기초-상세#5-주변장치peripheral-핵심-용어)에 정리돼 있다.

---

## 4. 강의 칩과 우리 보드 비교

| 항목 | 강의: STM32F767 | 우리: STM32F103RB (NUCLEO-F103RB) |
|---|---|---|
| CPU 코어 | Cortex-M7 | Cortex-M3 |
| 최대 클록 | 216 MHz | 72 MHz |
| Flash / SRAM | 2 MB / 512 KB (F767VI) | 128 KB / 20 KB |
| AHB 최대 | 216 MHz | 72 MHz |
| APB2 최대 | 108 MHz | 72 MHz |
| APB1 최대 | 54 MHz | 36 MHz |
| GPIO가 붙은 버스 | **AHB1** | **APB2** |
| GPIO 클록 켜기 | `RCC->AHB1ENR`의 `GPIOAEN` 등 | `RCC->APB2ENR`의 `IOPAEN` 등 |
| FPU(실수 연산 회로) | 있음(배정밀도) | 없음 |
| 레퍼런스 매뉴얼 | RM0410 | RM0008 |

- "코어 + 버스 + 주변장치" 구조와 공부 방법은 같다.
- 버스 주파수와 주변장치가 붙은 버스가 다르다. 강의의 레지스터 이름이나 설정값을 F103RB에 그대로 옮기지 말고, 같은 기능을 RM0008에서 다시 찾는다.

## 5. 데이터시트와 레퍼런스 매뉴얼: 강의가 권하는 공부법

| 문서 | 정의 | 비유 | 우리 F103RB 문서 |
|---|---|---|---|
| **데이터시트** | 칩 한 종류의 하드웨어 사양서. 전기 특성(전압·전류)·핀 배치·패키지·블록 다이어그램 | 자동차 **제원표** | DS5319 |
| **레퍼런스 매뉴얼** | 같은 계열 칩의 주변장치 사용법. 레지스터와 비트 하나하나의 뜻 | 자동차 **정비 매뉴얼** | RM0008 |
| **프로그래밍 매뉴얼** | ARM 코어 부분(명령어·NVIC·SysTick) 설명 | 자동차 **엔진 정비 매뉴얼**(엔진 = CPU 코어) | PM0056 |
| 보드 사용자 매뉴얼 | 개발보드의 LED·버튼·커넥터·점퍼 설명 | 자동차 **취급 설명서** | UM1724 |

- **강의에서(6:18):** F767 데이터시트는 256쪽, 레퍼런스 매뉴얼은 1,942쪽이다. 전부 정독하기는 어렵다. 강의에서 주로 보는 것은 레퍼런스 매뉴얼이다.
- **강의 추천 공부법(7:23):** 그날 배운 주변장치(예: GPIO)의 장을 레퍼런스 매뉴얼 목차에서 찾아 그 장만이라도 정독한다. 자동차 업계 MCU는 문서가 5,000\~6,000쪽에 이르기도 한다. 필요한 부분만 골라 읽는 능력은 많이 읽어 봐야 생긴다.
- **강의에서(8:27):** F767 데이터시트 20쪽의 블록 다이어그램에서 Cortex-M7 코어 부분은 다른 회사의 Cortex-M7 칩과 같고, 그 주변이 ST의 주변장치다.
- **우리 보드로 연습:** F103RB 데이터시트(DS5319)의 블록 다이어그램에서 GPIO·USART1·TIM1이 붙은 버스(APB2)와 USART2·I2C가 붙은 버스(APB1)를 찾아본다.

## 6. 스스로 확인

1. ARM과 ST는 각각 무엇을 만드나?
2. STM32 MCU가 쓰는 ARM 코어 계열은? Jetson Nano의 CPU는?
3. "실시간"은 무슨 뜻인가?
4. GPIO와 TIM1은 각각 어느 버스에 붙어 있나? F767과 F103RB로 나눠 답해 보자.
5. 주변장치를 쓰기 전에 먼저 할 일은?
6. 레지스터 설정을 찾을 때 보는 문서는? 전압·핀 배치를 찾을 때는?

<details>
<summary>답 보기</summary>

1. ARM은 CPU 코어 설계도를 만들어 라이선스로 팔고, ST는 그 코어에 메모리·주변장치를 붙인 MCU 칩(STM32)을 만들어 판다.
2. Cortex-M. Jetson Nano는 Cortex-A57(Cortex-A 계열)이다.
3. 빠르다는 뜻이 아니라, 정해진 시간 안에 반드시 응답한다는 뜻이다.
4. F767: GPIO = AHB1, TIM1 = APB2. F103RB: 둘 다 APB2.
5. RCC에서 그 주변장치의 클록을 켠다.
6. 레지스터 = 레퍼런스 매뉴얼, 전압·핀 배치 = 데이터시트.

</details>

## 출처

- 인사이드 임베디드, [STM32 입문 강의 몰아보기 | ARM, GPIO, ADC, UART까지 한 번에](https://www.youtube.com/watch?v=XOsyrZGZtR8)(2026-05-16 업로드): 챕터 "ARM이란?"(0:00\~13:32). 수동 자막이 없어 음성 인식 받아쓰기로 내용을 확인했고, 잘못 들린 용어(예: "삼성 인버터" → 3상 인버터)는 문맥으로 바로잡았다.
- [ST — STM32F103RB MCU](https://www.st.com/en/microcontrollers-microprocessors/stm32f103rb.html): 데이터시트(DS5319) · 레퍼런스 매뉴얼(RM0008) · 프로그래밍 매뉴얼(PM0056)
- [ST — NUCLEO-F103RB 개발보드](https://www.st.com/en/evaluation-tools/nucleo-f103rb.html): 사용자 매뉴얼(UM1724)
- 2.1 보드 사진: Ordercrazy, [Embedded World 2016, Stm32 Nucleo.jpg](https://commons.wikimedia.org/wiki/File:Embedded_World_2016,_Stm32_Nucleo.jpg)(Wikimedia Commons · CC0 1.0). NUCLEO-F411RE 사진이다. NUCLEO-F103RB와 같은 보드(MB1136 rev C)이고 가운데 칩만 다르다. 구조도·화살표·글자는 이 문서가 덧그렸다.
- [ST — STM32F767VI MCU](https://www.st.com/en/microcontrollers-microprocessors/stm32f767vi.html): 데이터시트 · 레퍼런스 매뉴얼(RM0410)
- [ST — NUCLEO-F767ZI 개발보드](https://www.st.com/en/evaluation-tools/nucleo-f767zi.html): 사용자 매뉴얼(UM1974). 2.2 그림의 부품 배치는 UM1974 Figure 4(Top layout)와 Figure 11(Zio 커넥터)을 기준으로 맞췄다.
- 2.2 보드 그림: Google Gemini로 생성한 이미지(2026-11-01)를 이 문서가 고쳤다(헤더·LED 순서·수정·글자). 실물 사진이 아니다.

링크 확인(2026-11-01): ST 페이지는 자동 접속이 막혀 확인하지 못했다. F103RB·NUCLEO 링크는 [MCU 펌웨어 기초 상세](MCU-펌웨어-기초-상세)의 출처와 같다.
