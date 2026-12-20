"""Cắt RGBA thành các ảnh con BGRA cho OpenCV, giữ cả nét nằm ngoài vùng xương."""

import cv2
import numpy as np

from src.compositing.joints import soft_capsule_mask


class Part:
    """Ảnh BGRA, góc trên trái trên ảnh làm việc và điểm neo cục bộ."""

    def __init__(self, image, origin, anchor):
        self.image = image
        self.origin = origin
        self.anchor = anchor


def _assign_details(alpha, layers, segments):
    """Gán nét thừa và biên PNG bán trong suốt cho đúng một đoạn xương gần nhất."""
    covered = np.maximum.reduce(layers)
    # Biên mềm chỉ dùng ở phần chồng lấn. Ở đường bao ngoài phải giữ đủ alpha,
    # nếu không có thể xuất hiện một vệt nền giữa nét mực và phần trong nhân vật.
    ys, xs = np.nonzero((alpha > 0) & (covered < 255))
    if not len(xs):
        return
    points = np.column_stack((xs, ys))
    best = np.full(len(xs), np.inf)
    owners = np.zeros(len(xs), int)
    for i, (a, b) in enumerate(segments):
        ab = b - a
        diff = points - a
        t = np.clip((diff @ ab) / max(ab @ ab, 1e-9), 0, 1)
        distance = np.sum((diff - t[:, None] * ab) ** 2, axis=1)
        closer = distance < best
        owners[closer] = i
        best[closer] = distance[closer]
    for i, layer in enumerate(layers):
        layer[ys, xs] = np.where(owners == i, alpha[ys, xs], 0)


def cut_parts(rgba, skeleton, overlap=3, feather=2):
    """Cắt theo hình viên thuốc, chồng lấn tại các khớp để giảm khe hở khi xoay."""
    h, w = rgba.shape[:2]
    bgra = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)
    segments, layers = [], []
    for bone in skeleton.bones:
        a, b = skeleton.rest[bone["start"]], skeleton.rest[bone["end"]]
        segments.append((a, b))
        radius = bone["thickness"] / 2 + overlap
        soft = soft_capsule_mask(h, w, a, b, radius, feather)
        layers.append((rgba[..., 3] * soft).astype(np.uint8))
    _assign_details(rgba[..., 3], layers, segments)

    # Đầu lớn của tranh hoạt hình có thể gần xương tay hơn trục đầu.
    # Giữ nguyên đường bao phía trên cổ nếu hai tay ở bên dưới.
    neck_y = int(round(skeleton.rest["neck"][1]))
    hand_y = min(skeleton.rest[f"{name}_{s}"][1] for s in ("l", "r") for name in ("elbow", "wrist"))
    if hand_y >= neck_y and neck_y - skeleton.rest["head_top"][1] > h * 0.22:
        # Tay dang ngang có thể cao hơn cổ một phần găng hoặc tay áo.
        # Giới hạn vùng giữ đầu ở giữa hai vai trong những hàng đó.
        shoulders = [skeleton.rest[f"shoulder_{s}"] for s in ("l", "r")]
        head = np.zeros((h, w), bool)
        head[:neck_y] = True
        if hand_y < neck_y + h * 0.09:
            top = max(0, round(min(hand_y, *(p[1] for p in shoulders)) - h * 0.08))
            left, right = sorted(round(p[0]) for p in shoulders)
            # Giữ đường cong từ má về vai, thu hẹp dần tại cổ.
            rows, cols = np.ogrid[top:neck_y, :w]
            margin = np.maximum(0, neck_y - rows) + 0.014 * h
            head[top:neck_y] &= (cols >= left - margin) & (cols < right + margin)
        for bone, layer in zip(skeleton.bones, layers):
            layer[head] = rgba[..., 3][head] if bone["name"] == "head" else 0

    parts = {}
    for bone, (a, _), layer in zip(skeleton.bones, segments, layers):
        x, y, width, height = cv2.boundingRect(layer)
        if not width:
            continue
        area = np.s_[y:y + height, x:x + width]
        crop = bgra[area].copy()
        crop[..., 3] = layer[area]
        parts[bone["name"]] = Part(crop, (x, y), (a[0] - x, a[1] - y))
    return parts
