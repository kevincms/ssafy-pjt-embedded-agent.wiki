# Raspberry Pi 5 Qwen 2.5 3B Instruct 테스트

> 테스트 날짜: 2026-10-30 · 모델: Qwen 2.5 3B Instruct, Q4_K_M GGUF (1.95 GiB)

## 테스트 환경

| 항목 | 설정 |
| --- | --- |
| 기기 | Raspberry Pi 5 Model B Rev 1.0, RAM 8GB |
| CPU | Cortex-A76 2.40 GHz, 4스레드, asimddp 지원 |
| OS / 커널 | Debian 13 Trixie 64-bit / 6.18.50+rpt-rpi-2712 |
| 추론 엔진 | llama.cpp build 12005, commit e0f142d5d |
| 모델 파일 | qwen2.5-3b-instruct-q4_k_m.gguf, 1.95 GiB, vocab 151,643 |
| 파라미터 | 보고서 기준 3.40B |

## 추론 속도

| 측정 | 프롬프트 처리 | 토큰 생성 | 비고 |
| --- | --- | --- | --- |
| llama-bench | 23.90 ± 3.43 tokens/s | 4.52 ± 0.13 tokens/s | pp64 / tg128 |
| 한국어 대화 | 17.4 tokens/s | 4.4 tokens/s | llama-cli 사례 |
| 로봇 명령 JSON | 22.3 tokens/s | 4.8 tokens/s | llama-cli 사례; 약 10토큰 생성에 1.8초로 보고 |

생성 시간 1.8초는 전체 응답 지연과 구분해야 한다. 프롬프트 처리, 모델 적재, 통신 및 제어까지 포함한 총 시간은 별도 측정이 필요하다.

## 메모리와 온도

보고서의 추론 중 free -h 스냅샷:

~~~text
               total        used        free      shared  buff/cache   available
Mem:           7.9Gi       596Mi       2.6Gi        36Mi       4.8Gi       7.3Gi
Swap:          2.0Gi          0B       2.0Gi
~~~

- 모델 가중치와 컨텍스트: 약 2.5~2.7 GB로 보고됨.
- 부하 시 온도: 76.0~77.1°C로 보고됨.
- available은 free와 다르며 파일 캐시 중 회수 가능한 메모리를 포함한다. 모델 파일이 메모리 매핑되었을 때 캐시 회수는 재읽기와 성능 저하를 유발할 수 있다. 위 스냅샷과 모델 점유 추정치의 측정 시점·방법은 추가 확인이 필요하다.
- 카메라, 비전 및 제어 프로그램 동시 실행 시 메모리와 온도는 별도로 확인한다.

## 한국어와 로봇 명령

입력 “안녕하세요! 자기소개 간단히 부탁해.”에 한국어 자기소개가 생성되었다.

시스템 프롬프트에서 target을 RED, BLUE, GREEN, PURPLE, ORANGE, YELLOW 중 하나로, action을 PICK, PLACE, STOP 중 하나로 출력하도록 지정했다. “파란색 구역으로 가서 짐을 집어 올려줘.”에 대한 출력:

~~~json
{"target": "BLUE", "action": "PICK"}
~~~

이 사례에서 기대한 JSON이 생성되었다. 여러 명령에 대한 정확도, 형식 준수율 및 실제 로봇 동작은 별도 검증이 필요하다. 제어 전 JSON 스키마와 허용값을 검사한다.

## Gemma 3 1B와 비교

| 지표 | Gemma 3 1B | Qwen 2.5 3B |
| --- | --- | --- |
| 모델 파일 | 769 MB | 1.95 GiB |
| llama-bench 프롬프트 처리 (pp64) | 32.54 ± 3.65 tokens/s | 23.90 ± 3.43 tokens/s |
| llama-bench 토큰 생성 (tg128) | 10.25 ± 0.04 tokens/s | 4.52 ± 0.13 tokens/s |
| CLI 사례 생성 | 12.1~12.3 tokens/s | 4.4~4.8 tokens/s |

보고된 해당 조건에서 Gemma의 tokens/s가 높다. 모델마다 토크나이저가 다르므로 tokens/s만으로 한국어 문자 출력 속도나 품질을 직접 비교할 수 없다. 복잡한 명령 처리 및 JSON 안정성의 우열도 단일 사례만으로 판단하기 어렵다. 동일 과제와 반복 테스트가 필요하다.

## 실행 예시

테스트 기기에 해당 스크립트가 준비되어 있을 때:

~~~bash
/home/pi/scripts/run_qwen3b_chat.sh
/home/pi/scripts/run_qwen3b_server.sh
~~~

서버 접속 주소와 포트는 해당 기기의 설정을 확인한다.

## 후속 검증

- 동일한 한국어 명령 세트로 두 모델의 정확도, JSON 유효율, 문자 출력 속도 및 전체 응답 지연을 반복 측정한다.
- 상주 서버와 CLI의 모델 적재 여부, context, 스레드, 출력 길이, 온도와 부하를 기록한다.
- 카메라·비전·로봇 제어를 함께 실행해 메모리, 스왑 및 발열을 측정한다.

## 관련 문서

- [Raspberry Pi 5 Gemma 3 1B 테스트](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/Raspberry-Pi-5-Gemma-3-1B-%ED%85%8C%EC%8A%A4%ED%8A%B8)
- 원본: qwen2.5_3b_rpi5.md
