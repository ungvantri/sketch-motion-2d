"""Nhập ảnh: đọc file ảnh và luôn trả về ảnh BGR (3 kênh)."""

import cv2
import numpy as np


def load_image(path):
    """Đọc ảnh từ đường dẫn. Nếu ảnh PNG trong suốt thì dán lên nền trắng."""
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"Không đọc được ảnh: {path}")
    if img.ndim == 2:                       # ảnh xám -> BGR
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:                   # có alpha -> dán lên nền trắng
        alpha = img[:, :, 3:4] / 255.0
        bgr = img[:, :, :3] * alpha + 255 * (1 - alpha)
        return bgr.astype(np.uint8)
    return img
