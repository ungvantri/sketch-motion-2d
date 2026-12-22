"""Đọc và ghi ảnh bằng OpenCV, kể cả đường dẫn tiếng Việt trên Windows."""

from pathlib import Path

import cv2
import numpy as np


def load_image(path):
    """Trả về BGR hoặc BGRA uint8, giữ alpha PNG và đổi ảnh xám sang BGR."""
    data = np.frombuffer(Path(path).read_bytes(), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_UNCHANGED) if data.size else None
    if img is None:
        raise ValueError(f"Tệp rỗng hoặc không phải ảnh hợp lệ: {path}")
    if img.dtype == np.uint16:
        img = cv2.convertScaleAbs(img, alpha=1 / 257)
    if img.dtype != np.uint8:
        raise ValueError("Chỉ hỗ trợ ảnh 8 hoặc 16 bit mỗi kênh.")
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] not in (3, 4):
        raise ValueError("Ảnh cần có 1, 3 hoặc 4 kênh.")
    return img


def save_image(path, image):
    """Ghi ảnh xám, BGR hoặc BGRA. Báo lỗi nếu không thể tạo tệp."""
    path = Path(path)
    ok, data = cv2.imencode(path.suffix, image)
    if not ok:
        raise OSError(f"Không mã hóa được ảnh: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data.tobytes())
