"""KT03: ghép 10 ảnh con ở tư thế ban đầu phải giống ảnh toàn thân."""

import numpy as np

from src.character.background_removal import character_mask, make_bgra, make_rgba
from src.rendering.compositor import alpha_over, render_character
from src.rigging.body_parts import cut_parts
from src.rigging.mask_pose import REST_JOINTS
from src.rigging.skeleton import Skeleton
from tools.sample_drawings import draw_character


def test_rest_pose_matches_full_image():
    drawing = draw_character()
    mask = character_mask(drawing)
    rgba = make_rgba(drawing, mask)
    skel = Skeleton(REST_JOINTS)
    parts = cut_parts(rgba, skel)
    assert len(parts) == 10

    bg = np.full(drawing.shape, (60, 40, 40), np.uint8)
    joints, deltas = skel.pose()
    rebuilt, _ = render_character(parts, skel, joints, deltas, bg)
    expected = alpha_over(bg, make_bgra(drawing, mask))

    diff = np.abs(rebuilt.astype(int) - expected.astype(int)).mean(axis=2)
    inside = mask > 0
    assert diff[inside].mean() < 3.0, "có vùng thiếu màu hoặc họa tiết bị lặp"
