"""Động tác có sẵn: trả về góc tuyệt đối (độ) của các xương theo thời gian t (giây)."""

import math


def wave_right_arm(t):
    """Vẫy tay phải: cánh tay trên giơ lên, cẳng tay lắc qua lại."""
    return {
        "upper_arm_r": -60.0,  # giơ chếch lên
        "forearm_r": -90.0 + 30.0 * math.sin(4 * t),  # lắc quanh hướng thẳng lên
    }


def bend_elbow(t):
    """Gập duỗi khuỷu tay phải (tay đưa ngang, cẳng tay lên xuống)."""
    return {
        "upper_arm_r": 0.0,  # cánh tay ngang
        "forearm_r": -45.0 + 45.0 * math.sin(2 * t),  # từ -90 (lên) đến 0 (ngang)
    }


def load_motion(path):
    """Đọc chuỗi động tác mẫu (JSON): {"fps": 30, "frames": [{"forearm_r": -45, ...}, ...]}."""
    import json

    with open(path, encoding="utf-8") as f:
        return json.load(f)


def motion_at(motion, t):
    """Lấy tư thế tại thời điểm t (giây), lặp lại khi hết chuỗi."""
    frames = motion["frames"]
    return dict(frames[int(t * motion["fps"]) % len(frames)])


class PresetSource:
    """Mỗi đoạn kéo dài ba giây. Giữ cùng giao diện dữ liệu với webcam và chuột."""

    name = "động tác mẫu"

    def __init__(self, app, motion=None):
        self.motion = motion

    def get(self, app, t, mouse, keys):
        phase, local = divmod(t, 3.0)
        step = int(phase) % (5 if self.motion else 4)
        root = app.root0
        if step == 0:
            angles = wave_right_arm(local)
        elif step == 1:
            angles = bend_elbow(local)
        elif step == 2:
            angles = {"upper_arm_l": 180, "forearm_l": 180, "upper_arm_r": 0, "forearm_r": 0}
        elif step == 3:
            angles = dict.fromkeys(("upper_arm_l", "forearm_l", "upper_arm_r", "forearm_r"), 90)
        else:
            angles = motion_at(self.motion, local)
        if step == 3 or app.mode == "obstacle":
            # Một chu kỳ qua cả hai bên rồi trở về giữa, không nhảy khi chuyển đoạn.
            dx = app.W * 0.20 * math.sin(2 * math.pi * local / 3)
            root = (app.root0[0] + dx, app.root0[1])
        return angles, root, {"r", "l"}
