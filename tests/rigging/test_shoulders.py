"""Vai áo khi đổi từ hai tay chúc xuống sang giơ chéo lên."""

import cv2
import numpy as np
import pytest

from src.rendering.compositor import render_character
from src.rigging.body_parts import cut_parts
from src.rigging.mask_pose import REST_JOINTS
from src.rigging.skeleton import Skeleton


def jersey(width=12, slope=31):
    joints = dict(REST_JOINTS, shoulder_l=(160, 180), shoulder_r=(240, 180))
    image = np.zeros((500, 400, 4), np.uint8)
    cloth = (170, 32, 37, 255)
    cv2.rectangle(image, (160, 179), (240, 300), cloth, -1)
    cv2.ellipse(image, (200, 180), (40, 18), 0, 0, 360, cloth, -1)
    for side, sign in zip("lr", (-1, 1)):
        shoulder = joints[f"shoulder_{side}"]
        elbow = joints[f"elbow_{side}"] = (shoulder[0] + sign * 44, 180 + slope)
        wrist = joints[f"wrist_{side}"] = (shoulder[0] + sign * 95, 180 + slope)
        cv2.line(image, shoulder, elbow, cloth, 2 * width, cv2.LINE_AA)
        cv2.line(image, elbow, wrist, cloth, 2 * width - 3, cv2.LINE_AA)
        cv2.circle(image, elbow, 5, (230, 194, 29, 255), -1)
    cv2.rectangle(image, (192, 191), (208, 220), (33, 100, 222, 255), -1)
    return Skeleton(joints), image


def raise_arms(degrees):
    return {
        "upper_arm_l": 180 - degrees,
        "forearm_l": 180 - degrees,
        "upper_arm_r": degrees,
        "forearm_r": degrees,
    }


@pytest.mark.parametrize("width,slope", [(9, 20), (12, 31), (13, 38), (15, 6), (17, 27), (18, 40)])
def test_raised_sleeve_contour_has_no_notch_or_leftover_triangle(width, slope):
    skel, image = jersey(width, slope)
    parts = cut_parts(image, skel)
    bg = np.zeros((500, 400, 3), np.uint8)
    joints, deltas = skel.pose(raise_arms(-35))
    frame, alpha = render_character(parts, skel, joints, deltas, bg)
    # Không còn vải trên lớp thân. Sau nội suy chỉ chấp nhận viền mờ.
    torso = parts["torso"]
    x0, y0 = torso.origin
    for start, stop in ((140, 159), (242, 261)):
        assert not torso.image[207 - y0 : 216 - y0, max(0, start - x0) : stop - x0, 3].any()
        assert alpha[207:216, start:stop].max() < 64
    assert np.array_equal(frame[191:221, 192:209], image[191:221, 192:209, 2::-1])
    for side, sign in zip("lr", (-1, 1)):
        assert parts[f"upper_arm_{side}"].shoulder is not None
        x, y = joints[f"shoulder_{side}"]
        # Đo biên theo pháp tuyến 45° từ vai ra nách, lấy mẫu mỗi 1/4 px.
        t, d = np.meshgrid(np.arange(-width, width + 1), np.arange(0, 35, 0.25))
        xx = np.float32(x + sign * (d + t) / np.sqrt(2))
        yy = np.float32(y + (d - t) / np.sqrt(2))
        strip = cv2.remap(alpha, xx, yy, cv2.INTER_LINEAR)
        profile = np.logical_and.accumulate(strip >= 128, axis=0).sum(axis=0) / 4
        assert profile.min() >= 0.8 * width
        assert np.abs(np.diff(profile)).max() <= 1.25
        ex, ey = np.rint(joints[f"elbow_{side}"]).astype(int)
        assert tuple(frame[ey, ex]) == (29, 194, 230)


def test_moving_shoulder_keeps_pivot_and_original_pixels():
    skel, image = jersey()
    parts = cut_parts(image, skel)
    bg = np.zeros((500, 400, 3), np.uint8)
    before = render_character(parts, skel, *skel.pose(), bg)
    assert np.array_equal(before[1], image[..., 3])
    for angle in (85, 40, 0, -30, -60, -90, -110):
        joints, deltas = skel.pose(raise_arms(angle))
        _, alpha = render_character(parts, skel, joints, deltas, bg)
        for side in "lr":
            x, y = np.rint(joints[f"shoulder_{side}"]).astype(int)
            assert np.all(alpha[y - 3 : y + 4, x - 3 : x + 4] >= 250)
    after = render_character(parts, skel, *skel.pose(), bg)
    assert all(np.array_equal(a, b) for a, b in zip(before, after))


def test_hand_painted_seam_takes_priority_only_at_that_shoulder():
    skel, image = jersey()
    edits = np.zeros(image.shape[:2], np.uint8)
    edits[180, 164] = 1
    parts = cut_parts(image, skel, edits=edits)
    assert parts["upper_arm_l"].shoulder is None
    assert parts["upper_arm_r"].shoulder is not None


def test_shoulder_is_continuous_across_a_half_turn():
    skel, image = jersey()
    parts = cut_parts(image, skel)
    part = parts["upper_arm_r"]
    left, _ = part.shoulder.deform(part.premultiplied, part.anchor, 179.999, 0)
    right, _ = part.shoulder.deform(part.premultiplied, part.anchor, -179.999, 0)
    assert np.array_equal(left, right)
