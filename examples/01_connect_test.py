"""연결 테스트: 버전, 로봇 모델, 현재 관절각/TCP, 에러코드 출력 (로봇을 움직이지 않음)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_factory import check, get_robot, run_main  # noqa: E402


def main():
    robot = get_robot()
    try:
        print("SDK 버전        :", check(robot.GetSDKVersion(), "GetSDKVersion"))
        print("컨트롤러 IP     :", check(robot.GetControllerIP(), "GetControllerIP"))
        model, web_ver, ctrl_ver = check(robot.GetSoftwareVersion(), "GetSoftwareVersion")
        print("로봇 모델       :", model)
        print("WebApp 버전     :", web_ver)
        print("컨트롤러 버전   :", ctrl_ver)
        print("관절각(deg)     :", check(robot.GetActualJointPosDegree(), "GetActualJointPosDegree"))
        print("TCP(mm,deg)     :", check(robot.GetActualTCPPose(), "GetActualTCPPose"))
        print("에러코드[main,sub]:", check(robot.GetRobotErrorCode(), "GetRobotErrorCode"))
        print("\n✅ 연결 테스트 통과")
    finally:
        robot.CloseRPC()


if __name__ == "__main__":
    run_main(main)
