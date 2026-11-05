[[STM32 보드 등록 템플릿]]을 보드별 새 페이지로 복사해 작성합니다. 템플릿에는 기록할 항목과 입력 자리가 있으며, 작성 방법과 명령 예시는 이 문서에서 확인합니다.

## 기록 상태와 근거

입력 자리를 해당 보드의 값으로 바꾸고 확인하지 않은 값은 추정하지 않습니다.

| 표기 | 의미 |
|---|---|
| 미확인 | 값이나 수행 여부를 아직 확인하지 않음 |
| 미수집 | 해당 원시 데이터를 읽거나 확보하지 않음 |
| 미검증 | 기능이나 동작의 성공 여부를 검사하지 않음 |
| 미수행 | 해당 작업을 실행하지 않았음을 확인함 |
| 해당 없음 | 해당 보드나 구성에 적용되지 않음 |

팩 정의와 실물 조회값을 구분합니다. 타깃 팩 설치, 보드 접속, 메모리 읽기, 실제 통신은 각각 별도로 검증합니다. 조회값에는 도구, 주소·접근 폭, 조회 시각, 원시값 또는 로그 경로를 기록합니다. 실제 동작 클록은 설정에서 계산한 값과 외부 측정값을 구분합니다.

## 전용 타깃과 타깃 팩

등록된 타깃이 있어도 이번 세션이 cortex_m을 사용했다면 전용 타깃 접속 성공으로 기록하지 않습니다. 팩의 Flash 알고리즘 정의와 실제 쓰기·삭제 성공도 별개입니다. 보드 등록을 위해 펌웨어를 변경할 필요는 없습니다.

팩 설치 계정과 PyOCD 실행 계정을 확인합니다. 호스트에 설치한 팩을 컨테이너에서도 바로 사용할 수 있다고 가정하지 않습니다.

| 보드 | 팩 검색 인자 | PyOCD 전용 타깃 이름 | 팀 RPi 설치 예시 (2026-11-05) |
|---|---|---|---|
| NUCLEO-F103RB | stm32f103rb | stm32f103rb | Keil.STM32F1xx_DFP 2.4.1 |
| NUCLEO-G474RE | stm32g474re | stm32g474retx | Keil.STM32G4xx_DFP 2.2.0 |

팀 RPi에서 실행한 설치 명령입니다. 실제 등록 시에는 해당 실행 환경의 설치 버전과 타깃 목록을 조회해 기록합니다.

~~~bash
pyocd pack install stm32f103rb
pyocd pack install stm32g474re
~~~

## 메모리 맵

show map 또는 target.memory_map의 영역을 한 행씩 기록합니다. 영역 이름과 배치는 팩마다 다를 수 있습니다. 정의만 조회한 경우 실물 메모리 크기를 측정했다고 기록하지 않습니다.

SRAM·CCM·별칭 영역이 여러 개이면 같은 물리 메모리인지 확인한 뒤 총용량을 계산합니다. Flash 페이지·섹터 크기에도 출처를 기록합니다. 특정 주소 읽기 성공만으로 전체 영역이 유효하다고 판단하지 않습니다.

## SVD와 주변장치 레지스터

SVD는 계열 공통 정의를 포함할 수 있습니다. 목록에 나타난 모든 주변장치가 해당 MCU에 존재하거나 동작 중이라고 기록하지 않습니다. 팀 F103RB에서 로드한 STM32F103xx의 53개는 정의 개수이며 실물 주변장치 개수 측정값이 아닙니다.

실시간 상태를 조회했다면 템플릿의 레지스터 표에 레지스터마다 행을 추가합니다. 조회하지 않은 항목은 미수집으로 남깁니다.

읽기로 상태가 바뀌는 레지스터·FIFO는 매뉴얼의 읽기 동작을 확인한 후 수집합니다. 실행 중 순차 조회값은 동일 시점 스냅샷이 아닐 수 있으므로 정지 여부와 조회 시각·순서를 기록합니다. 레지스터 상태만으로 배선이나 실제 송수신 성공을 확정하지 않습니다.

## USB와 펌웨어 식별

USB 버스·장치 번호와 ttyACM 이름은 재연결 시 바뀔 수 있습니다. MCU UID와 ST-LINK 시리얼은 별개입니다. ST-LINK 펌웨어 버전이 도구마다 다르면 원문을 각각 보존합니다.

초기 SP·Reset 벡터만으로 펌웨어 이름·버전이나 정상 동작을 확정하지 않습니다. ELF·BIN 경로와 해시에는 실제 탑재 이미지와의 일치 검증 상태도 기록합니다.

## 기본 조회 명령 예시

타깃과 프로브 ID를 실물 보드에 맞게 바꾼 뒤 실행하고 출력을 보관합니다.

~~~bash
pyocd --version
command -v pyocd
pyocd pack show
pyocd list --targets
pyocd list

# G474RE 조회 시 stm32g474retx 사용
TARGET=stm32f103rb
STLINK_UID='pyocd list에서 확인한 해당 프로브의 Unique ID'
pyocd commander --no-config --target "$TARGET" --uid "$STLINK_UID" \
    --connect attach --frequency 1000000 \
    -O auto_unlock=false -O resume_on_disconnect=false \
    -c "status; show map; show peripherals; status; exit"
~~~

이 예시는 메모리 맵·주변장치 정의·실행 상태를 조회합니다. 주변장치 레지스터 실시간 값이나 Flash 쓰기 성공을 검증하지 않습니다. 추가 조회·변경을 수행했다면 실제 명령과 영향 범위를 따로 기록합니다.

[PyOCD 타깃 지원](https://pyocd.io/docs/target_support.html) · [조회 명령 설명](https://pyocd.io/docs/command_reference.html)

## 작성 예시 참고

[Hoyneed NUCLEO-F103RB 보드 기록](https://github.com/kevincms/ssafy-pjt-embedded-agent/wiki/Hoyneed-NUCLEO%E2%80%90F103RB-%EB%B3%B4%EB%93%9C-%EA%B8%B0%EB%A1%9D)을 참고하세요. F103RB는 전용 타깃 실물 접속까지 확인했고 G474RE는 팩 등록과 정의 확인까지만 수행했습니다. 각 보드의 실제 검증 결과를 별도로 작성합니다.
