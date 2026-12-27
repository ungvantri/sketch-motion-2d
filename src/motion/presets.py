"""Động tác có sẵn: trả về góc tuyệt đối (độ) của các xương theo thời gian t (giây)."""

import math

from src.motion.kinematics import angle_diff, bone_angle, two_bone_ik

PRESETS = {
    "auto": "Phát lần lượt",
    "wave": "Vẫy chào",
    "curl": "Gập khuỷu tay",
    "stretch": "Dang hai tay",
    "step": "Bước ngang",
    "march": "Đi tại chỗ",
    "jump": "Bật nhảy",
    "jacks": "Nhảy dang chân",
    "box": "Đấm luân phiên",
    "dance": "Nhún theo nhịp",
    "knees": "Nâng cao gối",
    "cheer": "Ăn mừng",
}
SPEEDS = (0.5, 1.0, 1.5, 2.0)


class PresetAngles(dict):
    """Góc xương kèm mức giữ đế giày và nắm tay, từ 0 đến 1."""

    plant = 0.0
    fist = 0.0


def _plant(app, angles, drop, shift=0, feet=None):
    """Giải ngược từ mắt cá cố định trên sàn khi khuỵu gối hoặc bước ngang."""
    rest = app.skel.rest
    for side in "lr":
        dx, dy = feet[side] if feet else (0, 0)
        target = rest["ankle_" + side] + (dx - shift, dy - drop)
        thigh, shin = two_bone_ik(
            rest["hip_" + side],
            target,
            app.bone_len("thigh_" + side),
            app.bone_len("shin_" + side),
            "r" if side == "l" else "l",
        )
        angles["thigh_" + side] = thigh
        angles["shin_" + side] = shin
    angles.plant = 1.0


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


def _finite_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def load_motion(path):
    """Đọc động tác vẫy hai tay từ các góc cánh tay phải, đơn vị độ."""
    import json

    try:
        with open(path, encoding="utf-8-sig") as f:
            motion = json.load(f)
        fps, frames = motion["fps"], motion["frames"]
        if not _finite_number(fps) or fps <= 0 or not isinstance(frames, list) or not frames:
            raise ValueError
        for frame in frames:
            if not all(_finite_number(frame[name]) for name in ("upper_arm_r", "forearm_r")):
                raise ValueError
    except (KeyError, TypeError, ValueError, OverflowError, RecursionError) as error:
        raise ValueError("Động tác cần FPS dương và đủ góc cánh tay, cẳng tay ở từng khung.") from error
    return motion


def motion_at(motion, t):
    """Lấy tư thế tại thời điểm t (giây), lặp lại khi hết chuỗi."""
    frames = motion["frames"]
    return dict(frames[int(t * motion["fps"]) % len(frames)])


def _arms(upper, forearm):
    """Đối xứng hai tay qua trục dọc của cơ thể."""
    return {
        "upper_arm_l": 180 - upper,
        "forearm_l": 180 - forearm,
        "upper_arm_r": upper,
        "forearm_r": forearm,
    }


def _stride(angles, phase, amplitude):
    for side, sign in (("l", 1), ("r", -1)):
        lift = max(0, sign * math.sin(phase))
        angles[f"thigh_{side}"] = 90 + sign * amplitude * lift
        angles[f"shin_{side}"] = 90 - sign * amplitude * 0.65 * lift
        angles[f"upper_arm_{side}"] = 90 + sign * 36 * (1 - lift)
        angles[f"forearm_{side}"] = 90 + sign * (42 + 60 * (1 - lift))


