"""Cắt ảnh nhân vật (RGBA) thành 10 ảnh con theo từng xương."""

import cv2
import numpy as np

from src.compositing.joints import soft_capsule_mask


class Part:
    """Một ảnh con: ảnh BGRA đã cắt, góc trên-trái trong ảnh gốc, điểm neo cục bộ."""

    def __init__(self, image, origin, anchor):
        self.image = image
        self.origin = origin        # (x0, y0): góc trên-trái trong ảnh nhân vật
        self.anchor = anchor        # điểm neo trong HỆ TỌA ĐỘ ẢNH CON = khớp - origin


def cut_parts(rgba, skeleton, overlap=3, feather=2):
    """Với mỗi xương, lấy vùng 'hình viên thuốc' quanh nó giao với nhân vật.

    overlap: kéo dài vùng cắt thêm một chút qua khớp để hai ảnh con chồng nhau,
             tránh hở nền khi xoay (điều kiện phủ ở mục 2.2.3 báo cáo).
    """
    h, w = rgba.shape[:2]
    parts = {}
    for b in skeleton.bones:
        p1, p2 = skeleton.rest[b["start"]], skeleton.rest[b["end"]]
        radius = b["thickness"] / 2 + overlap
        soft = soft_capsule_mask(h, w, p1, p2, radius, feather)   # giá trị 0..1

        part = rgba.copy()
        part[:, :, 3] = (rgba[:, :, 3] * soft).astype(np.uint8)   # alpha mới

        ys, xs = np.nonzero(part[:, :, 3])
        if len(xs) == 0:
            continue
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        crop = part[y0:y1, x0:x1]
        anchor = (p1[0] - x0, p1[1] - y0)
        parts[b["name"]] = Part(crop, (int(x0), int(y0)), anchor)
    return parts
