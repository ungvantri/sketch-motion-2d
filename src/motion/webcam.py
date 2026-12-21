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

    def get(self, app, t, mouse, keys):
        frame, lm = self.tracker.read()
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
