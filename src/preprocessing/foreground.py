"""Tách nhân vật khỏi nền giấy và tạo ảnh RGBA."""

import cv2
import numpy as np


def stroke_mask(bgr):
    """Tìm các NÉT VẼ (pixel không phải màu giấy) bằng ngưỡng Otsu."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    # THRESH_BINARY_INV: pixel tối (nét vẽ) -> 255, pixel sáng (giấy) -> 0
    _, strokes = cv2.threshold(gray, 0, 255,
                               cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    return strokes


def character_mask(bgr):
    """Mặt nạ nhân vật: 255 = nhân vật, 0 = nền.

    Ý tưởng (Hình 2.1 báo cáo): vùng trắng BÊN TRONG đường viền (áo chưa tô)
    và giấy BÊN NGOÀI có cùng màu, nên không thể chỉ dựa vào màu.
    Cách làm: coi nét vẽ như "bức tường", đổ nước (flood fill) từ góc ảnh.
    Vùng nước tới được = nền. Phần còn lại = nhân vật.
    """
    strokes = stroke_mask(bgr)

    # Nối các nét bị hở nhỏ để "bức tường" kín, nước không tràn vào trong
    kernel = np.ones((3, 3), np.uint8)
    walls = cv2.morphologyEx(strokes, cv2.MORPH_CLOSE, kernel, iterations=2)

    h, w = walls.shape
    flood = walls.copy()
    ff_mask = np.zeros((h + 2, w + 2), np.uint8)   # yêu cầu của floodFill
    cv2.floodFill(flood, ff_mask, (0, 0), 128)     # đổ từ góc trên-trái

    # Pixel nào đã bị tô 128 = nền bên ngoài. Còn lại là nhân vật.
    mask = np.where(flood == 128, 0, 255).astype(np.uint8)
    return mask


def make_rgba(bgr, mask):
    """Ghép ảnh màu với mặt nạ thành ảnh BGRA (alpha = mặt nạ)."""
    b, g, r = cv2.split(bgr)
    return cv2.merge([b, g, r, mask])
