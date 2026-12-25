"""Tay áo cùng màu với thân, bàn tay che cạp quần và cách xử lý khi thiếu mô hình."""

from pathlib import Path

import cv2
import numpy as np
import pytest

from src.rendering.compositor import render_character
from src.rigging import arm_parsing
from src.rigging.body_parts import PART_NAMES, _return_clothing, cut_parts, part_owners
from src.rigging.mask_pose import REST_JOINTS
from src.rigging.skeleton import Skeleton


@pytest.fixture(autouse=True)
def _without_clothing_model(monkeypatch, tmp_path):
    """Các ca mô phỏng chạy như nhau dù máy đã tải mô hình hay chưa."""
    monkeypatch.setattr(arm_parsing, "CLOTHING_MODEL", tmp_path / "absent.onnx")


def _fixture():
    skeleton = Skeleton(
        dict(
            REST_JOINTS,
            elbow_l=(166, 242),
            wrist_l=(173, 298),
            elbow_r=(234, 242),
            wrist_r=(227, 298),
        )
    )
    rgba = np.zeros((500, 400, 4), np.uint8)
    cv2.circle(rgba, (200, 134), 39, (240, 170, 100, 255), -1, cv2.LINE_AA)
    rgba[168:300, 158:243] = (200, 40, 50, 255)
    rgba[300:342, 164:237] = (40, 60, 180, 255)
    margin = np.full(rgba.shape[:2], -9, np.float32)
    skin = np.zeros_like(margin)
    for side in "lr":
        shoulder, elbow, wrist, hip, ankle = [
            tuple(skeleton.rest[f"{name}_{side}"].astype(int))
            for name in ("shoulder", "elbow", "wrist", "hip", "ankle")
        ]
        cv2.line(rgba, hip, ankle, (40, 60, 180, 255), 18)
        cv2.line(margin, shoulder, elbow, 7, 16)
        cv2.line(margin, elbow, wrist, 7, 14)
        finger = (wrist[0], 326)
        cv2.line(skin, wrist, finger, 1, 12)
        cv2.line(margin, wrist, finger, 1, 24)
        cv2.line(rgba, wrist, finger, (240, 170, 100, 255), 12)
    return skeleton, rgba, margin, skin


@pytest.mark.parametrize("angle", [0, -40, -75])
def test_lift_both_hands_keeps_fingers_and_covers_hips(monkeypatch, angle):
    skeleton, rgba, margin, skin = _fixture()
    # Cổ tay áo không được làm rời bàn tay thành một mảnh bám ở hông.
    margin[293:296] = -8
    monkeypatch.setattr(arm_parsing, "PART_MODEL", Path(__file__))
    monkeypatch.setattr(arm_parsing, "_arm_scores", lambda *_: (margin, skin))
    owner, _ = part_owners(rgba, skeleton)
    assert PART_NAMES[owner[323, 173]] == "forearm_l"
    assert PART_NAMES[owner[323, 227]] == "forearm_r"
    assert PART_NAMES[owner[317, 184]] == "thigh_l"
    parts = cut_parts(rgba, skeleton)
    bg = np.zeros_like(rgba[..., :3])
    frame, alpha = render_character(parts, skeleton, *skeleton.pose(), bg)
    assert np.array_equal(alpha, rgba[..., 3])
    assert np.array_equal(frame[alpha == 255], rgba[..., 2::-1][alpha == 255])
    pose = {
        f"{name}_{side}": angle if side == "r" else 180 - angle
        for side in "lr"
        for name in ("upper_arm", "forearm")
    }
    frame, alpha = render_character(parts, skeleton, *skeleton.pose(pose), bg)
    assert np.all(alpha[310:320, 172:229] == 255)
    assert np.all(frame[315, 173:228] == [180, 60, 40])
    hands = np.all(frame == [100, 170, 240], axis=2)
    assert not hands[280:342, 158:243].any()
    assert hands[:, :140].sum() > 300 and hands[:, 260:].sum() > 300


def test_paint_and_transparent_gaps_are_preserved(monkeypatch):
    skeleton, rgba, margin, skin = _fixture()
    monkeypatch.setattr(arm_parsing, "PART_MODEL", Path(__file__))
    monkeypatch.setattr(arm_parsing, "_arm_scores", lambda *_: (margin, skin))
    rgba[312:316, 179, 3] = 0
    edits = np.zeros_like(rgba[..., 3])
    edits[322, 173] = PART_NAMES.index("thigh_l") + 1
    parts = cut_parts(rgba, skeleton, edits=edits)
    part = parts["thigh_l"]
    x, y = part.origin
    assert part.image[322 - y, 173 - x].tolist() == [100, 170, 240, 255]
    assert not part.image[313 - y, 179 - x, 3]
    assert not part.image[313 - y, 175 - x, 3]