def _pose(app, name, t, motion):
    phase = math.tau * t / 1.5
    beat = math.sin(phase)
    pulse = (1 - math.cos(phase)) * 0.5
    x, y = app.root0
    leg = min(app.bone_len("thigh_" + side) + app.bone_len("shin_" + side) for side in "lr")
    angles = PresetAngles()
    if name == "wave":
        angles.update(wave_right_arm(t))
        head = app.parts.get("head")
        if head is not None:
            # Ở hình vẽ đầu lớn hoặc góc quay về phía tay vẫy, bàn tay
            # có thể khuất sau đầu. Chừa khoảng theo chiều dài bắp tay.
            rim = head.origin[0] + head.image.shape[1] - app.skel.rest["shoulder_r"][0]
            ratio = rim / max(1, app.bone_len("upper_arm_r"))
            spread = min(1.0, max(0.0, (ratio + 0.4) / 1.6))
            angles["upper_arm_r"] += 45 * spread
            angles["forearm_r"] += (60 - 15 * math.sin(4 * t)) * spread
        angles["head"] = -90 + 5 * beat
    elif name == "curl":
        angles.update(bend_elbow(t))
    elif name == "stretch":
        spread = 70 * math.sin(math.pi * t / 3) ** 2
        angles.update(_arms(spread, spread))
    elif name == "step":
        _stride(angles, phase * 2, 29)
        if app.mode == "preview":
            # Đổi chân trụ từng nửa bước. Chỉ chân đang nhấc đi tới
            # vị trí kế tiếp, tránh trượt cả hai đế theo vị trí hông.
            step, u = divmod((t + 0.75) / 0.375, 1.0)
            span = min(leg * 0.22, 36)
            stops = (0, 1, 1, 2, 2, 1, 1, 0, 0)
            index = int(step) % 8
            moving = "r" if (index % 2 == 0) == (index < 4) else "l"
            old, new = stops[max(0, index - 1)], stops[index + 1]
            move = old + (new - old) * u**2 * (3 - 2 * u)
            planted = stops[index]
            shift = span * ((move + planted) / 2 - 1)
            lift = min(16, 0.1 * leg) * math.sin(math.pi * u) ** 2
            feet = {s: (span * (planted - 1), 0) for s in "lr"}
            feet[moving] = (span * (move - 1), -lift)
            drop = leg * 0.045 + lift * 0.15
            _plant(app, angles, drop, shift, feet)
            x += shift
            y += drop
    elif name in ("march", "knees"):
        _stride(angles, phase, 44 if name == "march" else 78)
        x += min(12, leg * 0.1) * beat
    elif name in ("jump", "jacks"):
        # Khuỵu gối khi lấy đà và tiếp đất. Hông đi theo quỹ đạo parabol trên không.
        cycle = (t / 1.5) % 1
        air = max(0.0, 1 - ((cycle - 0.5) / 0.29) ** 2)
        max_bend = 24 if app.mode == "preview" else 28
        bend = (
            max_bend * math.sin(math.pi * min(cycle, 1 - cycle) / 0.21) ** 2
            if not air
            else 0
        )
        spread = 28 * air if name == "jacks" else 0
        jump = min(leg * 0.47, 64, app.jump_clearance)
        drop = leg * (1 - math.cos(math.radians(bend)))
        y += drop - jump * air
        if app.mode != "preview":
            # Giữ quỹ đạo và vùng va chạm đã dùng để tính điểm trong trò chơi.
            for side, sign in (("l", 1), ("r", -1)):
                angles[f"thigh_{side}"] = 90 + sign * (bend + spread)
                angles[f"shin_{side}"] = 90 + sign * (spread - bend)
        elif not air:
            _plant(app, angles, drop)
        else:
            angles.plant = (1 - air) ** 2
            for side, sign in (("l", 1), ("r", -1)):
                for part in ("thigh_", "shin_"):
                    key = part + side
                    bone = next(b for b in app.skel.bones if b["name"] == key)
                    angles[key] = bone["rest_angle"] + sign * spread
        angles.update(_arms(80 - 134 * pulse, 85 - 150 * pulse))
    elif name == "box":
        angles.fist = 1.0
        angles["torso"] = -90 + beat * 6
        for side, sign in (("l", 1), ("r", -1)):
            punch = max(0, sign * beat) ** 2
            angles[f"upper_arm_{side}"] = 90 + sign * (35 + punch * 55)
            angles[f"forearm_{side}"] = 90 + sign * (165 - punch * 75)
    elif name == "dance":
        angles.update(_arms(20 - 35 * beat, -55 + 30 * beat))
        angles.update(torso=-90 + 9 * beat, head=-90 - 8 * beat)
        x += 14 * beat
        bend = 20 * abs(math.cos(phase))
        y += leg * (1 - math.cos(math.radians(bend)))
        angles.update(thigh_l=90 + bend, shin_l=90 - bend, thigh_r=90 - bend, shin_r=90 + bend)
    elif name == "cheer":
        angles.update(_arms(-30 + 27 * beat, -68 - 18 * beat))
        angles["head"] = -90 + 6 * beat
        y -= 9 * abs(beat)
    elif name == "file":
        # Đọc xuôi rồi ngược để hai đầu chuỗi nối liền nhau.
        period = (len(motion["frames"]) - 1) / motion["fps"]
        local = period - abs(t % (2 * period) - period) if period else 0
        right = motion_at(motion, local)
        angles.update(_arms(right["upper_arm_r"] + 32, right["forearm_r"] + 12))
    if (name == "step" and app.mode != "preview") or app.mode == "obstacle":
        x += app.W * 0.20 * math.sin(math.tau * t / 3)
    return angles, (x, y)


