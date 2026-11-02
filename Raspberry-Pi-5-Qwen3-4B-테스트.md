# Raspberry Pi 5 Qwen3 4B 테스트

> 테스트 날짜: 2026-11-02 · Qwen3 4B Q4_K_M · Thinking 모드

## 테스트 환경

| 항목 | 설정 |
| --- | --- |
| 기기 | Raspberry Pi 5 Model B Rev 1.0, 8GB |
| CPU | Cortex-A76 2.40 GHz, 4스레드, asimddp 지원 |
| OS / 커널 | Debian 13 Trixie 64-bit / 6.18.50+rpt-rpi-2712 |
| 추론 엔진 | llama.cpp build 12005, commit e0f142d5d |
| 모델 | Qwen3-4B-Q4_K_M.gguf, 2.32 GiB, 보고서 기준 4.02B 파라미터 |

## 측정 결과

| 항목 | 결과 | 조건 |
| --- | --- | --- |
| 프롬프트 처리 | 16.60 ± 1.97 tokens/s | llama-bench pp64 |
| 토큰 생성 | 3.49 ± 0.06 tokens/s | llama-bench tg128 |
| 한국어 대화 | PP 13.3, TG 3.3 tokens/s, 약 64초 | 사고 약 160 + 답변 약 50토큰 |
| 로봇 명령 | PP 13.8, TG 3.2 tokens/s, 약 44초 | 사고 약 130 + JSON 약 10토큰 |
| 부하 시 온도 | 약 79.8°C | 보고서 기준 |

보고서의 지연은 해당 테스트 사례에서 기록된 수치다. 반복 횟수, 모델 적재 포함 여부, 정확한 측정 구간은 추가 확인이 필요하다.

## 메모리

보고서의 추론 중 스냅샷:

~~~text
               total        used        free      shared  buff/cache   available
Mem:           7.9Gi       577Mi       4.2Gi        35Mi       3.2Gi       7.3Gi
Swap:          2.0Gi          0B       2.0Gi
~~~

가중치와 KV 캐시 점유량은 약 2.8~3.2 GB로 보고되었다. available은 free와 다르며 회수 가능한 캐시를 포함한다. 모델 파일이 메모리 매핑된 경우 캐시 회수는 재읽기와 성능 저하를 유발할 수 있다. 점유량 추정치와 스냅샷의 측정 시점·방법은 확인이 필요하다. 다른 프로세스와 동시 실행할 때의 메모리와 온도도 별도 측정한다.

## 한국어 및 로봇 명령

일반 대화 요청에 Thinking 출력 후 한국어 자기소개가 생성되었다. 로봇 제어 테스트에서는 시스템 프롬프트에 생각 과정 없이 JSON만 출력하라고 지시했지만, 이 실행에서는 Thinking 출력이 먼저 생성되었다.

입력: “파란색 구역으로 가서 짐을 집어 올려줘.”

최종 답변:

~~~json
{"target": "BLUE", "action": "PICK"}
~~~

이 단일 사례의 최종 JSON은 기대한 값과 일치한다. 다만 전체 출력에는 Thinking 부분이 있었으므로 전체 응답이 순수 JSON이라고 볼 수 없다. 여러 입력에 대한 정확도와 JSON 형식 준수율, 실제 로봇 동작은 검증되지 않았다. 제어 전 최종 응답 추출, 스키마와 허용값 검증이 필요하다.

## Raspberry Pi 5 모델 비교

| 모델 | llama-bench pp64 | llama-bench tg128 | 사례 및 참고 |
| --- | --- | --- | --- |
| Gemma 3 1B Q4_K_M | 32.54 ± 3.65 tokens/s | 10.25 ± 0.04 tokens/s | CLI 생성 12.1~12.3 tokens/s |
| Qwen 2.5 3B Q4_K_M | 23.90 ± 3.43 tokens/s | 4.52 ± 0.13 tokens/s | JSON 약 10토큰 생성 1.8초로 보고 |
| Qwen3 4B Q4_K_M | 16.60 ± 1.97 tokens/s | 3.49 ± 0.06 tokens/s | Thinking 활성화 사례의 JSON 응답 약 44초 |

Qwen3의 사고 토큰이 늘어난 것이 이 사례의 지연에 영향을 준 것으로 보인다. Gemma의 보고된 0.8초와 Qwen 2.5의 1.8초는 측정 구간이 분명하지 않아 Qwen3의 전체 지연과 직접 비교하지 않는다. 모델별 토크나이저, 프롬프트, 출력 길이와 실행 조건이 달라 tokens/s만으로 한국어 체감 속도나 품질의 우열을 단정할 수 없다.

## 후속 검증

- Thinking 비활성화 설정과 실제 적용 여부를 확인하고 동일 명령을 재측정한다. 본 보고서에는 비활성화 결과가 없다.
- 모델 상주 여부, 프롬프트·출력 토큰 수와 전체 측정 구간을 기록하고 반복 실행해 지연 분포와 JSON 유효율을 비교한다.
- 카메라·비전·제어 동시 실행 시 메모리, 온도, 스로틀링과 안정성을 측정한다.

## 관련 문서

- [Raspberry Pi 5 Gemma 3 1B](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/Raspberry-Pi-5-Gemma-3-1B-%ED%85%8C%EC%8A%A4%ED%8A%B8)
- [Raspberry Pi 5 Qwen 2.5 3B](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/Raspberry-Pi-5-Qwen-2.5-3B-%ED%85%8C%EC%8A%A4%ED%8A%B8)
- 원본: qwen3_4b_rpi5.md
