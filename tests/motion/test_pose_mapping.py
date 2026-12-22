"""Ánh xạ điểm mốc -> góc xương, và động học nghịch."""

import math

from src.motion.kinematics import forward_kinematics, two_bone_ik
from src.motion.pose_mapping import RootTracker, landmarks_to_angles


def pts(**kw):
    base = {"shoulder_r": (0.60, 0.40), "elbow_r": (0.70, 0.40), "wrist_r": (0.80, 0.40)}
    base.update(kw)
    return base


def test_arm_straight_out():
    angles, valid = landmarks_to_angles(pts(), 640, 480)
    assert abs(angles["upper_arm_r"]) < 1e-9 and abs(angles["forearm_r"]) < 1e-9
    assert valid == {"r"}


def test_forearm_up_is_minus_90():
    angles, _ = landmarks_to_angles(pts(wrist_r=(0.70, 0.20)), 640, 480)
    assert abs(angles["forearm_r"] + 90) < 1e-9


def test_missing_wrist_gives_no_forearm_and_no_valid_hand():
    angles, valid = landmarks_to_angles(pts(wrist_r=None), 640, 480)
    assert "forearm_r" not in angles and "r" not in valid


def test_missing_shoulder_does_not_score_with_last_known_upper_arm():
    angles, valid = landmarks_to_angles(pts(shoulder_r=None), 640, 480)
    assert "forearm_r" in angles and "r" not in valid


def test_elbow_is_limited():
    # cẳng tay quay ngược 180 độ so với cánh tay trên -> bị chặn ở 150 độ
    angles, _ = landmarks_to_angles(pts(wrist_r=(0.60, 0.40 + 1e-9)), 640, 480)
    rel = angles["forearm_r"] - angles["upper_arm_r"]
    assert abs(abs(rel) - 150) < 1e-6 or abs(rel) <= 150


def test_root_tracker_holds_position_when_hips_lost():
    rt = RootTracker((400, 430), 800)
    rt.update({"hip_l": (0.45, 0.6), "hip_r": (0.55, 0.6)})  # lấy mốc 0.5
    moved = rt.update({"hip_l": (0.55, 0.6), "hip_r": (0.65, 0.6)})  # sang phải 0.1
    assert moved[0] > 400
    assert rt.update({"hip_l": None, "hip_r": None}) == moved  # mất hông: giữ nguyên


def test_ik_reaches_target_for_both_sides():
    for side, sh, tgt in (("r", (232, 186), (330, 230)), ("l", (168, 186), (70, 150))):
        up, fo = two_bone_ik(sh, tgt, 60, 63, side)
        elbow = forward_kinematics(sh, 60, up)
        wrist = forward_kinematics(elbow, 63, fo)
        assert math.dist(wrist, tgt) < 1e-6
        assert (elbow[1] >= sh[1]) or tgt[1] < sh[1]  # khuỷu gập xuống khi tay đưa ngang


def test_ik_unreachable_points_straight_at_target():
    up, fo = two_bone_ik((0, 0), (1000, 0), 60, 63, "r")  # xa quá tầm
    assert abs(up) < 1 and abs(fo) < 1


def test_ik_coincident_shoulder_and_elbow():
    assert two_bone_ik((0, 0), (0, 10), 0, 10) == (90, 90)


def test_angle_holder_keeps_angle_briefly_then_releases():
    from src.motion.pose_mapping import AngleHolder

    h = AngleHolder(max_hold=3)
    assert h.update({"forearm_r": -60.0}) == {"forearm_r": -60.0}
    for _ in range(3):  # mất dữ liệu 3 khung: vẫn giữ
        assert h.update({}) == {"forearm_r": -60.0}
    assert h.update({}) == {}  # quá 3 khung: thả ra
    assert h.update({"forearm_r": -10.0}) == {"forearm_r": -10.0}  # có dữ liệu lại: nhận ngay


def test_knees_drive_shins_without_affecting_hands():
    points = pts(hip_l=(0.5, 0.5), knee_l=(0.5, 0.7), ankle_l=(0.25, 0.7))
    angles, valid = landmarks_to_angles(points, 640, 480)
    assert angles["thigh_l"] == 90 and angles["shin_l"] == 180
    assert "thigh_r" not in angles and valid == {"r"}
    points["ankle_l"] = None
    assert "shin_l" not in landmarks_to_angles(points, 640, 480)[0]
