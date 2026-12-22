"""KT03 và KT06. Khuỷu tay mảnh, bàn tay buông dưới hông và gối co sát đùi."""

import cv2
import numpy as np
import pytest

from src.character.background_removal import make_rgba
from src.rendering.compositor import render_character
from src.rendering.perspective import Perspective, joint_depths
from src.rigging.body_parts import cut_parts
from src.rigging.image_pose import _center_joint
from src.rigging.mask_pose import REST_JOINTS
from src.rigging.skeleton import Skeleton


def hanging_arms():
    """Ảnh phẳng 400 × 500. Đầu ngón cách cổ tay 37 px, tay áo màu trùng thân."""
    skeleton = Skeleton(
        dict(
            REST_JOINTS,
            elbow_l=(143, 240),
            wrist_l=(130, 288),
            elbow_r=(257, 240),
            wrist_r=(270, 288),
        )
    )
    mask = np.zeros((500, 400), np.uint8)
    cv2.rectangle(mask, (166, 164), (234, 299), 255, -1)
    cv2.circle(mask, (200, 130), 37, 255, -1)
    cv2.rectangle(mask, (166, 300), (234, 328), 255, -1)
    for side in "lr":
        shoulder, elbow, wrist, hip, knee, ankle = (
            tuple(skeleton.rest[f"{key}_{side}"].astype(int))
            for key in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")
        )
        cv2.line(mask, shoulder, elbow, 255, 16)
        cv2.line(mask, elbow, wrist, 255, 16)
        cv2.line(mask, wrist, (wrist[0], 325), 255, 8)
        cv2.line(mask, hip, knee, 255, 18)
        cv2.line(mask, knee, ankle, 255, 18)
    drawing = np.full((*mask.shape, 3), (190, 170, 120), np.uint8)
    return skeleton, make_rgba(drawing, mask)


def test_joint_is_centered_only_on_a_clear_straight_limb():
    mask = np.zeros((140, 100), np.uint8)
    mask[:, 41:60] = 255
    joint = (54, 70)
    assert _center_joint(mask, (54, 10), joint, (54, 130)) == (50, 70)
    assert _center_joint(mask, (54, 10), joint, (95, 70)) == joint
    # Mép tay nhập với thân, sau đó thử vùng rỗng ngay tại khuỷu.
    mask[:, 60:] = 255
    assert _center_joint(mask, (54, 10), joint, (54, 130)) == joint
    mask[:, 60:] = 0
    mask[70, 54] = 0
    assert _center_joint(mask, (54, 10), joint, (54, 130)) == joint


def test_fingertips_below_waist_belong_to_hands_and_not_shorts():
    skeleton, rgba = hanging_arms()
    parts = cut_parts(rgba, skeleton)
    for side, finger in (("l", 130), ("r", 270)):
        hand = parts[f"forearm_{side}"]
        x, y = hand.origin
        assert hand.image[325 - y, finger - x, 3] == 255
        leg = parts[f"thigh_{side}"]
        assert cv2.connectedComponents(leg.image[..., 3])[0] == 2
    frame, alpha = render_character(
        parts, skeleton, *skeleton.pose(), np.zeros_like(rgba[..., :3])
    )
    assert np.array_equal(alpha, rgba[..., 3])
    assert np.array_equal(frame[alpha > 0], rgba[..., 2::-1][alpha > 0])


@pytest.mark.parametrize(
    "joint,parent,child",
    [
        ("elbow_l", "upper_arm_l", "forearm_l"),
        ("knee_r", "thigh_r", "shin_r"),
    ],
)
def test_round_overlap_stays_inside_limb_radius(joint, parent, child):
    skeleton, rgba = hanging_arms()
    parts = cut_parts(rgba, skeleton)
    cx, cy = skeleton.rest[joint].astype(int)
    radius = cv2.distanceTransform(rgba[..., 3], cv2.DIST_L2, 5)[cy, cx]
    layers = []
    for name in (parent, child):
        part = parts[name]
        x, y = part.origin
        h, w = part.image.shape[:2]
        mask = np.zeros(rgba.shape[:2], np.uint8)
        mask[y : y + h, x : x + w] = part.image[..., 3]
        layers.append(mask)
    overlap = np.minimum(*layers)
    assert overlap[cy, cx] == 255
    assert np.any((overlap > 0) & (overlap < 255))
    y, x = np.nonzero(overlap)
    assert np.hypot(x - cx, y - cy).max() <= radius + 0.5


@pytest.mark.parametrize("yaw", [None, -34, 34])
def test_no_detached_fingers_or_open_joints_in_motion(yaw):
    skeleton, rgba = hanging_arms()
    parts = cut_parts(rgba, skeleton)
    bg = np.zeros((600, 800, 3), np.uint8)
    root = (400, 380)
    camera = (
        None if yaw is None else Perspective(root, yaw, joint_depths(skeleton), 800)
    )
    for bend in (45, 90, 135, 150):
        angles = {
            "upper_arm_l": 120,
            "forearm_l": 120 + bend,
            "upper_arm_r": 60,
            "forearm_r": 60 - bend,
            "thigh_l": 90 + bend / 2,
            "shin_l": 90 - bend / 2,
            "head": -106,
        }
        joints, deltas = skeleton.pose(angles, root)
        _, alpha = render_character(parts, skeleton, joints, deltas, bg, camera=camera)
        projected = camera.project(joints) if camera else joints
        for name in ("elbow_l", "elbow_r", "knee_l", "knee_r", "neck", "hip"):
            x, y = map(round, projected[name])
            assert np.all(alpha[y - 2 : y + 3, x - 2 : x + 3] >= 128), (bend, name)
        assert cv2.connectedComponents((alpha >= 128).astype(np.uint8))[0] == 2, bend
