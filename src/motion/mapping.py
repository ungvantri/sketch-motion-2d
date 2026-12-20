"""Ánh xạ điểm mốc của người dùng lên cây xương nhân vật."""

import math

from src.motion.kinematics import angle_diff, bone_angle, vector_in_pixels

ARM_BONES = {"upper_arm_r": ("shoulder_r", "elbow_r"), "forearm_r": ("elbow_r", "wrist_r"),
             "upper_arm_l": ("shoulder_l", "elbow_l"), "forearm_l": ("elbow_l", "wrist_l")}
ELBOW_LIMIT = 150          # khuỷu chỉ được gập tối đa +-150 độ so với cánh tay trên
LEAN_LIMIT = 25            # thân chỉ được nghiêng tối đa 25 độ


def landmarks_to_angles(points, frame_w, frame_h):
    """points: {tên: (u, v) hoặc None} đã lọc độ tin cậy và làm mượt.

    Trả về (angles, valid_hands):
      angles      = {tên xương: góc tuyệt đối (độ)} chỉ cho xương có ĐỦ 2 đầu mút
      valid_hands = tập {"r", "l"} chỉ tay có dữ liệu cổ tay hợp lệ
    Xương thiếu dữ liệu không có trong angles, nên nhân vật để nó đi theo xương cha
    thay vì giật về góc ảnh.
    """
    angles = {}
    for bone, (a, b) in ARM_BONES.items():
        if points.get(a) is None or points.get(b) is None:
            continue
        dx, dy = vector_in_pixels(points[a], points[b], frame_w, frame_h)
        if math.hypot(dx, dy) < 1e-6:                    # hai đầu trùng nhau: hướng vô nghĩa
            continue
        angles[bone] = bone_angle(dx, dy)

    for s in ("r", "l"):                                 # giới hạn góc gập khuỷu
        up, fo = f"upper_arm_{s}", f"forearm_{s}"
        if up in angles and fo in angles:
            rel = max(-ELBOW_LIMIT, min(ELBOW_LIMIT, angle_diff(angles[fo], angles[up])))
            angles[fo] = angles[up] + rel

    hips = [points.get("hip_l"), points.get("hip_r")]
    sh = [points.get("shoulder_l"), points.get("shoulder_r")]
    if all(p is not None for p in hips + sh):            # thân nghiêng: hông giữa -> vai giữa
        hm = ((hips[0][0] + hips[1][0]) / 2, (hips[0][1] + hips[1][1]) / 2)
        sm = ((sh[0][0] + sh[1][0]) / 2, (sh[0][1] + sh[1][1]) / 2)
        dx, dy = vector_in_pixels(hm, sm, frame_w, frame_h)
        lean = angle_diff(bone_angle(dx, dy), -90)
        angles["torso"] = -90 + max(-LEAN_LIMIT, min(LEAN_LIMIT, lean))

    valid = {s for s in ("r", "l") if f"forearm_{s}" in angles}
    return angles, valid


class RootTracker:
    """Dịch cả nhân vật sang hai bên theo vị trí hông của người dùng (so với lúc đầu)."""

    def __init__(self, rest_root, scene_w, gain=1.5):
        self.rest_root, self.scene_w, self.gain = rest_root, scene_w, gain
        self.ref_u = None
        self.last = tuple(rest_root)

    def update(self, points):
        hl, hr = points.get("hip_l"), points.get("hip_r")
        if hl is None or hr is None:                     # mất hông: giữ vị trí cũ
            return self.last
        u = (hl[0] + hr[0]) / 2
        if self.ref_u is None:
            self.ref_u = u                               # khung hình hợp lệ đầu tiên = vị trí 0
        dx = (u - self.ref_u) * self.scene_w * self.gain
        self.last = (self.rest_root[0] + dx, self.rest_root[1])
        return self.last


def hand_tip(joints, side, extra=15):
    """Đầu bàn tay = cổ tay + 'extra' pixel theo hướng cẳng tay (ngón tay nhô ra khỏi cổ tay)."""
    ex, ey = joints[f"elbow_{side}"]
    wx, wy = joints[f"wrist_{side}"]
    n = math.hypot(wx - ex, wy - ey) or 1.0
    return (wx + extra * (wx - ex) / n, wy + extra * (wy - ey) / n)


class AngleHolder:
    """Giữ góc cũ tối đa 'max_hold' khung hình khi một xương mất dữ liệu ngắn hạn.

    Không có nó, xương mất dữ liệu sẽ đi theo xương cha và đổi hướng đột ngột. Giữ quá lâu
    thì nhân vật 'đơ', nên sau max_hold khung hình (~1/3 giây) mới thả để xương theo cha.
    Chỉ góc được giữ; việc tính điểm trong game vẫn dựa trên valid_hands nên không có chạm giả.
    """

    def __init__(self, max_hold=10):
        self.max_hold, self.last, self.age = max_hold, {}, {}

    def update(self, angles):
        out = dict(angles)
        for bone in list(self.last):
            if bone in angles:
                continue
            self.age[bone] += 1
            if self.age[bone] <= self.max_hold:
                out[bone] = self.last[bone]
            else:
                del self.last[bone], self.age[bone]
        for bone, a in angles.items():
            self.last[bone], self.age[bone] = a, 0
        return out
