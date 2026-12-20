"""Kiểm tra các công thức góc."""

import math

from src.motion.kinematics import (angle_diff, bone_angle, forward_kinematics,
                                   vector_in_pixels)


def test_aspect_ratio_matters():
    v = vector_in_pixels((0.5, 0.5), (0.6, 0.6), 640, 480)     # chênh 0.1 mỗi trục
    assert v == (64.0, 48.0) or (round(v[0], 6), round(v[1], 6)) == (64.0, 48.0)
    assert abs(bone_angle(*v) - 36.87) < 0.01                  # không phải 45 độ


def test_angle_wraps_around():
    assert angle_diff(179, -179) == -2                         # cung ngắn là 2 độ


def test_forward_kinematics():
    x, y = forward_kinematics((160, 100), 40, -90)
    assert math.isclose(x, 160, abs_tol=1e-9) and math.isclose(y, 60)
