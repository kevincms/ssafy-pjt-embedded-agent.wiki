# RPi5 진단 Agent 운영 가이드

> **기준일: 2026-11-18** · 적용 대상: `RPI5_Agent_Docker` (`main`) 및 팀 RPi 5 (`pi32`, ARM64 Debian 13 Trixie)
>
> 이 문서는 팀원이 RPi 5 진단 Agent의 동작 구조, 원격 API 확인 방법, `systemd` 상시 서비스, LLM 라우팅·품질 가드레일 동작을 이해하고 운영할 수 있도록 정리한 핸드북입니다.

---

## 1. 런타임 구성 (호스트 ↔ Docker 경계)

`agent` 컨테이너(`compose.yaml`)는 `read_only: true`, `cap_drop: ALL`, `no-new-privileges: true`, 일반 사용자(`UID 10001`), 메모리 `768 MiB`(`memory.max=805306368`)·CPU `1.0`코어 제한으로 실행됩니다. `can0`(`AF_CAN`)와 `/dev/ttyACM*` 접근은 호스트 읽기 전용 수집 데몬에 분리했습니다.

| 구성 요소 | 실행 위치 | 바인딩 주소 / 포트 | 역할 |
| :--- | :--- | :--- | :--- |
| **`rpi5-can0.service`** | 호스트 (`root`, oneshot) | `can0` (`500 kbit/s`) | 부팅 시 `can0` 기동 (`restart-ms 100`, `qlen 1024`; HAT 미장착 시 오류 없이 스킵) |
| **`rpi5-hw-collector.service`** | 호스트 (`pi`, `scripts/run_hw_collector.py`) | Docker bridge `:8090` | `can0` + ST-LINK VCP UART 읽기 전용 수집 및 `/health`, `/snapshot/can`, `/snapshot/uart` JSON 제공 |
| **`rpi5-agent-llama.service`** | 호스트 (`pi`, `llama-server`) | `127.0.0.1`, Docker bridge `:8080` | `Qwen 2.5 3B Instruct Q4_K_M` (`local-qwen`, `-t 4 -c 2048`) 상시 추론 서버 |
| **`rpi5-agent-agent-1`** | ARM64 Docker 컨테이너 | `127.0.0.1:8000` (`restart=unless-stopped`) | FastAPI + LangGraph 진단 워크플로, 결정적 판정 + 하이브리드 LLM 요약 |

* **핫플러그 / 미연결 내성**: `rpi5-hw-collector`는 `can0`이나 `/dev/ttyACM0`이 연결되지 않았을 때도 죽지 않고 1초 간격으로 재시도하며, HTTP `:8090`은 계속 살아 있어 Agent가 `"어댑터 DOWN / 텔레메트리 미수신"` 상태를 정확히 판정할 수 있습니다.

---

## 2. 팀원 PC에서 API / Swagger 확인하기

보안상 Agent API는 RPi 5의 `127.0.0.1:8000`에만 바인딩되어 있습니다. PC에서 Tailscale 연결 후([원격 접속 가이드](Raspberry-Pi-5-Tailscale-원격-접속-가이드)) SSH 포트포워딩으로 접속하세요.

```bash
ssh -N -L 18000:127.0.0.1:8000 pi@<Pi_Tailscale_IP>
```

PC 브라우저에서 `http://127.0.0.1:18000/docs`에 접속하면 Swagger UI로 바로 테스트할 수 있습니다.

### 주요 엔드포인트
* `GET /health`: Agent 상태, 현재 모드(`"fixture"` 또는 `"live"`), `llm_enabled` 확인
* `GET /capabilities`: 활성 프로필(`product`), 허용 도구 목록, `physical_collection` 여부, 판정 명세 ID(`hw-test-f103-v1` 또는 `LIVE_SPECIFICATION=aide_ecu` 설정 시 `aide-ecu-v1`) 확인
* `POST /diagnose`: 진단 실행 (`use_llm: false|true`, `llm_target: "auto"|"local"|"external"`)
  * 참고: 실제 LLM 추론 중에는 추가 `/diagnose` 요청에 `HTTP 429`로 동시 실행을 1건으로 제한하며, `/health`는 계속 `200 OK`를 유지합니다.
* `POST /verify`: `fixture-acceptance-v1` 13종 가상 기준 케이스 일괄 검증

---

## 3. 하이브리드 LLM 라우팅 및 의미 가드레일 (`PJT-14`)

