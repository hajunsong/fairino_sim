"""동작 테스트: 활성화 → 자동모드 → 홈 MoveJ → J1 +10° MoveJ → 홈 복귀 → Z +50mm MoveL → 홈 복귀.

각 단계의 SDK 반환코드가 0인지, 이동 후 관절각이 목표와 일치하는지 확인한다.
SimMachine WebApp 3D 화면을 열어두고 실행하면 움직임을 눈으로 확인할 수 있다.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_factory import RobotConnectError, check, get_robot, load_config, run_main  # noqa: E402

# FAIRINO 공식 SDK 예제에서 사용하는 자세 (FR5 작업 영역 내)
HOME = [-11.904, -99.669, 117.473, -108.616, -91.726, 74.256]
TOOL, USER = 0, 0
VEL = 20          # 동작 속도(%)
JOINT_TOL = 0.5   # 관절 도달 허용 오차(deg)


def wait_done(robot, timeout=30.0):
    t0 = time.time()
    time.sleep(0.2)
    while time.time() - t0 < timeout:
        if check(robot.GetRobotMotionDone(), "GetRobotMotionDone") == 1:
            return
        time.sleep(0.1)
    raise TimeoutError("동작 완료 대기 시간 초과")


def assert_joints(robot, target, label):
    cur = check(robot.GetActualJointPosDegree(), "GetActualJointPosDegree")
    diff = max(abs(c - t) for c, t in zip(cur, target))
    status = "OK" if diff <= JOINT_TOL else "MISMATCH"
    print(f"  [{status}] {label}: 최대 관절 오차 {diff:.3f}° → {[round(c, 2) for c in cur]}")
    if diff > JOINT_TOL:
        raise AssertionError(f"{label}: 목표 관절각 미도달 (오차 {diff:.3f}°)")


def main():
    # HOME 은 SDK 예제에서 가져온 고정 자세 → 실기에서는 주변 설비와 충돌할 수 있으므로 기본 차단
    if load_config()["target"] == "real" and "--allow-real" not in sys.argv:
        raise RobotConnectError(
            "02_motion_test 는 고정 자세(HOME)로 이동합니다. 실기에서는 기본 차단됩니다.\n"
            "  HOME 을 현장에 맞게 바꾼 뒤 --allow-real 옵션으로 실행하세요."
        )
    robot = get_robot()
    try:
        check(robot.ResetAllError(), "ResetAllError")
        check(robot.RobotEnable(1), "RobotEnable(1)")
        check(robot.Mode(0), "Mode(0: 자동)")
        time.sleep(0.5)

        print("1) 홈 자세로 MoveJ")
        check(robot.MoveJ(HOME, TOOL, USER, vel=VEL), "MoveJ(HOME)")
        wait_done(robot)
        assert_joints(robot, HOME, "HOME")

        print("2) J1 +10° MoveJ")
        j_target = HOME.copy()
        j_target[0] += 10
        check(robot.MoveJ(j_target, TOOL, USER, vel=VEL), "MoveJ(J1+10)")
        wait_done(robot)
        assert_joints(robot, j_target, "J1+10")

        print("3) 홈 복귀")
        check(robot.MoveJ(HOME, TOOL, USER, vel=VEL), "MoveJ(HOME)")
        wait_done(robot)

        print("4) TCP Z +50mm MoveL (직선)")
        pose = check(robot.GetForwardKin(HOME), "GetForwardKin(HOME)")
        up = list(pose)
        up[2] += 50.0
        print(f"   시작 TCP {[round(v, 1) for v in pose]} → 목표 {[round(v, 1) for v in up]}")
        check(robot.MoveL(up, TOOL, USER, vel=VEL), "MoveL(Z+50)")
        wait_done(robot)
        tcp = check(robot.GetActualTCPPose(), "GetActualTCPPose")
        dz = abs(tcp[2] - up[2])
        print(f"   도달 TCP {[round(v, 1) for v in tcp]} (Z 오차 {dz:.2f}mm)")
        if dz > 1.0:
            raise AssertionError(f"MoveL 목표 미도달 (Z 오차 {dz:.2f}mm)")

        print("5) 홈 복귀")
        check(robot.MoveJ(HOME, TOOL, USER, vel=VEL), "MoveJ(HOME)")
        wait_done(robot)
        assert_joints(robot, HOME, "HOME")

        print("\n✅ 동작 테스트 통과")
    finally:
        robot.CloseRPC()


if __name__ == "__main__":
    run_main(main)
