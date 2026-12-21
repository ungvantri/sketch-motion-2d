"""Nội suy ảnh: tự cài đặt ánh xạ ngược + nội suy song tuyến tính để hiểu bản chất.

(Trong ứng dụng thực tế dùng cv2.warpAffine cho nhanh; hàm dưới đây cho cùng kết
quả và dùng để giải thích khi vấn đáp.)
"""

import numpy as np


def bilinear_sample(img, x, y):
    """Lấy giá trị tại tọa độ KHÔNG nguyên (x, y) bằng nội suy song tuyến tính.

    Lấy 4 pixel quanh điểm, trộn theo khoảng cách:
        giá trị = (1-fx)(1-fy)*P00 + fx(1-fy)*P10 + (1-fx)fy*P01 + fx*fy*P11
    """
    h, w = img.shape[:2]
    x0, y0 = int(np.floor(x)), int(np.floor(y))
    x1, y1 = x0 + 1, y0 + 1

    def pixel(col, row):
        if 0 <= col < w and 0 <= row < h:
            return img[row, col]
        return np.zeros(img.shape[2], float)

    fx, fy = x - x0, y - y0
    return (
        (1 - fx) * (1 - fy) * pixel(x0, y0)
        + fx * (1 - fy) * pixel(x1, y0)
        + (1 - fx) * fy * pixel(x0, y1)
        + fx * fy * pixel(x1, y1)
    )


def warp_inverse(part, matrix, out_w, out_h):
    """Biến dạng ảnh bằng ÁNH XẠ NGƯỢC (chậm, chỉ để minh họa).

    Với mỗi pixel đích p', tìm điểm nguồn p = A^-1 (p' - b) rồi nội suy màu.
    Làm ngược để mọi pixel đích đều có giá trị (không bị lỗ hổng).
    """
    A, b = matrix[:, :2], matrix[:, 2]
    A_inv = np.linalg.inv(A)
    out = np.zeros((out_h, out_w, part.shape[2]), float)
    for yd in range(out_h):
        for xd in range(out_w):
            xs, ys = A_inv @ (np.array([xd, yd]) - b)
            out[yd, xd] = bilinear_sample(part, xs, ys)
    return out.astype(np.uint8)