| 조건 (`use_llm=true`) | 선택 경로 (`reason`) | 동작 방식 |
| :--- | :--- | :--- |
| **`llm_target="auto"` + 모든 finding이 `info` (정상)** | `template` (`deterministic_template`) | LLM 호출 없이 결정적 정상 템플릿 즉시 반환 (`0토큰`) |
| **`llm_target="auto"` + `error` finding 포함** | `pamout` (`error_findings`) | 외부 API(`EXTERNAL_LLM_ENABLED=true` 시) 우선 호출 |
| **`llm_target="auto"` + `warning` finding 포함** | `pamout` (`warning_findings`) | `auto_prefer_external_for_warnings=True` 기본 정책으로 외부 API 우선 호출 |
| **`llm_target="local"` (또는 외부 API 미사용)** | `local` (`explicit_local` / `local_default`) | 호스트 `local-qwen` 호출 (`auto`에서 외부 비활성 시 `local_default`) |
| **외부 API 오류·타임아웃(`OpenAITimeoutError` 등)** | 폴백 금지 (단일 시도) | 검증되지 않은 Qwen 추론으로 순환 우회하지 않고 결정적 findings와 코드 요약 보존 |

### 의미 가드레일 및 오류 관측성
* **긍정형 프롬프트 + 코드 검증 (`validate_explanation_semantics`)**: 소형 모델에 `"보호 해제"` 등 금지 단어를 유도하던 부정어 나열 프롬프트를 점검 대상 중심의 긍정형 지시로 교체하고, 금지 제어 동작(`forbidden_control_action`), 정상→고장 모순(`healthy_contradiction`), 과거 크래시 현재 단정(`historical_crash_as_current`), 미검증 소스 위치 추측(`unverified_symbol_claim`)을 코드에서 자동 차단합니다.
* **비밀 없는 오류 관측성**: 출력 형식 검증이나 의미 가드레일에서 거절되면 원문이나 키를 노출하지 않고 `llm_error_detail`과 `llm_routing.attempts[].error_detail`에 `field=...,type=...,len=...` 또는 `semantic_violation:...` 요약만 남깁니다.

---

## 4. 운영 점검 명령어 (`pi32` SSH 접속 후)

```bash
# 1) 시스템 서비스 상태 확인
systemctl is-enabled rpi5-can0.service rpi5-hw-collector.service rpi5-agent-llama.service docker.service
systemctl status rpi5-can0.service rpi5-hw-collector.service rpi5-agent-llama.service --no-pager

# 2) CAN 인터페이스 및 수집기/Agent 헬스체크
ip -details link show can0
curl -sS http://172.17.0.1:8090/health
curl -sS http://127.0.0.1:8000/health

# 3) 컨테이너 상태 및 cgroup 메모리 제한 확인 (805306368 = 768 MiB)
cd ~/RPI5_Agent_Docker
docker compose ps
docker exec rpi5-agent-agent-1 cat /sys/fs/cgroup/memory.max
```

> **주의**: 컨테이너나 환경 설정을 다시 띄울 때 라이브 모드를 쓰려면 `.env` 또는 실행 환경에서 `EVIDENCE_PROVIDER=http_collector`를 지정해야 합니다 (`compose.yaml` 기본값은 가상 모드 `fixture`). 보드 A·B 3-노드 주기 CAN(`0x080`/`0x180`/`0x1C0`) 모드를 쓰려면 추가로 `LIVE_SPECIFICATION=aide_ecu`를 지정합니다(`AIDE_B_FAULT_ENCODING=code|bitmask`, `AIDE_INCLUDE_UART=false|true`). API 키나 `.env` 원문, 호스트 비밀번호는 Git·Wiki·Jira에 절대 커밋하지 않습니다.

---

## 5. 실기기 열 안정성 및 재부팅 검증 요약
* **120초 연속 LLM 고부하 열 검증 (2026-11-17)**: 교체 RPi 5(`Active Cooler` 장착)에서 `qwen2.5-3b-instruct-q4_k_m.gguf` (`-t 4`) 120초 연속 추론(3회 완주) + 30초 쿨다운 측정 결과, 유휴 `49.05~49.60°C` → 최고 `67.75°C` (`cooling_state=2`, `pwm1=125`, 최대 `5,242 RPM`) → 쿨다운 후 `54.00°C`를 기록했고 전 구간 **`get_throttled=0x0`**, ARM `2,400.0 MHz` 고정 유지(`5.80 / 5.77 / 5.77 t/s`)를 확인했습니다.
* **재부팅 무개입 자동 복구 검증 (2026-11-18, `PJT-26`)**: 실제 재부팅 후 수동 개입 없이 `docker`, `rpi5-can0`, `rpi5-hw-collector`, `rpi5-agent-llama` 및 `rpi5-agent-agent-1` (`mode="live"`) 자동 기동과 `local-qwen` 추론까지 재검증했습니다. (재부팅 직후 `llama-server` 모델 로딩 약 31초 동안에는 `llm_status="unavailable"`이 반환되고 로딩 완료 후 정상 응답합니다.)
