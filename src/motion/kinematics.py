"""Tính góc xương và động học thuận (FK)."""

import math


def vector_in_pixels(p_a, p_b, frame_w, frame_h):
    """Vectơ A->B theo PIXEL từ tọa độ chuẩn hóa (u, v) trong [0, 1].

    Phải nhân với kích thước khung hình rồi mới tính góc, nếu không góc bị
    lệch do khung hình không vuông (ví dụ 640x480 cho 36.87 độ thay vì 45).
    """
    return (frame_w * (p_b[0] - p_a[0]), frame_h * (p_b[1] - p_a[1]))


def bone_angle(dx, dy):
    """Góc hướng của xương (độ). Trục y hướng xuống nên góc dương = chiều kim đồng hồ."""
    return math.degrees(math.atan2(dy, dx))


def normalize_angle(deg):
    """Đưa góc về khoảng (-180, 180]. Ví dụ 181 -> -179."""
    deg = (deg + 180) % 360 - 180
    return 180 if deg == -180 else deg


def angle_diff(a, b):
    """Hiệu a - b theo cung ngắn. Ví dụ 179 và -179 chỉ cách nhau 2 độ."""
    return normalize_angle(a - b)


def clamp(value, low, high):
    """Giới hạn biên độ góc khớp."""
    return max(low, min(high, value))


def forward_kinematics(start, length, angle_deg):
    """Điểm cuối B = A + L * (cos(theta), sin(theta))."""
    t = math.radians(angle_deg)
    return (start[0] + length * math.cos(t), start[1] + length * math.sin(t))


def two_bone_ik(shoulder, target, len_upper, len_fore, side="r"):
    """Động học NGHỊCH cho cánh tay 2 đoạn: biết cổ tay cần tới đâu, tìm 2 góc xương.

    Dùng định lý cos trong tam giác vai - khuỷu - cổ tay (3 cạnh đã biết):
        cos(a) = (L1^2 + d^2 - L2^2) / (2 * L1 * d)     d = khoảng cách vai - đích
    Trả về (góc cánh tay trên, góc cẳng tay) tuyệt đối, theo độ.
    side="r": khuỷu gập xuống dưới khi tay đưa sang phải; side="l": tương tự cho tay trái.
    """
    dx, dy = target[0] - shoulder[0], target[1] - shoulder[1]
    base = math.atan2(dy, dx)
    if min(len_upper, len_fore) == 0:  # hai khớp bị kéo trùng nhau
        return math.degrees(base), math.degrees(base)
    d = math.hypot(dx, dy)
    d = max(abs(len_upper - len_fore) + 1e-6, min(len_upper + len_fore - 1e-6, d))
    cos_a = (len_upper ** 2 + d ** 2 - len_fore ** 2) / (2 * len_upper * d)
    a = math.acos(max(-1.0, min(1.0, cos_a)))
    upper = base + (a if side == "r" else -a)
    elbow = (shoulder[0] + len_upper * math.cos(upper), shoulder[1] + len_upper * math.sin(upper))
    wrist = (shoulder[0] + d * math.cos(base), shoulder[1] + d * math.sin(base))
    fore = math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0])
    return math.degrees(upper), math.degrees(fore)
