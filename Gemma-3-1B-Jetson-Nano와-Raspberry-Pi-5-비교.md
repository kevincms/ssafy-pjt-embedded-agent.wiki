# Gemma 3 1B: Jetson Nano와 Raspberry Pi 5 비교

> 테스트 날짜: 2026-10-30 · 모델: Gemma 3 1B IT, GGUF Q4_K_M (769 MB)

## 측정 환경

| 항목 | Jetson Nano 1세대 | Raspberry Pi 5 |
| --- | --- | --- |
| RAM | 4GB LPDDR4 | 8GB LPDDR4X |
| CPU | Cortex-A57 1.43 GHz | Cortex-A76 2.40 GHz |
| 추론 | llama.cpp build 5050, CUDA 10.2, 27/27 레이어 GPU 오프로딩 | llama.cpp build 12005, CPU, 4스레드, asimddp 지원 |
| OS | Ubuntu 18.04, JetPack 4.6 | Debian 13 Trixie |

## 보고된 결과

| 지표 | Jetson Nano | Raspberry Pi 5 |
| --- | --- | --- |
| 토큰 생성 | 5.70 tokens/s (9회, 1,578 ms) | 12.10~12.30 tokens/s (CLI 사례); llama-bench tg128: 10.25 ± 0.04 |
| 프롬프트 처리 | 58.98 tokens/s (81토큰, 1,373 ms) | 37.90~43.00 tokens/s (CLI 사례); llama-bench pp64: 32.54 ± 3.65 |
| 질의 시간 | 약 3.17초, 보고서 기준 | CLI 약 5.81초, SD 카드 cold load 포함 |
| 모델 적재 | 최초 약 6분 PTX JIT, 캐시 후 6.57초 | 약 4.5초 SD 카드 적재 |
| 메모리 | available 2.5 GB 이상, swap 0 MB 보고 | available 7.3 GiB, swap 0 B 스냅샷 |

CLI 사례의 생성 속도를 단순 비교하면 Pi가 약 2.1배이며, 프롬프트 처리 속도는 Jetson이 약 1.4~1.6배다. 다만 서로 다른 llama.cpp 빌드, 백엔드, 입력 및 생성 길이를 사용했고 반복·부하 조건이 완전히 일치한다고 확인되지 않았다. 이 비율은 해당 사례의 관찰치이며 일반적인 기기 성능비가 아니다. llama-bench 수치도 별도 조건으로 제시했다.

Pi 서버의 약 0.8초는 원본에서 JSON 10토큰 생성 시간과 전체 응답 시간으로 다르게 서술되어 있다. Jetson의 3.17초와 직접 비교하려면 모델 상주 여부, 프롬프트와 출력 토큰 수, 측정 범위를 통일하여 재측정해야 한다. 최초 JIT 컴파일과 일반 모델 적재도 다른 작업이므로 cold load 수치를 같은 조건으로 볼 수 없다.

## 한국어 명령 테스트

두 보고서에서 “파란색 구역으로 가서 짐을 집어 올려줘.”에 대해 다음 JSON이 기록되었다.

~~~json
{"target": "BLUE", "action": "PICK"}
~~~

단일 사례로 전체 정확도나 실제 로봇 제어 성공을 평가할 수는 없다. 여러 명령으로 형식 준수율과 매핑 정확도를 측정하고 실제 동작을 검증한다.

## 해석과 추가 실험

- 토큰 생성과 프롬프트 처리의 병목은 작업 크기, 메모리 접근, 커널 구현 및 하드웨어에 따라 달라질 수 있다. 이 측정만으로 특정 원인이나 GPU 사용률을 확정할 수 없다.
- Jetson에서 비전·제어를, Pi에서 언어 모델을 담당하는 분업을 후보로 검토할 수 있다. 네트워크 지연, 전력, 동시 실행 메모리와 장애 시 정지 동작은 별도 실험이 필요하다.
- 같은 모델 파일, 프롬프트·출력 길이, context, 스레드, 배치, 상주 상태를 기록하고 여러 번 반복해 평균과 지연 분포, 온도 및 전력을 비교한다.
- 두 기기의 더 큰 모델 실행 가능 범위와 카메라·비전 동시 구동 가능 여부는 실측 전까지 미확인이다.

## 기기별 결과

- [Jetson Nano 테스트](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/Jetson-Nano-1%EC%84%B8%EB%8C%80-Gemma-3-1B-%ED%85%8C%EC%8A%A4%ED%8A%B8)
- [Raspberry Pi 5 테스트](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/Raspberry-Pi-5-Gemma-3-1B-%ED%85%8C%EC%8A%A4%ED%8A%B8)

원본: gemma3_1b_jetson_vs_rpi5.md