def test_hands_together_do_not_leave_a_hole_in_the_middle(monkeypatch):
    skeleton, rgba, margin, skin = _fixture()
    skeleton = Skeleton(dict(skeleton.rest, wrist_l=(193, 290), wrist_r=(207, 290)))
    margin[250:] = -9
    skin.fill(0)
    rgba[290:300, 158:243, :3] = (200, 40, 50)
    rgba[300:340, 164:237, :3] = (40, 60, 180)
    for side in "lr":
        a = tuple(skeleton.rest[f"elbow_{side}"].astype(int))
        b = tuple(skeleton.rest[f"wrist_{side}"].astype(int))
        cv2.line(margin, a, b, 7, 14)
        cv2.line(margin, b, (200, 303), 7, 14)
        cv2.line(skin, b, (200, 303), 1, 14)
    rgba[skin > 0] = (240, 170, 100, 255)
    monkeypatch.setattr(arm_parsing, "PART_MODEL", Path(__file__))
    monkeypatch.setattr(arm_parsing, "_arm_scores", lambda *_: (margin, skin))
    parts = cut_parts(rgba, skeleton)
    pose = {"upper_arm_l": 220, "forearm_l": 220, "upper_arm_r": -40, "forearm_r": -40}
    frame, alpha = render_character(
        parts, skeleton, *skeleton.pose(pose), np.zeros_like(rgba[..., :3])
    )
    assert np.all(alpha[284:312, 190:211] == 255)
    assert not np.any(np.all(frame[284:312, 190:211] == [100, 170, 240], axis=2))


def test_missing_or_invalid_weights_fall_back_to_seams(monkeypatch, tmp_path):
    skeleton, rgba, _, _ = _fixture()
    monkeypatch.setattr(arm_parsing, "PART_MODEL", tmp_path / "absent.onnx")
    expected, _ = part_owners(rgba, skeleton)
    monkeypatch.setattr(arm_parsing, "PART_MODEL", Path(__file__))

    def invalid(*args):
        raise ValueError("Trọng số bị hỏng")

    monkeypatch.setattr(arm_parsing, "_arm_scores", invalid)
    actual, _ = part_owners(rgba, skeleton)
    assert np.array_equal(expected, actual)


def test_skip_network_for_flat_paper_and_outstretched_arms(monkeypatch):
    skeleton, rgba, _, _ = _fixture()
    monkeypatch.setattr(arm_parsing, "PART_MODEL", Path(__file__))
    monkeypatch.setattr(
        arm_parsing, "_arm_scores", lambda *_: pytest.fail("Chạy dư mô hình")
    )
    part_owners(rgba, Skeleton(REST_JOINTS))
    rgba[..., 3] = np.uint8(rgba[..., 3] > 127) * 255
    part_owners(rgba, skeleton)


def test_garment_follows_hip_but_visible_fingers_stay_connected(monkeypatch):
    skeleton, rgba, margin, skin = _fixture()
    # Mô phỏng BodyPix lấy cả dải quần màu xanh vào cẳng tay trái.
    margin[263:329, 170:191] = 5
    margin[263:329, 162:174] = 5
    trousers = np.full_like(margin, -6)
    trousers[300:334, 158:194] = 6
    trousers[skin > 0] = -6
    monkeypatch.setattr(arm_parsing, "PART_MODEL", Path(__file__))
    monkeypatch.setattr(arm_parsing, "CLOTHING_MODEL", Path(__file__))
    monkeypatch.setattr(arm_parsing, "_arm_scores", lambda *_: (margin, skin))
    monkeypatch.setattr(arm_parsing, "_clothing_scores", lambda *_: (trousers, -trousers))
    owner, _ = part_owners(rgba, skeleton)
    assert PART_NAMES[owner[319, 187]] == "thigh_l"
    assert PART_NAMES[owner[319, 173]] == "forearm_l"
    assert PART_NAMES[owner[298, 173]] == "forearm_l"


def test_fabric_can_only_retreat_to_a_neighbor_and_never_break_the_wrist():
    skeleton, rgba, _, _ = _fixture()
    index = {name: i for i, name in enumerate(PART_NAMES)}
    owner = np.zeros(rgba.shape[:2], np.uint8)
    owner[242:327, 165:181] = index["forearm_l"]
    # Một hàng vải đi xuyên tay và một mảnh riêng không giáp thân.
    owner[255:264, 80:90] = index["forearm_l"]
    rgba[255:264, 80:90, 3] = 255
    candidate = (owner == index["forearm_l"])
    candidate[279:282] = False
    candidate[295:329] = False
    candidate[240:275] = False
    candidate[255:264, 80:90] = True
    y, x = np.nonzero(candidate)
    _return_clothing(owner, rgba[..., 3], y, x, index, skeleton.rest, 64)
    arm = np.uint8(owner == index["forearm_l"])
    assert cv2.connectedComponents(arm)[0] == 3
    assert arm[259, 83] and arm[298, 173] and arm[322, 173]
    assert not arm[288, 180]
