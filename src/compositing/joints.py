"""Làm mềm biên tại vùng khớp."""

import cv2
import numpy as np


def soft_capsule_mask(h, w, p1, p2, radius, feather):
    """Mặt nạ 'viên thuốc' quanh đoạn p1-p2, biên được làm mờ (giá trị 0..1).

    Biên cắt mềm giúp hai ảnh con hòa vào nhau thay vì để lại đường cắt cứng.
    """
    m = np.zeros((h, w), np.uint8)
    a = (int(round(p1[0])), int(round(p1[1])))
    b = (int(round(p2[0])), int(round(p2[1])))
    cv2.line(m, a, b, 255, int(2 * radius))
    cv2.circle(m, a, int(radius), 255, -1)
    cv2.circle(m, b, int(radius), 255, -1)
    k = feather * 2 + 1                                   # kích thước nhân lẻ
    m = cv2.GaussianBlur(m, (k, k), 0)
    return m.astype(np.float32) / 255.0
