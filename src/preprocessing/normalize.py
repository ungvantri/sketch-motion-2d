"""Chuẩn hóa ảnh: đổi kích thước giữ tỷ lệ, khử nhiễu, hiệu chỉnh độ sáng."""

import cv2
import numpy as np


def resize_keep_ratio(img, target_w, target_h):
    """Thu/phóng ảnh cho vừa khung target_w x target_h, đặt giữa khung.

    Công thức (mục 2.2.2 báo cáo):
        s = min(Wd / W, Hd / H)         (x', y') = (s*x + dx, s*y + dy)
    Trả về (ảnh mới, s, dx, dy) để sau này đổi tọa độ qua lại.
    """
    h, w = img.shape[:2]
    s = min(target_w / w, target_h / h)
    new_w, new_h = int(round(w * s)), int(round(h * s))
    small = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

    canvas = np.full((target_h, target_w, 3), 255, np.uint8)   # nền trắng
    dx = (target_w - new_w) // 2
    dy = (target_h - new_h) // 2
    canvas[dy:dy + new_h, dx:dx + new_w] = small
    return canvas, s, dx, dy


def to_original_coords(x_new, y_new, s, dx, dy):
    """Đổi điểm trên ảnh đã resize về ảnh gốc: ((x'-dx)/s, (y'-dy)/s)."""
    return (x_new - dx) / s, (y_new - dy) / s


def denoise(img, ksize=3):
    """Lọc trung vị: loại đốm nhiễu nhỏ mà vẫn giữ biên khá tốt."""
    return cv2.medianBlur(img, ksize)


def fix_lighting(img):
    """Làm đều độ sáng ảnh chụp giấy: chia ảnh cho 'nền sáng' ước lượng được.

    Nền sáng = ảnh làm mờ rất mạnh (chỉ còn phần sáng thay đổi chậm như bóng).
    """
    blur = cv2.GaussianBlur(img, (0, 0), sigmaX=25)
    out = cv2.divide(img, blur, scale=255)     # out = img / blur * 255
    return out
