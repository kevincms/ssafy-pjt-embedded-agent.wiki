# STM32 개발 환경 구축 가이드

NUCLEO-F103RB와 Windows 개발 PC를 기준으로 펌웨어를 빌드하고 ST-LINK 또는 Raspberry Pi 5를 통해 디버깅하는 방법입니다. 도구 버전과 실제 보드 연결을 확인하세요.

## 개발 환경 선택

| 환경 | 특징 |
|---|---|
| STM32CubeIDE | ST 공식 IDE. 프로젝트 생성, 빌드 및 디버깅을 GUI에서 진행 |
| VS Code + CMake | 편집기와 빌드·디버깅 도구를 따로 구성. CMake 프로젝트가 필요 |

## 공통 준비

- NUCLEO-F103RB의 ST-LINK USB 커넥터와 **데이터 지원 케이블**을 사용합니다. 보드 리비전에 따라 커넥터 모양을 확인하세요.
- Windows에서 필요하면 [ST-LINK 드라이버](https://www.st.com/en/development-tools/stsw-link009.html)를 설치하고 장치 관리자에서 디버거와 가상 COM 포트를 확인합니다.
- 연결에 문제가 있거나 업데이트가 필요하면 [ST-LINK 펌웨어 업그레이드 도구](https://www.st.com/en/development-tools/stsw-link007.html)를 확인합니다.
- [STM32CubeProgrammer](https://www.st.com/en/development-tools/stm32cubeprog.html)는 별도의 플래싱·장치 관리 도구입니다.

## STM32CubeIDE

1. [STM32CubeIDE](https://www.st.com/en/development-tools/stm32cubeide.html)를 설치합니다. 버전에 따라 CubeMX 구성 요소 설치 방식이 다를 수 있습니다.
2. 새 STM32 프로젝트의 Board Selector에서 **NUCLEO-F103RB**를 선택합니다. 보드 기본 주변장치 초기화 여부를 선택하고 생성된 핀 설정을 확인합니다.
3. 빌드 후 보드에 연결하여 Debug를 실행합니다. LD2, 사용자 버튼, USART2 핀은 보드 회로도와 생성된 설정을 확인하세요.

## VS Code + CMake

[Arm GNU Toolchain](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads), [CMake](https://cmake.org/download/), [Ninja](https://ninja-build.org/) 및 OpenOCD를 설치하고 PATH를 확인합니다. VS Code의 C/C++, CMake Tools, Cortex-Debug 확장을 사용할 수 있습니다. CMake 설정과 링커 스크립트가 포함된 프로젝트가 별도로 필요합니다.

`arm-none-eabi-gcc --version`으로 컴파일러를 확인합니다. Cortex-Debug 설정은 실제 ELF 경로와 설치된 OpenOCD 설정 파일에 맞춥니다.

## CubeMX 설정과 UART 로그

- SYS Debug에서 **Serial Wire**를 선택하고 PA13/PA14를 SWD 이외의 기능으로 재설정하지 않도록 합니다.
- USART2를 비동기로 설정하고 보드의 ST-LINK VCP 연결 및 점퍼를 확인합니다. 예시 통신 설정은 115200 baud, 8N1입니다.
- `printf` 출력을 UART로 보내려면 사용하는 C 라이브러리에 맞게 `_write` 등 출력 리타깃을 구현해야 합니다. USART 설정만으로 자동 출력되지는 않습니다.

## RPi 5를 통한 원격 디버깅

PC에서 빌드한 ELF/BIN을 `scp`로 Pi에 전송할 수 있습니다. 플래싱은 기존 펌웨어를 덮어쓰므로 대상 장치와 파일을 확인하세요. OpenOCD/GDB 사용법은 [[STM32 디버깅 작업 가이드]]를 참고하세요.

기본 OpenOCD GDB 서버는 로컬호스트에서 수신할 수 있습니다. 외부에 직접 노출하기보다 SSH 터널을 사용하세요:

`ssh -L 3333:localhost:3333 <pi사용자>@<Pi주소>`

그 후 PC의 GDB에서 `target remote localhost:3333`으로 접속합니다. Pi에서 OpenOCD가 실행 중이어야 합니다.
