"""Các nguồn điều khiển nhân vật. Mỗi nguồn có hàm get(app, t, mouse, keys) trả về
(angles, root, valid_hands):
    angles      {tên xương: góc tuyệt đối}  xương không có trong dict thì đi theo xương cha
    root        vị trí gốc hông trên màn hình (để dịch cả nhân vật)
    valid_hands tập {"r", "l"}: tay nào có dữ liệu đáng tin để chơi game
"""

from src.motion.actions import bend_elbow, motion_at, wave_right_arm
from src.motion.kinematics import two_bone_ik
from src.motion.mapping import AngleHolder, RootTracker, landmarks_to_angles
from src.motion.tracking import LANDMARKS, PoseTracker, Smoother

ARMS_DOWN = {"upper_arm_r": 90, "forearm_r": 90, "upper_arm_l": 90, "forearm_l": 90}


def reach_angles(app, side, target, root):
    """Góc hai xương của tay 'side' để cổ tay chạm 'target' (dùng động học nghịch)."""
    up, fo = two_bone_ik(app.shoulder(side, root), target,
                         app.bone_len(f"upper_arm_{side}"), app.bone_len(f"forearm_{side}"), side)
    return {f"upper_arm_{side}": up, f"forearm_{side}": fo}


class MouseSource:
    """Chuột điều khiển cổ tay (tay gần chuột hơn), phím mũi tên trái/phải dịch nhân vật."""
    name = "chuột + phím mũi tên"

    def __init__(self, app):
        self.x = app.root0[0]

    def get(self, app, t, mouse, keys):
        self.x += 8 * (keys.get("right", 0) - keys.get("left", 0))
        self.x = max(60, min(app.W - 60, self.x))
        root = (self.x, app.root0[1])
        angles, valid = dict(ARMS_DOWN), set()
        if app.mode != "obstacle" and mouse is not None:
            side = "l" if mouse[0] < root[0] else "r"
            angles.update(reach_angles(app, side, mouse, root))
            valid = {side}
        return angles, root, valid


class PresetSource:
    """Phát động tác có sẵn, luân phiên mỗi 3 giây (dùng khi chưa có webcam)."""
    name = "động tác mẫu"

    def __init__(self, app, motion=None):
        self.motion = motion

    def get(self, app, t, mouse, keys):
        actions = [wave_right_arm, bend_elbow] + ([lambda x: motion_at(self.motion, x)] if self.motion else [])
        angles = actions[int(t // 3) % len(actions)](t)
        return angles, app.root0, {"r", "l"}


class WebcamSource:
    """Webcam + MediaPipe. Lỗi (thiếu webcam, thiếu mô hình...) sẽ báo từ __init__."""
    name = "webcam"

    def __init__(self, app, model_path):
        self.tracker = PoseTracker(model_path)
        self.smoother, self.rooter = Smoother(alpha=0.5), RootTracker(app.root0, app.W)
        self.holder = AngleHolder(max_hold=10)
        self.preview = None
        self.preview_points = {}

    def get(self, app, t, mouse, keys):
        frame, lm = self.tracker.read()
        # Ảnh và mốc đã lật gương cùng thời điểm. Chỉ làm mượt nhánh điều khiển
        # để xương xem trước không bị trễ so với video khi người dùng vung tay.
        self.preview = frame
        self.preview_points = {
            name: (u, v) for name, ((u, v), confidence) in lm.items()
            if confidence >= 0.5 and 0 <= u <= 1 and 0 <= v <= 1
        } if frame is not None else {}
        pts = {n: self.smoother.update(n, *lm.get(n, (None, 0.0))) for n in LANDMARKS.values()}
        if frame is None:
            return self.holder.update({}), self.rooter.last, set()
        angles, valid = landmarks_to_angles(pts, frame.shape[1], frame.shape[0])
        root = self.rooter.update(pts)
        root = (max(60, min(app.W - 60, root[0])), root[1])
        self.rooter.last = root
        return self.holder.update(angles), root, valid

    def close(self):
        self.preview = None
        self.preview_points = {}
        self.tracker.close()


class BotSource:
    """Người chơi tự động: dùng để kiểm thử cả ứng dụng khi không có người hay webcam."""
    name = "người chơi tự động"

    def __init__(self, app, step=14, hand_speed=22):
        self.x, self.step, self.hand_speed = app.root0[0], step, hand_speed
        self.hand = None                 # vị trí cổ tay hiện tại; tay di chuyển có tốc độ hữu hạn

    def get(self, app, t, mouse, keys):
        angles, valid = dict(ARMS_DOWN), set()
        if app.mode == "whack":
            target = app.game.target
            side = "l" if target[0] < self.x else "r"
            if self.hand is None:
                self.hand = app.shoulder(side, (self.x, app.root0[1]))
            dx, dy = target[0] - self.hand[0], target[1] - self.hand[1]
            dist = (dx * dx + dy * dy) ** 0.5
            k = min(1.0, self.hand_speed / dist) if dist else 0.0       # đi tối đa hand_speed px/khung
            self.hand = (self.hand[0] + dx * k, self.hand[1] + dy * k)
            angles.update(reach_angles(app, side, self.hand, (self.x, app.root0[1])))
            valid = {side}
        elif app.mode == "obstacle":
            self.x += max(-self.step, min(self.step, self._free_x(app) - self.x))
        return angles, (self.x, app.root0[1]), valid

    def _free_x(self, app):
        """Vị trí gần nhất không nằm dưới đường rơi của vật cản sắp tới."""
        box = app.last_box or (0, 0, 120, 400)
        half, size = box[2] / 2 + 10, app.game.size
        bottom = box[1] + box[3]
        zones = [(o["x"] - half, o["x"] + size + half) for o in app.game.obstacles if o["y"] < bottom]
        lo, hi = half, app.W - half
        cands = [self.x, lo, hi] + [z[0] - 1 for z in zones] + [z[1] + 1 for z in zones]
        ok = [c for c in cands if lo <= c <= hi and all(not (a < c < b) for a, b in zones)]
        return min(ok, key=lambda c: abs(c - self.x)) if ok else self.x
