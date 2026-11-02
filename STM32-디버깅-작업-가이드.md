# STM32 디버깅 작업 가이드

Raspberry Pi 5에 연결한 NUCLEO-F103RB와 ST-LINK를 예로 듭니다. OpenOCD, GDB, stlink 도구가 설치되어 있어야 하며 장치·버전에 맞는 설정을 사용하세요. [[STM32 개발 환경 구축 가이드]]도 참고하세요.

> [!WARNING]
> halt는 CPU 실행을 중단하고 reset은 보드를 재시작합니다. 모터 등 장치의 동작에 영향을 줄 수 있습니다. 플래싱은 기존 펌웨어를 덮어씁니다. 실제 장치에 적용하기 전 연결과 영향을 확인하세요.

## 연결 확인

```bash
st-info --probe
```

여러 ST-LINK가 있다면 출력되는 실제 시리얼 번호를 확인해 OpenOCD의 `adapter serial <번호>`로 대상을 지정합니다. 다른 프로세스가 ST-LINK를 점유하면 연결이 실패할 수 있습니다.

## OpenOCD와 GDB

Pi에서 서버 실행:

```bash
openocd -f interface/stlink.cfg -c 'transport select swd' -f target/stm32f1x.cfg
```

다른 터미널에서 실제 빌드 ELF를 지정합니다:

```text
gdb-multiarch build/firmware.elf
(gdb) target remote localhost:3333
(gdb) monitor halt
(gdb) info registers
(gdb) break main
(gdb) continue
```

`monitor reset halt`는 리셋 후 정지합니다. 원격 PC 연결은 SSH 포트 포워딩을 사용하세요. 심볼은 실제 기기에 올라간 펌웨어와 일치해야 합니다.

## HardFault 분석

정지한 상태에서 GDB 또는 OpenOCD로 PC/LR/SP와 오류 상태 레지스터를 확인합니다. HardFault 핸들러에서 본 PC는 결함 명령이 아니라 핸들러 안을 가리킬 수 있습니다. 예외 발생 당시 스택에 저장된 PC를 확인하세요.

```text
(gdb) x/2wx 0xE000ED28
(gdb) x/wx 0xE000ED38
```

첫 줄은 Cortex-M3의 CFSR과 HFSR, 둘째 줄은 BFAR입니다. CFSR의 PRECISERR는 bit 9, BFARVALID는 bit 15입니다. **BFARVALID가 1일 때만 BFAR을 유효한 오류 주소로 해석**합니다. 주소만으로 널 포인터 역참조를 확정할 수는 없습니다.

```bash
arm-none-eabi-addr2line -e build/firmware.elf -a -f -C 0x08000494
```

주소는 예시입니다. 디버그 심볼이 포함된 일치하는 ELF와 실제 저장된 PC를 사용해야 하며, 최적화에 따라 소스 위치가 정확하지 않을 수 있습니다.

## 메모리와 주변장치 확인

예: OpenOCD 실행 중 GDB에서 SRAM 16워드를 읽습니다. 실행을 정지한 상태에서 확인하세요.

```text
(gdb) x/16wx 0x20000000
```

STM32F103의 RCC, TIM, I2C 레지스터는 해당 칩의 레퍼런스 매뉴얼과 설정을 확인해 해석하세요. 주변장치 레지스터는 읽기 자체가 상태에 영향을 줄 수 있습니다. I2C BUSY나 PWM CCR 값 하나만으로 고장 원인을 확정할 수는 없습니다.

## 펌웨어 백업 및 플래싱

아래 주소와 크기는 STM32F103RB 예시입니다. 정확한 MCU와 플래시 크기를 확인하고 백업을 검증하세요. 읽기 보호 설정에 따라 백업이 불가능할 수 있습니다.

```bash
st-flash read backup_firmware.bin 0x08000000 0x20000
# 기존 플래시를 덮어쓰고 리셋합니다.
st-flash --reset write firmware.bin 0x08000000
```

LLM에 로그를 전달해 원인 후보를 정리할 수 있지만 출력은 검증되지 않은 가설로 취급하고 레퍼런스 매뉴얼과 실제 측정으로 확인합니다.
