# Raspberry Pi 5 진단 환경 구축

> **[운영 안내 · 2026-11-18]** 현재 팀 RPi 5 (`pi32`)는 ARM64 Docker 진단 Agent + 호스트 `hw_collector` + `llama-server` `systemd` 상시 서비스로 전환되었습니다. 최신 운영·API 확인·재부팅 복구 절차는 **[RPi5 진단 Agent 운영 가이드](RPi5-진단-Agent-운영-가이드)**를 참고하세요. 아래 내용은 초기 수동 `llama.cpp` · PyOCD 환경 구축 기준 참고 자료입니다.

Raspberry Pi 5에서 STM32 진단 도구와 llama.cpp 기반 로컬 모델을 준비하는 가이드. 원본: setup_guide_rpi5_diagnosis_agent.md.

## 전제

64-bit Raspberry Pi OS, 인터넷과 충분한 디스크 공간이 필요하다. 원본은 Bookworm 기준이며 실제 OS 버전에서 패키지와 빌드 호환성을 확인한다. 모델 크기 외에도 빌드 디렉터리와 두 모델을 위한 여유 공간이 필요하다.

> 원본의 setup_rpi5_env.sh 및 ~/scripts 헬퍼는 현재 저장소 기본 브랜치에서 확인되지 않았다. 스크립트의 출처·내용·옵션을 확인하기 전에는 실행할 수 없다. 아래는 수동 구성 예시다.

## 도구 설치

~~~bash
sudo apt update
sudo apt install build-essential cmake git curl python3 python3-venv python3-pip python3-serial openocd gdb-multiarch stlink-tools binutils-arm-none-eabi
python3 -m venv ~/venvs/diagnosis
~/venvs/diagnosis/bin/pip install pyocd pyserial
~/venvs/diagnosis/bin/pyocd pack update
~/venvs/diagnosis/bin/pyocd pack install stm32f1xx
~~~

PyOCD 팩 이름과 장치 지원은 설치 버전에 따라 확인한다. USB 접근은 실제 장치의 udev 규칙과 그룹을 확인한다. 시리얼에 필요한 경우 sudo usermod -aG dialout "$USER" 후 재로그인한다. udev를 reload하는 것만으로 규칙이 생성되지는 않는다.

## llama.cpp와 모델

~~~bash
cd ~
git clone https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j$(nproc)
mkdir -p ~/models
curl -L -C - -o ~/models/qwen2.5-3b-instruct-q4_k_m.gguf https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf
~~~

빌드 버전을 기록하고 모델 출처·라이선스를 확인한다. 전역 설치는 필요할 때만 sudo cmake --install build로 수행한다. AI 서버 노출 전 접근 범위와 인증을 확인한다.

## 연결 확인

~~~bash
st-info --probe
ls -l /dev/serial/by-id/
~~~

ST-LINK가 USB로 인식되고 타깃이 전원·SWD로 연결되어야 칩 정보가 나온다. 모델 동작은 빌드된 llama-cli 경로와 GGUF 파일 경로를 확인해 실행한다. 원본의 권한 오류 해결책은 장치에 맞는 udev 규칙과 그룹을 확인한 후 적용한다.

상세: [OpenOCD 문서](https://openocd.org/doc/html/) · [ST Nucleo 매뉴얼](https://www.st.com/resource/en/user_manual/dm00105823.pdf)
