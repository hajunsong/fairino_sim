"""시뮬레이터/실기 공통 연결 진입점.

모든 스크립트는 get_robot() 으로만 로봇에 연결한다.
config.yaml 의 target 한 줄로 sim(Docker SimMachine) <-> real(실제 FR5) 전환.
반환 객체는 FAIRINO 공식 SDK 의 Robot.RPC 그대로이므로, 이후 코드는 실기와 100% 동일하다.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.yaml"


class RobotConnectError(RuntimeError):
    pass


def load_config(path: Path = CONFIG_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _import_sdk(sdk_path: str):
    sdk_dir = Path(os.path.expandvars(sdk_path)).expanduser()
    if not (sdk_dir / "fairino" / "Robot.py").exists():
        raise RobotConnectError(
            f"FAIRINO SDK를 찾을 수 없습니다: {sdk_dir}\n"
            "  → setup_env.ps1 을 먼저 실행하세요."
        )
    if str(sdk_dir) not in sys.path:
        sys.path.insert(0, str(sdk_dir))
    from fairino import Robot  # noqa: E402

    return Robot


def check(ret, what: str):
    """SDK 반환값 검사. 0 이 아니면 예외. (err, value...) 튜플이면 값 부분을 반환."""
    err = ret[0] if isinstance(ret, (tuple, list)) else ret
    if err != 0:
        raise RuntimeError(f"{what} 실패 (에러코드 {err})")
    if isinstance(ret, (tuple, list)):
        return ret[1] if len(ret) == 2 else ret[1:]
    return None


def run_main(fn) -> None:
    """예제 진입점 래퍼: 연결 실패/SDK 오류를 트레이스백 대신 메시지로 출력하고 exit 1."""
    try:
        fn()
    except RobotConnectError as e:
        print(f"\n❌ 연결 실패: {e}")
        sys.exit(1)
    except (RuntimeError, AssertionError, TimeoutError) as e:
        print(f"\n❌ 실패: {e}")
        sys.exit(1)


def get_robot(target: str | None = None, config: dict | None = None):
    cfg = config or load_config()
    target = target or cfg["target"]
    if target not in ("sim", "real"):
        raise RobotConnectError(f"config.yaml target 값이 잘못됨: {target!r} (sim|real)")

    ip = cfg[target]["ip"]

    if target == "real" and cfg["real"].get("confirm", True):
        print(f"\n⚠  실제 로봇({ip})에 연결합니다. 주변 안전을 확인하세요.")
        print(f"   전역 속도는 {cfg['real']['max_speed']}% 로 제한됩니다.")
        if input("   계속하시겠습니까? [y/N] ").strip().lower() != "y":
            raise RobotConnectError("사용자가 실기 연결을 취소했습니다.")

    Robot = _import_sdk(cfg["sdk_path"])
    print(f"[robot_factory] target={target} ip={ip}")
    robot = Robot.RPC(ip)

    if not Robot.RPC.is_connect:
        raise RobotConnectError(
            f"{target} 로봇({ip}) 연결 실패.\n"
            + ("  → docker\\start_sim.ps1 로 SimMachine이 실행 중인지, 포트 매핑을 확인하세요."
               if target == "sim" else
               "  → 네트워크 케이블/PC IP(192.168.58.x 대역)/컨트롤러 전원을 확인하세요.")
        )

    if target == "real":
        check(robot.SetSpeed(int(cfg["real"]["max_speed"])), "SetSpeed(실기 속도 제한)")

    return robot
