"""Gợi ý vị trí khớp từ hình học của mặt nạ (bán tự động: người dùng kéo thả để sửa).

Giả định (đúng với phạm vi đề tài): nhân vật nhìn chính diện, đối xứng, dang hai tay
ngang vai. Quy ước: _l là bên trái của ẢNH, _r là bên phải của ẢNH.
"""

import numpy as np

# Vị trí khớp của nhân vật dang tay (_l/_r theo ẢNH)
REST_JOINTS = {
    "hip": (200, 300),
    "neck": (200, 168),
    "head_top": (200, 95),
    "shoulder_l": (168, 186),
    "elbow_l": (108, 186),
    "wrist_l": (45, 186),
    "shoulder_r": (232, 186),
    "elbow_r": (292, 186),
    "wrist_r": (355, 186),
    "hip_l": (176, 300),
    "knee_l": (176, 378),
    "ankle_l": (176, 452),
    "hip_r": (224, 300),
    "knee_r": (224, 378),
    "ankle_r": (224, 452),
}


def _runs(row_bool):
    """Các đoạn liên tiếp của True trong một hàng pixel -> [(đầu, cuối), ...]."""
    padded = np.concatenate([[0], row_bool.astype(np.int8), [0]])
    edges = np.diff(padded)
    return list(zip(np.nonzero(edges == 1)[0], np.nonzero(edges == -1)[0] - 1))


def suggest_joints(mask):
    """Từ mặt nạ (255 = nhân vật) trả về dict 15 khớp {tên: (x, y)}."""
    on = mask > 0
    ys, xs = np.nonzero(on)
    if len(xs) == 0:
        raise ValueError("Mặt nạ trống, chưa có nhân vật.")
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    H = y1 - y0 + 1

    # span[y] = khoảng cách từ pixel trái nhất đến phải nhất của hàng y
    span = np.zeros(mask.shape[0])
    for y in range(y0, y1 + 1):
        r = np.nonzero(on[y])[0]
        if len(r):
            span[y] = r.max() - r.min() + 1

    # 1. Dải tay: các hàng rộng bằng ~ sải tay (>= 80% độ rộng lớn nhất)
    band = np.nonzero(span >= 0.8 * span.max())[0]
    a0 = band[0]
    a1 = a0 + np.nonzero(np.diff(band) > 1)[0][0] if np.any(np.diff(band) > 1) else band[-1]
    arm_y = (a0 + a1) / 2

    # 2. Đầu nằm phía trên dải tay. Tâm dọc cx = trung bình x của các hàng đầu
    head_rows = slice(y0, max(a0, y0 + 1))
    cx = xs[(ys >= y0) & (ys < max(a0, y0 + 1))].mean()
    head_w = span[head_rows].max()
    neck_y = min(y0 + head_w, a0)  # đầu xấp xỉ hình tròn: cao ~ rộng

    # 3. Đáy thân = hàng đầu tiên phía dưới dải tay có KHE giữa hai chân (2 đoạn)
    crotch = None
    for y in range(a1 + 6, y1 + 1):
        runs = [r for r in _runs(on[y]) if r[1] - r[0] >= 3]
        if len(runs) >= 2:
            crotch = y
            break
    if crotch is None or crotch <= a1 + 5 or crotch >= y1:
        raise ValueError("Không thấy khe giữa hai chân; hãy kéo khớp bằng tay.")

    torso_w = np.median(span[a1 + 5 : max(a1 + 6, crotch - 10)])  # bề ngang thân
    hip_y = crotch - 0.02 * H
    ankle_y = y1 - 0.01 * H
    knee_y = (hip_y + ankle_y) / 2

    legs = [r for r in _runs(on[min(crotch + 10, y1)]) if r[1] - r[0] >= 3]
    if len(legs) < 2 or torso_w <= 0:
        raise ValueError("Không xác định được thân và hai chân. Hãy chỉnh lại khớp.")
    lx, rx = [(a + b) / 2 for a, b in (legs[0], legs[-1])]  # tâm hai chân

    sh_l, sh_r = cx - torso_w / 2, cx + torso_w / 2
    wr_l, wr_r = x0 + 2, x1 - 2
    return {
        "hip": (cx, hip_y),
        "neck": (cx, neck_y),
        "head_top": (cx, y0 + 2),
        "shoulder_l": (sh_l, arm_y),
        "elbow_l": ((sh_l + wr_l) / 2, arm_y),
        "wrist_l": (wr_l, arm_y),
        "shoulder_r": (sh_r, arm_y),
        "elbow_r": ((sh_r + wr_r) / 2, arm_y),
        "wrist_r": (wr_r, arm_y),
        "hip_l": (lx, hip_y),
        "knee_l": (lx, knee_y),
        "ankle_l": (lx, ankle_y),
        "hip_r": (rx, hip_y),
        "knee_r": (rx, knee_y),
        "ankle_r": (rx, ankle_y),
    }


def fit_template(box):
    """Co giãn tư thế dang tay theo hộp bao khi không xác định được khớp."""
    x, y, width, height = box
    points = np.array(list(REST_JOINTS.values()))
    left, top = points.min(axis=0)
    span_x, span_y = np.ptp(points, axis=0)
    return {
        key: (x + (px - left) * (width - 1) / span_x, y + (py - top) * (height - 1) / span_y)
        for key, (px, py) in REST_JOINTS.items()
    }
