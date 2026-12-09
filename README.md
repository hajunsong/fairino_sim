# FAIRINO FR5 시뮬레이터 (공식 SimMachine Docker on Windows)

FAIRINO 공식 가상 컨트롤러(SimMachine Docker 이미지)를 **Windows Docker Desktop**에서 실행하고,
실제 FR5와 **동일한 Python SDK 코드**로 동작을 미리 검증한다.
시뮬 ↔ 실기 전환은 `config.yaml`의 `target` 한 줄.

> 공식 지원 호스트는 Ubuntu 18.04입니다. Windows Docker Desktop은 비공식이라 포트 매핑으로 우회합니다.
> (컨테이너 IP 192.168.58.2 는 Windows에서 직접 접근 불가 → `127.0.0.1` + 포트 매핑)

## 1. 사전 준비 (최초 1회)
1. **Docker Desktop for Windows** 설치 (WSL2 백엔드, Linux containers). 조직 규모에 따라 유료 구독 필요 여부 확인.
2. fairino.support 의 "FAIRINO SimMachine Docker"에서 `FAIRINOSimMachine.tar` 다운로드 → 로컬 디스크(예: `D:\fairino_docker\`)에 저장.
   - **실제 로봇 컨트롤러와 같은 버전**을 받는 것이 가장 좋다.
3. 이미지 로드:
   ```powershell
   docker load -i D:\fairino_docker\FAIRINOSimMachine.tar
   docker images   # fairino_simmachine:latest 확인
   ```
4. Python 환경 + SDK (컨트롤러 버전에 맞는 태그):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\setup_env.ps1 -SdkTag v2.3.1_robot_v4.0.1   # 컨트롤러 4.0.1 예시
   ```

> 이 폴더는 네트워크 공유(`\\192.168.0.2\...`)이고 이 PC의 실행 정책이 기본값이라 `.\스크립트.ps1` 형태는 차단됩니다.
> 모든 스크립트는 `powershell -ExecutionPolicy Bypass -File <스크립트>` 형태로 실행하세요.

## 2. 시뮬레이터 실행
```powershell
powershell -ExecutionPolicy Bypass -File .\docker\start_sim.ps1      # 기동 (최초엔 컨테이너 생성, XML-RPC 응답까지 대기)
powershell -ExecutionPolicy Bypass -File .\docker\inspect_ports.ps1  # 최초 1회: 실제 LISTEN 포트 확인 → ports.txt 갱신 후 reset
powershell -ExecutionPolicy Bypass -File .\docker\stop_sim.ps1       # 정지
powershell -ExecutionPolicy Bypass -File .\docker\reset_sim.ps1      # 컨테이너 초기화(재생성)
```
WebApp: `http://localhost:8088` (admin / 123) — 포트는 `docker\ports.txt` 기준.
로봇 모델이 FR5가 아니면 WebApp에서 변경(필요 시 FAIRINO에 유지보수 비밀번호 문의).

## 3. 테스트
```powershell
$py = "$env:LOCALAPPDATA\fairino_sim\.venv\Scripts\python.exe"
& $py examples\01_connect_test.py   # 연결/버전/모델/관절각 (안 움직임)
& $py examples\02_motion_test.py    # 홈 → MoveJ → MoveL → 복귀 (WebApp 3D 화면에서 확인)
                                    # target: real 이면 기본 차단 (HOME을 현장에 맞게 수정 후 --allow-real)
& $py examples\03_status.py --reset # 에러 조회/클리어
```

## 4. 실기 전환
`config.yaml` → `target: real`. 연결 전 y/n 확인, 전역 속도 `real.max_speed`(기본 10%)로 제한.
(주의: 이후 코드에서 `SetSpeed`를 다시 호출하면 상한이 풀린다.)

## 코드 작성 규칙
```python
from robot_factory import get_robot, check
robot = get_robot()                       # 반환값은 공식 SDK의 Robot.RPC 그대로
check(robot.MoveJ(joints, 0, 0, vel=20), "MoveJ")
```

## 알려진 제약 / 대안
- Docker Desktop의 `--privileged` 컨테이너 기동 실패, 또는 포트 매핑으로 안 되는 기능이 있으면
  → WSL2 Ubuntu 안에서 SDK 실행(192.168.58.2 직접) → 안 되면 네이티브 Ubuntu PC.
- SDK ↔ 컨트롤러 버전 불일치 시 연결 단계(TLS 상태 확인 등)에서 실패할 수 있음 → 태그를 맞출 것.
- `frcobot_ros2` + SimMachine 조합은 체크섬 오류 미해결 이슈 있음 (GitHub issue #12). Python SDK와는 무관.

참고: [FAIRINO SimMachine Docker 매뉴얼](https://fairino-doc-en.readthedocs.io/latest/VMMachine/controller_docker_machine.html),
[fairino-python-sdk](https://github.com/FAIR-INNOVATION/fairino-python-sdk)
