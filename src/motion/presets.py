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
    """Phát động tác có sẵn, luân phiên mỗi 3 giây (dùng khi chưa có webcam)."""

    name = "động tác mẫu"

    def __init__(self, app, motion=None):
        self.motion = motion

    def get(self, app, t, mouse, keys):
        actions = [wave_right_arm, bend_elbow] + (
            [lambda x: motion_at(self.motion, x)] if self.motion else []
        )
        angles = actions[int(t // 3) % len(actions)](t)
        return angles, app.root0, {"r", "l"}
