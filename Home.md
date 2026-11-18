> **프로젝트 문서 (초안 · 팀 확인 전):** [01 프로젝트 정의서](01-프로젝트-정의서) · [02 시스템 구성 및 관측 명세서](02-시스템-구성-및-관측-명세서) · [03 장애 시나리오 및 검증표](03-장애-시나리오-및-검증표)

SSAFY 관통 PJT(차량용 분산 ECU CAN 진단 Agent)의 팀 허브 위키입니다.

* **기간**: 2026-10-30 \~ 2026-12 (예정)
* **Jira 보드**: [관통 PJT 1,2팀 (`PJT`)](https://buritto9617.atlassian.net/jira/software/projects/PJT)
* **관련 저장소**:
  * [ssafy-pjt-embedded-agent](https://github.com/kevincms/ssafy-pjt-embedded-agent) (팀 기획·위키)
  * [aide-ecu](https://github.com/ssafy16-embbedded21-team1-2/aide-ecu) (보드 A·B STM32 `NUCLEO-F103RB` 펌웨어 · `common/` CAN 정의 · `docs/` 명세)
  * [RPI5_Agent_Docker](https://github.com/ssafy16-embbedded21-team1-2/RPI5_Agent_Docker) (RPi 5 Docker 진단 Agent · 호스트 수집기 · CI)
  * [ssafy_embedded_pjt_setup](https://github.com/ssafy16-embbedded21-team1-2/ssafy_embedded_pjt_setup) (STM32 시작 템플릿 · CAN 아키텍처 설계 · 학습자료)

## 현재 확정 현황 및 진행 단계 (2026-11-18)

| 항목 | 현재 상태 | 상세 페이지 |
| :--- | :--- | :--- |
| **시스템 아키텍처 / 보드 확정** | **확정 (2026-11-17)**: 보드 A·B **`NUCLEO-F103RB` 2대** + **RPi 5 (`can0`)** 단일 Classic CAN (`500 kbit/s`) · `NUCLEO-G474RE`/CAN FD 배제 | [시스템 아키텍처 및 CAN 설계](시스템-아키텍처-및-CAN-설계) · [자동차 보드 선정](자동차-보드-선정) |
| **RPi5 진단 Agent 운영** | **Phase 1·자동화·라우팅 완료 (`PJT-12`, `PJT-13`, `PJT-14`, `PJT-26`)**: Docker Agent + 호스트 `hw_collector` + `systemd` 재부팅 복구 검증 | [RPi5 진단 Agent 운영 가이드](RPi5-진단-Agent-운영-가이드) |
| **보드 A·B 본 규약 (Phase 2)** | **협의 중 (`PJT-16`, `PJT-20`, `PJT-27`)**: 보드 A/B 정식 CAN ID · 바이트 배치 · 주기 · 고장 기준 확정 대기 | [시스템 아키텍처 및 CAN 설계](시스템-아키텍처-및-CAN-설계#4-can-연동-단계별-현황) |
| **팀 협업 · GitHub/Jira 연동** | **적용 완료**: `PJT-숫자` 커밋/PR 자동 연동 (`GitHub for Jira`) + `RPI5_Agent_Docker` Ruff/Pytest CI | [협업 및 Jira · GitHub 연동 가이드](협업-및-Jira-GitHub-연동-가이드) |
| 보드·모듈 선정 (삼성·세메스 설비 기준) | 보류 (2026-11-02 · 내용은 그대로 둠) | [보드 모듈 선정](보드-모듈-선정) |

## 테스트 기록

2026-10-30 · 모델: Gemma 3 1B IT, GGUF Q4_K_M (769 MB)

| 테스트 | 한 줄 결과 | 페이지 |
|---|---|---|
| Gemma 3 1B · Jetson Nano 1세대 | GPU 오프로딩으로 실행. 생성 5.70 tokens/s · 프롬프트 처리 58.98 tokens/s | [Jetson Nano 1세대 Gemma 3 1B 테스트](Jetson-Nano-1세대-Gemma-3-1B-테스트) |
| Gemma 3 1B · Raspberry Pi 5 | CPU만으로 실행. 생성 12.10\~12.30 tokens/s · 프롬프트 처리 37.90\~43.00 tokens/s (llama-cli 사례) | [Raspberry Pi 5 Gemma 3 1B 테스트](Raspberry-Pi-5-Gemma-3-1B-테스트) |
| 두 기기 비교 | 이 사례에서는 생성은 Pi, 프롬프트 처리는 Jetson이 빠름. 빌드·조건이 달라 일반적인 성능비는 아님 | [Gemma 3 1B 성능 비교](Gemma-3-1B-Jetson-Nano와-Raspberry-Pi-5-비교) |

## 공부 자료

* **팀 온보딩 로드맵**: [팀 학습 자료 로드맵 (STM32 · Classic CAN)](팀-학습-자료-로드맵)

팀 공부 기준 강의: [STM32 입문 강의 몰아보기 | ARM, GPIO, ADC, UART까지 한 번에](https://www.youtube.com/watch?v=XOsyrZGZtR8) · 채널 [인사이드 임베디드](https://www.youtube.com/@%EC%A0%9C%EC%96%B4%EC%9F%81%EC%9D%B4) · 3시간 27분 · 17챕터

- [STM32 입문 1 구조와 ARM](STM32-입문-1-구조와-ARM): 강의 첫 챕터 "ARM이란?"(0:00\~13:32) 정리 · [상세](STM32-입문-1-구조와-ARM-상세)
- [MCU 펌웨어 기초](MCU-펌웨어-기초): MCU·STM32·펌웨어 큰그림 (NUCLEO-F103RB 기준)

## 문서

- [자동차 보드 후보 비교 (20만원 기준)](자동차-보드-후보-비교)
- [선행 연구 (비교 대상·쓸 부품)](선행-연구) · [상세](선행-연구-상세)
- [보드·모듈 후보 비교 (20만원 기준)](보드-모듈-후보-비교) — 보류 (삼성·세메스 설비 기준)
- [MCU·펌웨어 기초 상세 (NUCLEO-F103RB 기준)](MCU-펌웨어-기초-상세)