def _blend(app, start, end, progress):
    """Trộn vị trí hông và góc xương, áp dụng hướng xương cha cho góc còn thiếu."""
    weight = progress**2 * (3 - 2 * progress)
    angles = PresetAngles()
    for attr in ("plant", "fist"):
        a, b = (getattr(pair[0], attr, 0) for pair in (start, end))
        setattr(angles, attr, a + weight * (b - a))
    offsets = [{None: 0}, {None: 0}]
    for bone in app.skel.bones:
        key, rest = bone["name"], bone["rest_angle"]
        values = []
        for (pose, _), delta in zip((start, end), offsets):
            value = pose.get(key, rest + delta[bone["parent"]])
            delta[key] = value - rest
            values.append(value)
        a, b = values
        angles[key] = a + weight * angle_diff(b, a)
    root = tuple(a + weight * (b - a) for a, b in zip(start[1], end[1]))
    return angles, root


class PresetSource:
    """Giữ một bài đã chọn hoặc nối các bài theo thứ tự, mỗi bài ba giây."""

    name = "động tác mẫu"

    def __init__(self, app, motion=None, selected="auto", speed=1.0):
        self.motion = motion
        self.choices = dict(PRESETS)
        if motion:
            self.choices["file"] = "Vẫy hai tay"
        self.sequence = list(self.choices)[1:]
        self.select(selected)
        self.speed = speed

    def select(self, name, *, transition_from=None):
        if name not in self.choices:
            raise ValueError("Động tác không có trong danh sách.")
        self.selected = name
        self.transition = None
        if transition_from is not None and transition_from.joints:
            points = transition_from.joints
            angles = PresetAngles()
            last = getattr(transition_from, "last_pose", None)
            angles.plant = getattr(last, "plant", 0)
            angles.fist = getattr(last, "fist", 0)
            for bone in transition_from.skel.bones:
                x, y = points[bone["start"]]
                u, v = points[bone["end"]]
                angles[bone["name"]] = bone_angle(u - x, v - y)
            self.transition = (angles, points["hip"])

    def pose(self, app, name, t):
        if name != "auto":
            return _pose(app, name, t, self.motion)
        phase, local = divmod(t, 3.0)
        i = int(phase) % len(self.sequence)
        angles, root = _pose(app, self.sequence[i], local, self.motion)
        if local > 2.65:
            # Nối 0,35 giây cuối bằng nội suy theo cung ngắn, giữ nguyên chiều dài xương.
            end = _pose(app, self.sequence[(i + 1) % len(self.sequence)], 0, self.motion)
            return _blend(app, (angles, root), end, (local - 2.65) / 0.35)
        return angles, root

    def get(self, app, t, mouse, keys):
        elapsed = t * self.speed
        angles, root = self.pose(app, self.selected, elapsed)
        if self.transition is not None:
            if elapsed < 0.35:
                angles, root = _blend(app, self.transition, (angles, root), elapsed / 0.35)
            else:
                self.transition = None
        return angles, root, {"r", "l"}
