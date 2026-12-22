"""Biến một lần đọc webcam thành tư thế điều khiển và dữ liệu xem trước."""

from src.motion.pose_mapping import TrackedPose
from src.motion.webcam_tracking import PoseTracker


class WebcamSource(TrackedPose):
    """Webcam + MediaPipe. Lỗi (thiếu webcam, thiếu mô hình...) sẽ báo từ __init__."""

    name = "webcam"

    def __init__(self, app, model_path):
        self.tracker = PoseTracker(model_path)
        super().__init__(app)
        self.misses = 0

    def get(self, app, t, mouse, keys):
        sample = self.tracker.read()
        if sample is None:
            # Không lọc lặp hoặc đếm mất tín hiệu giữa hai lần nhận dạng.
            return self.pose
        frame, lm = sample
        self.misses = self.misses + 1 if frame is None else 0
        if self.misses >= 30:
            raise RuntimeError("Webcam đã mất tín hiệu.")
        return self.update_pose(app, frame, lm)

    def close(self):
        self.preview = None
        self.preview_points = {}
        self.tracker.close()
