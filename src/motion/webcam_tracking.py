"""Theo dõi điểm mốc cơ thể: làm mượt, xử lý điểm mất và đọc webcam bằng MediaPipe."""

import time

import cv2

from src.model_files import read_model
from src.paths import WEBCAM_MODEL

# id điểm mốc của MediaPipe Pose -> tên khớp của nhân vật.
# Ảnh webcam được LẬT GƯƠNG: tay phải của người dùng hiện ở bên phải màn hình,
# nên điểm mốc "phải" (id chẵn) của người dùng -> khớp "_r" của nhân vật.
LANDMARKS = {
    12: "shoulder_r",
    14: "elbow_r",
    16: "wrist_r",
    24: "hip_r",
    11: "shoulder_l",
    13: "elbow_l",
    15: "wrist_l",
    23: "hip_l",
    25: "knee_l",
    26: "knee_r",
    27: "ankle_l",
    28: "ankle_r",
}

# Các điểm bổ sung chỉ dùng cho hình xem trước, không đổi cách điều khiển nhân vật.
PREVIEW_LANDMARKS = {
    **LANDMARKS,
    0: "nose",
    19: "index_l",
    20: "index_r",
    31: "toe_l",
    32: "toe_r",
}


class Smoother:
    """Làm mượt theo hàm mũ:  mới = alpha * đo_được + (1 - alpha) * cũ.

    alpha nhỏ -> mượt, ít rung nhưng trễ.  alpha lớn -> nhạy, nhưng rung nhiều.
    """

    def __init__(self, alpha=0.5):
        self.alpha = alpha
        self.state = {}  # tên điểm mốc -> (x, y) đã làm mượt

    def update(self, name, point, confidence, min_conf=0.5):
        """Trả về vị trí mượt, hoặc None nếu điểm mốc không đủ tin cậy.

        Dùng None (chứ không dùng (0, 0)) để phân biệt "mất dữ liệu" với
        "tay đang ở góc ảnh", tránh tay nhân vật bị giật về góc màn hình.
        """
        if point is None or confidence < min_conf:
            self.state.pop(name, None)  # mất dấu: quên giá trị cũ
            return None
        if name not in self.state:
            self.state[name] = point
        else:
            ox, oy = self.state[name]
            a = self.alpha
            self.state[name] = (a * point[0] + (1 - a) * ox, a * point[1] + (1 - a) * oy)
        return self.state[name]


class PoseDetector:
    """Nhận ảnh BGR và trả ảnh lật gương cùng mốc chuẩn hóa. Không mở thiết bị."""

    def __init__(self, model_path):
        data = read_model(model_path, WEBCAM_MODEL.name)
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision

        self.mp = mp
        options = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=data),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=1,
        )
        self.landmarker = vision.PoseLandmarker.create_from_options(options)
        self.t_ms = 0

    def detect(self, frame):
        """Cả độ hiện diện lẫn khả năng nhìn thấy đều phải đủ để dùng khớp."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        self.t_ms = max(self.t_ms + 1, time.monotonic_ns() // 1_000_000)
        result = self.landmarker.detect_for_video(image, self.t_ms)
        points = {}
        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]
            for i, name in PREVIEW_LANDMARKS.items():
                point = landmarks[i]
                confidence = min(v if v is not None else 1.0 for v in (point.visibility, point.presence))
                points[name] = ((1.0 - point.x, point.y), confidence)
        return cv2.flip(frame, 1), points

    def close(self):
        self.landmarker.close()


class PoseTracker:
    """Chỉ mở camera sau khi đã kiểm tra và nạp mô hình thành công."""

    def __init__(self, model_path, camera_index=0):
        self.detector = PoseDetector(model_path)
        try:
            self.cap = cv2.VideoCapture(camera_index)
        except Exception:
            self.detector.close()
            raise
        if not self.cap.isOpened():
            self.close()
            raise RuntimeError("Không mở được webcam.")

    def read(self):
        ok, frame = self.cap.read()
        if not ok or frame is None or not frame.size:
            return None, {}
        return self.detector.detect(frame)

    def close(self):
        try:
            self.cap.release()
        finally:
            self.detector.close()
