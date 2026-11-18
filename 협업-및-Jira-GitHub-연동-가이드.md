# 협업 및 Jira · GitHub 연동 가이드

> **기준일: 2026-11-18** · 프로젝트 보드: [Jira `PJT` (관통 PJT 1,2팀)](https://buritto9617.atlassian.net/jira/software/projects/PJT/boards/2)

이 문서는 여러 레포지토리와 파트로 나뉘어 진행되는 프로젝트에서 팀원이 공통으로 따르는 **저장소 역할, Jira 보드 구조, GitHub ↔ Jira 커밋 연동 규칙, CI 검증 흐름**을 안내합니다.

---

## 1. 저장소 구성 (Multi-Repo 역할 분리)

| 저장소 | 주요 담당 | 관리 내용 |
| :--- | :--- | :--- |
| **[kevincms/ssafy-pjt-embedded-agent (Wiki)](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki)** | 팀 전체 | **기획·의사결정·시스템 아키텍처·운영 핸드북·학습 로드맵 허브** |
| **[aide-ecu](https://github.com/ssafy16-embbedded21-team1-2/aide-ecu)** | 임베디드 (보드 A · 보드 B) | 보드 A(`board_a/`, 열관리) · 보드 B(`board_b/`, 냉각팬) STM32CubeIDE 펌웨어, 공통 CAN 정의(`common/`), ECU CAN 명세(`docs/`) |
| **[RPI5_Agent_Docker](https://github.com/ssafy16-embbedded21-team1-2/RPI5_Agent_Docker)** | AI / 진단 Agent | RPi 5 Docker 진단 Agent, 호스트 CAN/UART 수집기, `systemd` 유닛, pytest·Ruff CI |
| **[ssafy_embedded_pjt_setup](https://github.com/ssafy16-embbedded21-team1-2/ssafy_embedded_pjt_setup)** | 공통 셋업 / 설계·학습 | STM32 CMake 시작 템플릿, CAN 아키텍처·Tool 상세 설계서, CAN 학습자료 1\~5장, HW 점검 로그 |

---

## 2. Jira (`PJT`) 에픽 구조

| 에픽 키 | 에픽 제목 | 담당 파트 | 포함 범위 요약 |
| :--- | :--- | :--- | :--- |
| **`PJT-1`** | 개발환경 구축 및 HW 검증 | 공통 / 초기 | 초기 키트·OS 셋업, 경량 LLM 기초 검증(`PJT-7`), RPi5 Dual CAN HAT 하드웨어 분리 점검(`PJT-17`) |
| **`PJT-8`** | 냉각팬 ECU 개발 | 보드 B (`NUCLEO-F103RB`) | 냉각팬 ECU 기능명세(`PJT-15`), **CAN ID 할당 규칙 협의(`PJT-16`)** 등 |
| **`PJT-18`** | 열관리 제어기 ECU 개발 | 보드 A (`NUCLEO-F103RB`) | 보드 A 기능명세(`PJT-19`), CAN 패킷 정의(`PJT-20`), AUTOSAR MCAL·센서·통신·제어(`PJT-21`\~`PJT-24`) |
| **`PJT-25`** | RPi5 엣지 AI 진단 Agent 개발 | RPi 5 AI 진단 Agent | Phase 1 파일럿(`PJT-12`, `PJT-13` 완료), 역할 라우팅·품질(`PJT-14` 완료), `systemd` 상시 기동(`PJT-26` 완료), **Phase 2 본 규약 연동(`PJT-27` 대기)** |

---

## 3. GitHub ↔ Jira 자동 연동 규칙 (`GitHub for Jira`)

GitHub Organization(`ssafy16-embbedded21-team1-2`)과 Jira 사이트 사이에 **GitHub for Jira** 앱이 양방향 연결되어 있습니다. 작업 시 아래 규칙대로 **Jira 이슈 키(`PJT-숫자`)**를 포함하면 Jira 이슈의 **개발(Development)** 영역에 커밋·브랜치·PR이 자동으로 표시됩니다.

### ① 커밋 메시지 (가장 중요)
```bash
git commit -m "PJT-16 docs: 보드 B CAN ID 초안 정리"
git commit -m "PJT-20 feat: 보드 A CAN 패킷 정의 추가"
git commit -m "[PJT-21] MCAL CAN 초기화 코드 구현"
```

### ② 브랜치 이름 · Pull Request 제목
* 브랜치 예: `feat/PJT-21-can-mcal`, `fix/PJT-16-can-id`
* PR 제목 예: `[PJT-20] 보드 A CAN 패킷 정의 및 송신 테스트`

### ③ Smart Commits (선택: 커밋으로 Jira 댓글·상태 변경)
```bash
git commit -m "PJT-16 fix: DLC 수정 #comment 8바이트로 수정 완료"
git commit -m "PJT-20 feat: 패킷 정의 완료 #done"
git commit -m "PJT-21 wip: 드라이버 세팅 시작 #in-progress"
```

### ⚠️ 주의사항
1. **대문자 형식 준수**: `pjt-16`(소문자)은 누락될 수 있으므로 반드시 **`PJT-16`**처럼 대문자로 적어 주세요.
2. **이메일 일치 필수**: Smart Commits(`#done`, `#comment`)와 작성자 매칭이 동작하려면 로컬 `git config user.email`과 Atlassian(Jira) 계정 이메일이 같아야 합니다.

---

## 4. `RPI5_Agent_Docker` 자동 CI 검증 (GitHub Actions)

* 워크플로 파일: [`RPI5_Agent_Docker/.github/workflows/ci.yml`](https://github.com/ssafy16-embbedded21-team1-2/RPI5_Agent_Docker/blob/main/.github/workflows/ci.yml)
* **트리거**: `main` 브랜치 `push` / `pull_request` 및 수동 실행(`workflow_dispatch`)
* **러너 및 액션**: `ubuntu-latest`, Node.js 24 네이티브 액션(`actions/checkout@v7`, `astral-sh/setup-uv@v10.3.3`)
* **검사 항목**:
  1. `uv sync --frozen` (`uv.lock` 고정 의존성 설치)
  2. `uv run --frozen ruff check .` 및 `uv run --frozen ruff format --check .`
  3. `uv run --frozen pytest -q` (현재 단위·통합 회귀 테스트 **166 passed**)
