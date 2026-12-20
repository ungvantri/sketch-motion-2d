"""KT06: chỉnh khuỷu rồi gập tay -> cẳng tay xoay quanh điểm neo MỚI, không hở nền."""

import numpy as np

from src.compositing.layers import render_character
from src.preprocessing.foreground import character_mask, make_rgba
from src.rigging.parts import cut_parts
from src.rigging.skeleton import Skeleton
from tests.helpers import REST_JOINTS, draw_character


def test_moved_elbow_is_new_pivot():
    joints = dict(REST_JOINTS)
    joints["elbow_r"] = (282, 186)                          # người dùng kéo khuỷu vào 10 px
    skel = Skeleton(joints)
    drawing = draw_character()
    parts = cut_parts(make_rgba(drawing, character_mask(drawing)), skel)

    new_joints, deltas = skel.pose({"forearm_r": -90})      # gập cẳng tay lên trên
    wrist = np.array(new_joints["wrist_r"])
    expected_len = 355 - 282                                # chiều dài cẳng tay mới
    assert np.allclose(wrist, (282, 186 - expected_len), atol=1e-6)

    bg = np.zeros(drawing.shape, np.uint8)
    _, union = render_character(parts, skel, new_joints, deltas, bg)
    assert union[186, 282] > 0, "hở nền tại khớp khuỷu"
