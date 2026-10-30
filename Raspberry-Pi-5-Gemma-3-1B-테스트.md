# Raspberry Pi 5 Gemma 3 1B 테스트

> 테스트: 2026-10-30 · 모델: Gemma 3 1B IT GGUF Q4_K_M (769 MB)

## 환경

| 항목 | 테스트 환경 |
| --- | --- |
| 기기 | Raspberry Pi 5 Model B Rev 1.0, 8GB |
| CPU | Cortex-A76 2.40 GHz, 4코어 / 4스레드, asimddp 지원 |
| OS / 커널 | Debian 13 Trixie 64-bit / 6.18.50+rpt-rpi-2712 |
| 빌드 | llama.cpp build 12005, commit e0f142d5d, GCC 14.2.0, CMake 3.31.6 |
| 모델 | ggml-org/gemma-3-1b-it-GGUF, Q4_K_M, vocab 262,144 |

## 속도 및 자원

| 항목 | 보고된 결과 | 조건 |
| --- | --- | --- |
| 토큰 생성 | 10.25 ± 0.04 tokens/s | llama-bench tg128 |
| 프롬프트 처리 | 32.54 ± 3.65 tokens/s | llama-bench pp64 |
| 토큰 생성 | 12.10~12.30 tokens/s | llama-cli 사례 |
| 프롬프트 처리 | 37.90~43.00 tokens/s | llama-cli 사례 |
| 단일 질의 | 약 5.81초 | CLI, SD 카드 cold load 포함 |
| 모델 적재 | 약 4.5초 | MicroSD 읽기 |
| JSON 생성 | 약 0.8초 | 약 10토큰 생성으로 기재; 서버 전체 응답 시간인지 원본 간 표현이 달라 추가 확인 필요 |
| 메모리 | available 7.3 GiB, swap 0 B | 보고서의 free -h 스냅샷 |
| 온도 | idle 50\~55°C, 부하 74.7\~76.0°C | 빌드 및 벤치마크 시 |

보고서의 free -h에는 total 7.9 GiB, used 627 MiB, free 4.6 GiB, buff/cache 2.8 GiB, available 7.3 GiB가 기록되어 있다. 다른 항목의 전체 RAM 사용량 약 1.1 GB와 측정 시점·방법은 확인이 필요하다. available은 free와 다르며, 추가 프로세스의 동시 실행 안정성은 별도 측정이 필요하다. get_throttled는 0xe0000으로 기록되었으며 과거 전압·주파수 제한·스로틀링 이력 비트가 포함된다. 원인은 해당 값만으로 단정할 수 없다.

## 한국어 및 로봇 명령

일반 대화 입력 “안녕하세요! 자기소개 간단히 부탁해.”에 한국어 자기소개 응답이 생성되었다.

시스템 프롬프트에서 target을 RED, BLUE, GREEN, PURPLE, ORANGE, YELLOW 중 하나로, action을 PICK, PLACE, STOP 중 하나로 출력하도록 지정했다. 입력 “파란색 구역으로 가서 짐을 집어 올려줘.”에 대한 결과:

~~~json
{"target": "BLUE", "action": "PICK"}
~~~

단일 사례에서 원하는 값이 출력되었지만, 전체 정확도와 실제 로봇 동작은 검증되지 않았다. 실제 제어 전 형식과 허용값을 검증한다.

## 실행 예시

테스트 환경 기준이며 경로는 기기에 맞게 수정한다.

~~~bash
/home/pi/scripts/run_gemma3_chat.sh
# 또는
llama-cli -m /home/pi/models/gemma-3-1b-it-Q4_K_M.gguf -t 4 -c 2048 --temp 0.3 --color auto

# 서버 (스크립트가 설치되어 있는 경우)
/home/pi/scripts/run_gemma3_server.sh
~~~

서버는 기기의 IP와 설정된 포트로 접속한다. 모델이 상주하면 매 요청마다 적재하는 비용을 피할 수 있지만, 응답 시간은 프롬프트와 출력 길이, 부하에 따라 달라진다.

## 후속 검증

- 반복 실행에서 응답 시간 분포, 전력·온도·스로틀링 및 메모리를 기록한다.
- 다양한 한국어 명령에 대한 JSON 형식 준수율과 정확도를 측정한다.
- 카메라, 비전 모델 및 로봇 제어를 동시 실행하고 자원 사용량과 안정성을 확인한다. 더 큰 모델도 실제로 적재·추론해 확인한다.

## 관련 문서

- [Jetson Nano 테스트](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/Jetson-Nano-1%EC%84%B8%EB%8C%80-Gemma-3-1B-%ED%85%8C%EC%8A%A4%ED%8A%B8)
- 원본: gemma3_1b_rpi5.md
- [모델](https://huggingface.co/ggml-org/gemma-3-1b-it-GGUF)
