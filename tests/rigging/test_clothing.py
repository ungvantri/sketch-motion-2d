"""Đối chiếu lớp chi với màu đã biết và tranh gốc có lớp vẽ tay."""

import cv2
import numpy as np
import pytest

from src.character.background_removal import character_mask, make_rgba
from src.character.mochi import MOCHI_JOINTS, mochi, mochi_parts
from src.rendering.compositor import DRAW_ORDER, render_character
from src.rigging.body_parts import cut_parts
from src.rigging.mask_pose import REST_JOINTS
from src.rigging.skeleton import Skeleton
from tools.sample_drawings import PANTS, SKIN, WHITE, draw_character


def full_alpha(shape, part):
    mask = np.zeros(shape, np.uint8)
    x, y = part.origin
    h, w = part.image.shape[:2]
    mask[y : y + h, x : x + w] = part.image[..., 3]
    return mask


@pytest.mark.parametrize("color", [WHITE, (52, 170, 110)])
@pytest.mark.parametrize("shift", [0, 6])
def test_sleeves_and_thighs_do_not_carry_shirt(color, shift):
    drawing = draw_character(shirt=color)
    rgba = make_rgba(drawing, character_mask(drawing))
    joints = dict(REST_JOINTS, hip=(200, 300 + shift), shoulder_l=(168 + shift, 186))
    parts = cut_parts(rgba, Skeleton(joints))
    assert len(parts) == 10
    arms = np.maximum.reduce(
        [full_alpha(drawing.shape[:2], p) for k, p in parts.items() if "arm" in k]
    )
    legs = np.maximum.reduce(
        [
            full_alpha(drawing.shape[:2], p)
            for k, p in parts.items()
            if k.startswith(("thigh", "shin"))
        ]
    )
    assert not np.any(np.all(drawing == color, axis=2) & ((arms > 0) | (legs > 0)))
    # Không được đạt bằng cách co mặt nạ tới mức mất da tay hoặc quần.
    assert np.all(
        arms[np.all(drawing == SKIN, axis=2) & (np.indices(arms.shape)[0] > 170)] == 255
    )
    assert np.all(
        legs[np.all(drawing == PANTS, axis=2) & (np.indices(legs.shape)[0] > 308)]
        == 255
    )


def test_large_head_and_jersey_stay_on_body_after_import():
    img = mochi()
    skeleton = Skeleton(MOCHI_JOINTS)
    parts = cut_parts(make_rgba(img, character_mask(img)), skeleton)
    reference = mochi_parts(skeleton)
    body = np.zeros(img.shape[:2], bool)
    for name in DRAW_ORDER:
        body[full_alpha(body.shape, reference[name]) >= 128] = name in ("head", "torso")
    arms = np.maximum.reduce(
        [full_alpha(body.shape, p) for k, p in parts.items() if "arm" in k]
    )
    legs = np.maximum.reduce(
        [
            full_alpha(body.shape, p)
            for k, p in parts.items()
            if k.startswith(("thigh", "shin"))
        ]
    )
    assert np.count_nonzero(body & (arms >= 128)) < 40
    assert np.count_nonzero(body & (legs >= 128)) < 30
    assert np.count_nonzero(body & (img[..., 2] > 110) & (legs >= 128)) < 15
    assert arms[237, 60] and arms[237, 340] and legs[438, 168] and legs[438, 232]


@pytest.mark.parametrize("shirt", [WHITE, (20, 54, 170)])
def test_imported_layers_and_automatic_cuts(shirt):
    image = draw_character(shirt)
    rgba = make_rgba(image, character_mask(image))
    skel = Skeleton(REST_JOINTS)
    parts = cut_parts(rgba, skel)
    assert set(parts) == set(DRAW_ORDER)
    for part in parts.values():
        assert cv2.connectedComponents(part.image[..., 3])[0] == 2
    bg = np.zeros_like(rgba[..., :3])
    frame, alpha = render_character(parts, skel, *skel.pose(), bg)
    assert np.array_equal(alpha, rgba[..., 3])
    assert np.array_equal(frame[alpha > 0], rgba[..., 2::-1][alpha > 0])
    for side in "lr":
        for joint, name in (("wrist", "forearm"), ("ankle", "shin")):
            x, y = REST_JOINTS[f"{joint}_{side}"]
            a = full_alpha(alpha.shape, parts[f"{name}_{side}"])
            assert a[round(y), round(x)] == 255


