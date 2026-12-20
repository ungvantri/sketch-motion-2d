"""Cây xương 2D: lưu quan hệ cha-con và tính lại vị trí khớp bằng động học thuận (FK).

Quy ước demo: tên có đuôi _r là bên PHẢI CỦA ẢNH, _l là bên TRÁI CỦA ẢNH.
"""

import math

import numpy as np

from src.motion.kinematics import bone_angle, forward_kinematics, normalize_angle

# (tên xương, khớp đầu, khớp cuối, xương cha, độ dày để cắt ảnh con)
# Xếp theo thứ tự cha trước, con sau.
BONE_TABLE = [
    ("torso",       "hip",        "neck",     None,        70),
    ("head",        "neck",       "head_top", "torso",     60),
    ("upper_arm_l", "shoulder_l", "elbow_l",  "torso",     26),
    ("forearm_l",   "elbow_l",    "wrist_l",  "upper_arm_l", 24),
    ("upper_arm_r", "shoulder_r", "elbow_r",  "torso",     26),
    ("forearm_r",   "elbow_r",    "wrist_r",  "upper_arm_r", 24),
    ("thigh_l",     "hip_l",      "knee_l",   "torso",     30),
    ("shin_l",      "knee_l",     "ankle_l",  "thigh_l",   26),
    ("thigh_r",     "hip_r",      "knee_r",   "torso",     30),
    ("shin_r",      "knee_r",     "ankle_r",  "thigh_r",   26),
]


class Skeleton:
    def __init__(self, rest_joints):
        """rest_joints: dict tên khớp -> (x, y) trong tư thế ban đầu."""
        self.rest = {k: np.array(v, float) for k, v in rest_joints.items()}
        self.bones = []
        for name, a, b, parent, thick in BONE_TABLE:
            d = self.rest[b] - self.rest[a]
            self.bones.append({
                "name": name, "start": a, "end": b, "parent": parent,
                "thickness": thick,
                "length": float(np.hypot(*d)),               # chiều dài xương L
                "rest_angle": bone_angle(d[0], d[1]),        # hướng ban đầu
            })

    def pose(self, angles=None, root=None):
        """Tính vị trí khớp mới.

        angles: dict tên xương -> góc TUYỆT ĐỐI (độ). Xương không có trong dict
                sẽ xoay theo xương cha (cứng, như dính liền).
        root:   vị trí mới của gốc hông (để cả nhân vật dịch chuyển).
        Trả về (joints, deltas): vị trí khớp mới và góc cần xoay của từng bộ phận.
        """
        angles = angles or {}
        root = np.array(root, float) if root is not None else self.rest["hip"]
        start_new, delta = {}, {}

        for b in self.bones:
            name, parent = b["name"], b["parent"]
            if parent is None:
                start_new[name] = root
                par_delta = 0.0
            else:
                p = next(x for x in self.bones if x["name"] == parent)
                # vị trí khớp đầu = khớp đầu của cha + (độ lệch ban đầu) đã xoay
                off = self.rest[b["start"]] - self.rest[p["start"]]
                t = math.radians(delta[parent])
                rot = np.array([[math.cos(t), -math.sin(t)],
                                [math.sin(t),  math.cos(t)]])
                start_new[name] = start_new[parent] + rot @ off
                par_delta = delta[parent]

            if name in angles:
                delta[name] = normalize_angle(angles[name] - b["rest_angle"])
            else:
                delta[name] = par_delta                      # đi theo xương cha

        joints = {}
        for b in self.bones:
            name = b["name"]
            joints[b["start"]] = tuple(start_new[name])
            angle = b["rest_angle"] + delta[name]
            joints[b["end"]] = forward_kinematics(start_new[name], b["length"], angle)
        return joints, delta
