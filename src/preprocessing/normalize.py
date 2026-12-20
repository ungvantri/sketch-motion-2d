"""Chuẩn hóa ảnh màu, giữ tỷ lệ và độ trong suốt."""

import cv2
import numpy as np


def scaled_size(width, height, scale):
    return max(1, round(width * scale)), max(1, round(height * scale))


def resize_keep_ratio(img, target_w, target_h):
    """Đặt giữa khung. Trả về ảnh, s, dx, dy với (x', y') = (s*x + dx, s*y + dy)."""
    h, w = img.shape[:2]
    if min(w, h, target_w, target_h) <= 0:
        raise ValueError("Kích thước ảnh và khung phải dương.")
    s = min(target_w / w, target_h / h)
    size = scaled_size(w, h, s)
    dx, dy = (target_w - size[0]) // 2, (target_h - size[1]) // 2
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR
    has_alpha = img.ndim == 3 and img.shape[2] == 4
    if size == (w, h):
        small = img
    elif has_alpha:
        # Nhân trước với alpha để màu ẩn của pixel trong suốt không lem ra biên.
        premult = img.astype(np.float32)
        premult[..., :3] *= premult[..., 3:] / 255
        out = cv2.resize(premult, size, interpolation=interp)
        out[..., :3] *= 255 / np.maximum(out[..., 3:], 1e-6)
        small = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    else:
        small = cv2.resize(img, size, interpolation=interp)

    canvas = np.full((target_h, target_w, *img.shape[2:]), 0 if has_alpha else 255, img.dtype)
    canvas[dy:dy + size[1], dx:dx + size[0]] = small
    return canvas, s, dx, dy


def to_original_coords(x_new, y_new, s, dx, dy):
    """Đổi điểm trên ảnh đã resize về ảnh gốc."""
    return (x_new - dx) / s, (y_new - dy) / s


def denoise(img, ksize=3, protect_strokes=True):
    """Lọc trung vị, phục hồi nét tối liền nhau mà bộ lọc đã làm sáng."""
    if ksize < 1 or ksize % 2 == 0:
        raise ValueError("Kích thước cửa sổ phải là số lẻ dương.")
    if ksize == 1:
        return img.copy()
    out = img.copy()
    out[..., :3] = cv2.medianBlur(img[..., :3], ksize)
    if protect_strokes:
        diff = cv2.subtract(out[..., :3], img[..., :3])
        dark = (cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY) > 45).astype(np.uint8)
        # Mở hình thái theo bốn hướng, giữ chuỗi ít nhất ba điểm, bỏ đốm đơn.
        keep = np.zeros_like(dark)
        for kernel in (np.ones((1, 3)), np.ones((3, 1)), np.eye(3), np.fliplr(np.eye(3))):
            keep |= cv2.morphologyEx(dark, cv2.MORPH_OPEN, kernel.astype(np.uint8),
                                     borderType=cv2.BORDER_CONSTANT, borderValue=0)
        out[keep > 0] = img[keep > 0]
    return out


def fix_lighting(img, sigma=25):
    """Chia từng kênh màu cho nền sáng ước lượng bằng Gaussian. Giữ nguyên alpha."""
    out = img.copy()
    bgr = img[..., :3]
    blur = cv2.GaussianBlur(bgr, (0, 0), sigmaX=sigma)
    out[..., :3] = cv2.divide(bgr, np.maximum(blur, 1), scale=255)
    return out
