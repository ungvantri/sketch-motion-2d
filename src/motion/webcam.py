"""Biến một lần đọc webcam thành tư thế điều khiển và dữ liệu xem trước."""

from src.motion.pose_mapping import AngleHolder, RootTracker, landmarks_to_angles
from src.motion.webcam_tracking import LANDMARKS, PoseTracker, Smoother


class WebcamSource:
    """Webcam + MediaPipe. Lỗi (thiếu webcam, thiếu mô hình...) sẽ báo từ __init__."""

    name = "webcam"

    def __init__(self, app, model_path):
        self.tracker = PoseTracker(model_path)
        self.smoother, self.rooter = Smoother(alpha=0.5), RootTracker(app.root0, app.W)
        self.holder = AngleHolder(max_hold=10)
        self.preview = None
        self.preview_points = {}
        self.misses = 0
        self.hips_visible = False

    def get(self, app, t, mouse, keys):
        frame, lm = self.tracker.read()
        self.misses = self.misses + 1 if frame is None else 0
        if self.misses >= 30:
            raise RuntimeError("Webcam đã mất tín hiệu.")
        # Ảnh và mốc đã lật gương cùng thời điểm. Chỉ làm mượt nhánh điều khiển
        # để xương xem trước không bị trễ so với video khi người dùng vung tay.
        self.preview = frame
        self.preview_points = (
            {
                name: (u, v)
                for name, ((u, v), confidence) in lm.items()
                if confidence >= 0.5 and 0 <= u <= 1 and 0 <= v <= 1
            }
            if frame is not None
            else {}
        )
        # Cả hai nhánh loại mốc ngoài khung. Không chấm điểm bằng cổ tay đã khuất.
        pts = {
            name: self.smoother.update(
                name, self.preview_points.get(name), lm[name][1] if name in lm else 0.0
            )
            for name in LANDMARKS.values()
        }
        self.hips_visible = pts["hip_l"] is not None and pts["hip_r"] is not None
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
