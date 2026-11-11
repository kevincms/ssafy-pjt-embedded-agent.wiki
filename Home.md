SSAFY 관통 PJT의 기획과 의견 교환을 이곳에서 진행합니다.

- 기간: 2026-10-30 ~ 2026-12 (예정)
- 저장소: https://github.com/kevincms/ssafy-pjt-embedded-agent

## 지금 결정할 것

| 항목 | 상태 | 페이지 |
|---|---|---|
| 자동차 보드 선정 | 잠정 결정: NUCLEO-G474RE (2026-11-02) | [자동차 보드 선정](자동차-보드-선정) |
| 보드·모듈 선정 (삼성·세메스 설비 기준) | 보류 (2026-11-02 · 내용은 그대로 둠) | [보드 모듈 선정](보드-모듈-선정) |
| 대표 시나리오 | 보드·모듈을 직접 다뤄 본 뒤 결정 | — |
| Agent Tool 범위 (CLI 도구 검토 중) | 보드·모듈을 직접 다뤄 본 뒤 결정 | — |

## 테스트 기록

2026-10-30 · 모델: Gemma 3 1B IT, GGUF Q4_K_M (769 MB)

| 테스트 | 한 줄 결과 | 페이지 |
|---|---|---|
| Gemma 3 1B · Jetson Nano 1세대 | GPU 오프로딩으로 실행. 생성 5.70 tokens/s · 프롬프트 처리 58.98 tokens/s | [Jetson Nano 1세대 Gemma 3 1B 테스트](Jetson-Nano-1세대-Gemma-3-1B-테스트) |
| Gemma 3 1B · Raspberry Pi 5 | CPU만으로 실행. 생성 12.10\~12.30 tokens/s · 프롬프트 처리 37.90\~43.00 tokens/s (llama-cli 사례) | [Raspberry Pi 5 Gemma 3 1B 테스트](Raspberry-Pi-5-Gemma-3-1B-테스트) |
| 두 기기 비교 | 이 사례에서는 생성은 Pi, 프롬프트 처리는 Jetson이 빠름. 빌드·조건이 달라 일반적인 성능비는 아님 | [Gemma 3 1B 성능 비교](Gemma-3-1B-Jetson-Nano와-Raspberry-Pi-5-비교) |

## 공부 자료

팀 공부 기준 강의: [STM32 입문 강의 몰아보기 | ARM, GPIO, ADC, UART까지 한 번에](https://www.youtube.com/watch?v=XOsyrZGZtR8) · 채널 [인사이드 임베디드](https://www.youtube.com/@%EC%A0%9C%EC%96%B4%EC%9F%81%EC%9D%B4) · 3시간 27분 · 17챕터

- [STM32 입문 1 구조와 ARM](STM32-입문-1-구조와-ARM): 강의 첫 챕터 "ARM이란?"(0:00\~13:32) 정리 · [상세](STM32-입문-1-구조와-ARM-상세)
- [MCU 펌웨어 기초](MCU-펌웨어-기초): MCU·STM32·펌웨어 큰그림 (NUCLEO-F103RB 기준)

## 문서

- [자동차 보드 후보 비교 (20만원 기준)](자동차-보드-후보-비교)
- [선행 연구 (비교 대상·쓸 부품)](선행-연구) · [상세](선행-연구-상세)
- [보드·모듈 후보 비교 (20만원 기준)](보드-모듈-후보-비교) — 보류 (삼성·세메스 설비 기준)
- [MCU·펌웨어 기초 상세 (NUCLEO-F103RB 기준)](MCU-펌웨어-기초-상세)
