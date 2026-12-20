"""KT04: giữ khuỷu ở (160,100), xoay cẳng tay dài 40 px từ hướng phải lên trên."""

import cv2
import numpy as np

from src.motion.kinematics import forward_kinematics
from src.warping.affine import apply_to_point, part_matrix
from src.warping.resampling import warp_inverse


def test_wrist_moves_to_expected_position():
    anchor, wrist_local, elbow = (10, 10), (50, 10), (160, 100)
    M = part_matrix(anchor, elbow, delta_deg=-90)
    assert np.allclose(apply_to_point(M, anchor), elbow)           # điểm neo đứng yên
    assert np.allclose(apply_to_point(M, wrist_local), (160, 60))  # cổ tay lên trên


def test_matches_forward_kinematics():
    M = part_matrix((10, 10), (160, 100), -90)
    wrist_warp = apply_to_point(M, (50, 10))
    wrist_fk = forward_kinematics((160, 100), 40, -90)
    assert np.allclose(wrist_warp, wrist_fk)


def test_manual_inverse_mapping_close_to_opencv():
    rng = np.random.default_rng(1)
    img = rng.integers(0, 255, (40, 40, 4), dtype=np.uint8)
    M = part_matrix((20, 20), (30, 30), 25)
    mine = warp_inverse(img, M, 60, 60).astype(float)
    ref = cv2.warpAffine(img, M, (60, 60), flags=cv2.INTER_LINEAR).astype(float)
    # OpenCV 4 lượng tử hóa trọng số theo bước 1/32. Sai số mỗi trục tối đa 255/64.
    assert np.abs(mine - ref).max() <= 9
    assert np.abs(mine - ref).mean() < 1
    if int(cv2.__version__.split(".")[0]) >= 5:
        assert np.abs(mine - ref)[16:44, 16:44].max() <= 1


def test_inverse_identity_keeps_last_row_and_column():
    img = np.arange(24, dtype=np.uint8).reshape(2, 3, 4)
    assert np.array_equal(warp_inverse(img, np.eye(2, 3), 3, 2), img)