def test_diagonal_sleeve_does_not_pull_the_shirt_below_the_armpit():
    mask = np.zeros((500, 400), np.uint8)
    cv2.rectangle(mask, (156, 161), (244, 299), 255, -1)
    joints = dict(REST_JOINTS, elbow_l=(112, 230), wrist_l=(60, 237))
    cv2.line(mask, joints["shoulder_l"], joints["elbow_l"], 255, 20)
    cv2.line(mask, joints["elbow_l"], joints["wrist_l"], 255, 20)
    rgba = make_rgba(np.full((500, 400, 3), 140, np.uint8), mask)
    parts = cut_parts(rgba, Skeleton(joints))
    arm = full_alpha(mask.shape, parts["upper_arm_l"])
    assert arm[225, 118] and not arm[225:238, 156:168].any()
    assert full_alpha(mask.shape, parts["torso"])[230, 156] == 255


def test_contact_stays_together_and_does_not_move_the_rest_pose():
    from src.rendering.compositor import _contact_shifts

    drawing = draw_character()
    mask = character_mask(drawing)
    mask[mask > cv2.erode(mask, None)] = 150
    skel = Skeleton(REST_JOINTS)
    rgba = make_rgba(drawing, mask)
    parts = cut_parts(rgba, skel)
    parts["upper_arm_l"].contact = np.array([5., 0.])
    frame, alpha = render_character(parts, skel, *skel.pose(), np.zeros_like(drawing))
    assert np.array_equal(alpha, mask)
    assert np.array_equal(frame[mask == 255], drawing[mask == 255])
    deltas = {b["name"]: 0.0 for b in skel.bones}
    deltas["upper_arm_l"] = deltas["forearm_l"] = 90.0
    shifts = _contact_shifts(parts, skel, deltas)
    assert np.allclose(shifts["upper_arm_l"], (5., -5.))
    assert np.allclose(shifts["forearm_l"], shifts["upper_arm_l"])


def test_manual_assignment_moves_only_the_painted_area():
    drawing = draw_character()
    rgba = make_rgba(drawing, character_mask(drawing))
    edits = np.zeros_like(rgba[..., 3])
    edits[180:188, 139:145] = 1  # Tô lại cho thân áo
    parts = cut_parts(rgba, Skeleton(REST_JOINTS), edits=edits)
    upper = full_alpha(edits.shape, parts["upper_arm_l"])
    assert upper[182, 138] == 255 and upper[182, 141] == 0
    assert full_alpha(edits.shape, parts["torso"])[182, 141] == 255


def test_gloves_stay_on_lowered_arms_after_flattening_mochi():
    # Tay áo rộng chạm thân tới dưới khuỷu. Cổ tay ước lượng hơi cao.
    skeleton = Skeleton(MOCHI_JOINTS)
    angles = {"upper_arm_l": 120, "forearm_l": 115, "upper_arm_r": 60, "forearm_r": 65}
    joints, deltas = skeleton.pose(angles)
    bg = np.full((500, 400, 3), 255, np.uint8)
    drawing, _ = render_character(mochi_parts(skeleton), skeleton, joints, deltas, bg)
    mask = character_mask(drawing)
    joints.update(wrist_l=(111, 310), wrist_r=(289, 310))
    skeleton = Skeleton(joints)
    parts = cut_parts(make_rgba(drawing, mask), skeleton)
    for side, x in (("l", 100), ("r", 300)):
        assert full_alpha(mask.shape, parts[f"forearm_{side}"])[345, x] == 255
        assert full_alpha(mask.shape, parts[f"thigh_{side}"])[345, x] == 0
    raised = skeleton.pose({"forearm_l": -108, "forearm_r": -72})
    _, alpha = render_character(parts, skeleton, *raised, bg)
    assert cv2.connectedComponents((alpha >= 128).astype(np.uint8))[0] == 2


def test_fractional_alpha_and_holes_survive_cuts_and_rest_compositing():
    image = draw_character()
    rgba = make_rgba(image, character_mask(image))
    rgba[180:193, 103:175, 3] = 107
    rgba[185:189, 111:123, 3] = 0
    rgba[295:315, 180:190, 3] = 89
    skeleton = Skeleton(REST_JOINTS)
    parts = cut_parts(rgba, skeleton)
    bg = np.full_like(image, (31, 67, 99))
    frame, alpha = render_character(parts, skeleton, *skeleton.pose(), bg)
    assert np.array_equal(alpha, rgba[..., 3])
    a = alpha[..., None].astype(float) / 255
    expected = image * a + bg * (1 - a)
    assert np.max(np.abs(frame - expected)) <= 1
    assert cv2.countNonZero(alpha[185:189, 111:123]) == 0
