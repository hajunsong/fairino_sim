"""상태 확인/에러 클리어: 에러코드 조회 후 --reset 옵션이면 ResetAllError 실행."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_factory import check, get_robot, run_main  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true", help="모든 에러 클리어")
    args = ap.parse_args()

    robot = get_robot()
    try:
        main_code, sub_code = check(robot.GetRobotErrorCode(), "GetRobotErrorCode")
        print(f"에러코드: main={main_code} sub={sub_code}")
        print("동작 완료 여부:", check(robot.GetRobotMotionDone(), "GetRobotMotionDone"))
        if args.reset:
            check(robot.ResetAllError(), "ResetAllError")
            print("ResetAllError 완료 →", check(robot.GetRobotErrorCode(), "GetRobotErrorCode"))
    finally:
        robot.CloseRPC()


if __name__ == "__main__":
    run_main(main)
