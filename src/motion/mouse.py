"""Điều khiển tay bằng chuột và dịch hông bằng phím mũi tên."""

import math

from src.motion.kinematics import two_bone_ik

# Thu tay để né thùng. Không dùng tư thế này làm mặc định khi mở ảnh.
ARMS_DOWN = {"upper_arm_r": 90, "forearm_r": 90, "upper_arm_l": 90, "forearm_l": 90}


def reach_angles(app, side, target, root, *, bend=None):
    """Góc hai xương của tay 'side' để cổ tay chạm 'target' (dùng động học nghịch)."""
    up, fo = two_bone_ik(
        app.shoulder(side, root),
        target,
        app.bone_len(f"upper_arm_{side}"),
        app.bone_len(f"forearm_{side}"),
        bend or side,
    )
    return {f"upper_arm_{side}": up, f"forearm_{side}": fo}


class MouseSource:
    """Xem thử giữ dáng ảnh cho đến khi kéo tay. Đập chuột bám theo con trỏ."""

    name = "chuột + phím mũi tên"

    def __init__(self, app):
        self.home_x = app.root0[0]
        self.reset_pose()

    def reset_pose(self):
        self.x = self.home_x
        self.angles = {}
        self.displayed = {}
        self.drag = None

    @staticmethod
    def wrist_at(app, joints, point):
        distance, side = min((math.dist(point, joints[f"wrist_{s}"]), s) for s in "lr")
        if distance <= max(34, app.bone_len(f"forearm_{side}") * 0.6):
            return side
        return None

    def begin_drag(self, app, point):
        """Bắt cổ tay gần nhất và giữ đúng điểm nắm kể cả khi bấm vào ngón tay."""
        self.drag = None
        root = (self.x, app.root0[1])
        joints, _ = app.skel.pose(self.displayed or self.angles, root)
        side = self.wrist_at(app, joints, point)
        if side is None:
            return
        x, y = joints[f"wrist_{side}"]
        # Hai nghiệm IK có cùng cổ tay. Giữ phía khuỷu đang gập để tay không lật.
        sx, sy = joints[f"shoulder_{side}"]
        ex, ey = joints[f"elbow_{side}"]
        wx, wy = joints[f"wrist_{side}"]
        cross = (wx - sx) * (ey - sy) - (wy - sy) * (ex - sx)
        bend = side if abs(cross) < 1e-5 else ("r" if cross > 0 else "l")
        self.drag = side, bend, x - point[0], y - point[1]
        self.aim = math.atan2(wy - sy, wx - sx)

    def move_drag(self, app, point):
        if self.drag is None:
            return
        side, bend, dx, dy = self.drag
        target = point[0] + dx, point[1] + dy
        root = (self.x, app.root0[1])
        # Chỉ khi kéo trực tiếp: chừa khoảng gập để hai ống tay không
        # nằm đè khít lên nhau. Trò chơi vẫn với tới đúng vị trí mục tiêu.
        sx, sy = app.shoulder(side, root)
        vx, vy = target[0] - sx, target[1] - sy
        upper = app.bone_len(f"upper_arm_{side}")
        lower = app.bone_len(f"forearm_{side}")
        limit = math.sqrt(
            upper**2 + lower**2 + 2 * upper * lower * math.cos(math.radians(140))
        )
        distance = math.hypot(vx, vy)
        aim = math.atan2(vy, vx)
        # Khi với qua ngực, khuỷu nằm phía dưới đường vai – cổ tay.
        # Chừa một góc gập nhỏ khi đích vượt tầm, tránh duỗi thành thanh
        # thẳng và tránh để bắp tay đè lên cổ. Không áp dụng cho trò chơi.
        inward = vx if side == "l" else -vx
        if min(upper, lower) > 0:
            reach = upper + lower
            if inward > 0.22 * reach and vy > -0.6 * reach and distance > limit:
                bend = "r" if side == "l" else "l"
            flex = min(1, max(0, inward / (0.72 * reach), -vy / reach * 0.62))
            maximum = reach * (1 - 0.085 * flex**2)
            if distance > maximum:
                target = sx + maximum * math.cos(aim), sy + maximum * math.sin(aim)
        if distance < limit:
            # Hướng vai tới cổ tay không xác định ngay tại tâm. Giảm
            # độ nhạy ở đó để chuột xê dịch một pixel không lật khuỷu.
            turn = math.remainder(aim - self.aim, math.tau)
            aim = self.aim + turn * min(1.0, (distance / (0.55 * limit)) ** 2)
            target = sx + limit * math.cos(aim), sy + limit * math.sin(aim)
        self.aim = aim
        self.angles.update(reach_angles(app, side, target, root, bend=bend))

    def end_drag(self):
        self.drag = None

    def get(self, app, t, mouse, keys):
        self.x += 8 * (keys.get("right", 0) - keys.get("left", 0))
        self.x = app.clamp_x(self.x)
        root = (self.x, app.root0[1])
        if app.mode == "preview":
            # Hạn chế đổi góc đột ngột khi chuột đi qua vai hoặc đổi nghiệm gập.
            for name, target in self.angles.items():
                if name not in self.displayed:
                    self.displayed[name] = next(
                        b["rest_angle"] for b in app.skel.bones if b["name"] == name
                    )
                delta = math.remainder(target - self.displayed[name], 360)
                self.displayed[name] += max(-23, min(23, delta))
            return self.displayed.copy(), root, set()
        if app.mode == "obstacle":
            return ARMS_DOWN.copy(), root, set()
        if app.mode == "whack" and mouse is not None:
            side = "l" if mouse[0] < root[0] else "r"
            return reach_angles(app, side, mouse, root), root, {side}
        return {}, root, set()
