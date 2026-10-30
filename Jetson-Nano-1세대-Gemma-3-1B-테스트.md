# Jetson Nano 1세대(15번)에서 Gemma 3 1B 구동 테스트

> 테스트 날짜: 2026-10-30  
> 목적: Jetson Nano에서 한국어 명령을 처리하고 로봇 제어용 JSON을 생성할 수 있는지 확인

## 주요 결과

| 항목 | 측정 결과 |
| --- | --- |
| 모델 | Gemma 3 1B IT, GGUF Q4_K_M (769 MB) |
| GPU 오프로딩 | 27/27 레이어 |
| 프롬프트 처리 | 58.98 tokens/s (81 tokens, 1,373 ms) |
| 토큰 생성 | 5.70 tokens/s (9회, 1,578 ms) |
| 명령 파싱 응답 시간 | 3.17초 |
| 모델 로딩 | 최초 약 6분, 캐시 후 6.57초 |

이 결과는 아래 환경과 테스트 입력에서 측정한 값이다. 모델의 출력 품질이나 로봇 시스템 전체의 안정성을 보장하는 수치는 아니다.

## 테스트 환경

| 항목 | 설정 |
| --- | --- |
| 보드 | Jetson Nano 1세대, 4GB LPDDR4 |
| CPU | Quad-core ARM Cortex-A57, 1.43 GHz, 4 threads |
| GPU | 128-core Maxwell, Compute Capability 5.3 |
| OS | Ubuntu 18.04 LTS, JetPack 4.6, Tegra R32.7.x |
| 커널 | 4.9.253-tegra |
| CUDA / 컴파일러 | CUDA 10.2 / GCC 8.5.0 |
| 추론 엔진 | llama.cpp build 5050, CUDA 패치 적용, kreier/llama.cpp-jetson 기반 |
| 모델 | ggml-org/gemma-3-1b-it-GGUF, Q4_K_M, vocabulary 262,144 |

## GPU 및 메모리 사용량

테스트 보고서에 기록된 모델 로딩 로그:

```text
load_tensors: offloading 26 repeating layers to GPU
load_tensors: offloading output layer to GPU
load_tensors: offloaded 27/27 layers to GPU
load_tensors:   CPU_Mapped model buffer size =   306.00 MiB
load_tensors:        CUDA0 model buffer size =   762.54 MiB
init:                CUDA0 KV buffer size    =    26.00 MiB (Context: 1024)
llama_context:       CUDA0 compute buffer    =   514.25 MiB
```

보고서에는 전체 시스템 RAM 사용량 1.06 GB, 가용 메모리 2.5 GB 이상, 스왑 사용량 0 MB가 기록되어 있다. Jetson Nano는 CPU와 GPU가 물리 메모리를 공유하므로 로그에 표시된 버퍼 크기와 시스템 메모리 수치를 단순 합산하면 안 된다. 측정 시점과 방법은 추가 확인이 필요하다. 카메라, 영상 처리 및 모터 제어를 동시에 실행한 상태의 메모리 안정성은 별도로 검증해야 한다.

## 한국어 및 제어 명령 테스트

### 일반 대화

입력: “안녕하세요! 자기소개 간단히 부탁해.”

한국어 자기소개 응답이 생성되었다. 이 예제만으로 다양한 한국어 문장에 대한 성능을 평가할 수는 없다.

### 로봇 명령을 JSON으로 변환

시스템 프롬프트:

```text
너는 물류 로봇의 제어기야. 오직 JSON 형식으로만 답해.
형식: {"target": "RED"|"BLUE"|"GREEN"|"PURPLE"|"ORANGE"|"YELLOW", "action": "PICK"|"PLACE"|"STOP"}
```

입력:

```text
파란색 구역으로 가서 짐을 집어 올려줘.
```

출력:

```json
{"target": "BLUE", "action": "PICK"}
```

위 단일 사례에서는 색상과 동작을 의도한 JSON 값으로 변환했다. 전체 명령 정확도나 JSON 형식 준수율은 여러 입력에 대한 추가 측정이 필요하다. 이 결과만으로 실제 로봇 동작까지 검증된 것은 아니다.

## 실행 예시

아래 경로와 명령은 테스트 환경 기준이다. 모델 경로와 실행 파일 위치는 환경에 맞게 수정한다. 메모리 로그의 context는 1024이며 아래 실행 예시의 context는 2048이므로 메모리 사용량이 다를 수 있다.

### CLI

```bash
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
llama-cli -m /home/jetbot/models/gemma-3-1b-it-Q4_K_M.gguf -ngl 27 -c 2048 -cnv
```

### 서버

```bash
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
llama-server -m /home/jetbot/models/gemma-3-1b-it-Q4_K_M.gguf \
  -ngl 27 -c 2048 --host 0.0.0.0 --port 8080
```

접속 주소는 `http://<Jetson-IP>:8080/`이다. 0.0.0.0은 네트워크 인터페이스에 서버를 노출하므로 신뢰할 수 있는 네트워크에서 사용한다.

## 해석 및 후속 검증

- 최초 로딩에는 CUDA PTX JIT 컴파일이 포함되었으며, 이후 캐시를 사용한 로딩은 6.57초로 기록되었다. 최초 로딩 시간은 환경과 캐시 상태에 따라 달라질 수 있다.
- 명령 파싱에 3.17초가 걸린 사례를 확인했다. 이 값은 입력 및 출력 길이, 모델 로딩 상태, 부하에 따라 달라질 수 있으며 즉각적인 정지나 저수준 모터 제어를 위한 실시간 응답을 보장하지 않는다.
- 다양한 색상·동작, 모호한 명령, 잘못된 JSON, 반복 실행과 카메라 동시 실행 시 메모리 및 지연 시간을 추가 측정한다. 실제 제어 전에는 JSON 스키마와 허용값을 검증한다.

## 참고

- 원본: gemma3_1b_test_report.md
- 모델: https://huggingface.co/ggml-org/gemma-3-1b-it-GGUF
- Jetson용 llama.cpp: https://github.com/kreier/llama.cpp-jetson