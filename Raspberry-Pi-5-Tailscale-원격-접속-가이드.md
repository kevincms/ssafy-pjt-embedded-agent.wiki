# Raspberry Pi 5 Tailscale 원격 접속 가이드

Tailscale을 이용하면 인터넷에 연결된 PC에서 Pi의 사설 주소로 SSH 접속할 수 있습니다. 네트워크 환경에 따라 직접 연결 또는 중계 연결이 사용되며 속도는 달라집니다.

## 준비

- Pi에 인터넷 연결과 초기 터미널 접근이 필요합니다. 모니터·키보드를 연결하거나 같은 네트워크에서 SSH로 접속합니다.
- Raspberry Pi Imager에서 설정한 사용자명, 호스트 이름, 비밀번호를 사용하세요. SSH가 활성화되어 있어야 합니다.
- USB-C 직결은 USB gadget 네트워크가 별도로 설정된 경우에만 사용할 수 있습니다. IP 주소는 각 설정에 따라 다릅니다.

```powershell
ssh <사용자명>@<호스트이름>.local
```

## Pi에 설치 및 인증

공식 [Linux 설치 가이드](https://tailscale.com/download/linux)를 참고하세요. 설치 스크립트를 사용하는 경우 실행 전에 내용을 확인합니다.

```bash
curl -fsSL https://tailscale.com/install.sh -o tailscale-install.sh
less tailscale-install.sh
sh tailscale-install.sh
sudo tailscale up
tailscale ip -4
```

출력된 인증 URL을 본인의 브라우저에서 열어 해당 tailnet에 로그인합니다. `tailscale ip -4`로 표시되는 주소를 확인하세요. 인증 링크는 다른 사람에게 공유하지 마세요.

```bash
sudo systemctl enable --now tailscaled
sudo systemctl status tailscaled
tailscale status
```

## PC에서 SSH 접속

1. [PC용 Tailscale](https://tailscale.com/download)을 설치하고 Pi에 접근 권한이 있는 tailnet에 로그인합니다. 같은 계정을 쓰거나, 별도 계정에서 기기 공유 또는 접근 정책을 이용할 수 있습니다.
2. Pi에서 확인한 Tailscale IPv4 주소로 접속합니다. 사용자는 Pi의 Linux 계정입니다.

```powershell
ssh <Pi사용자명>@<Pi의_Tailscale_IP>
```

Tailscale 연결과 별도로 Pi의 SSH 서버가 실행 중이어야 하고, 사용자 계정 인증 및 tailnet 접근 정책이 허용되어야 합니다. 호스트 키를 확인한 뒤 계정의 비밀번호 또는 SSH 키로 인증합니다.

## 문제 해결

- 양쪽 기기의 인터넷 연결과 Tailscale 실행 상태를 확인합니다: `tailscale status`.
- Pi의 SSH 서비스 확인: `sudo systemctl status ssh`.
- IP 확인: `tailscale ip -4`. PC와 Pi가 같은 tailnet에 있거나 기기 공유 및 정책으로 접근이 허용되었는지 확인합니다.
- 기기 공유는 [관리 콘솔](https://login.tailscale.com/admin/machines)에서 해당 장치의 공유 기능을 이용합니다. 허용 범위와 정책을 확인하세요.
