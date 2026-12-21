"""Theo dõi điểm mốc cơ thể: làm mượt, xử lý điểm mất và đọc webcam bằng MediaPipe."""

import os
import time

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


class PoseTracker:
    """Đọc webcam và lấy điểm mốc bằng MediaPipe PoseLandmarker (API mới, "Tasks").

    CẦN: webcam, thư viện mediapipe, và tệp mô hình pose_landmarker_lite.task tải
    bằng python -m tools.download_models, đặt ở assets/models/. Khi thiếu một trong ba, __init__ báo lỗi rõ ràng
    để chương trình tự quay về chế độ chuột / động tác mẫu.
    """

    def __init__(self, model_path, camera_index=0):
        if not os.path.isfile(model_path):
            raise FileNotFoundError(
                f"Chưa có mô hình tư thế: {model_path}\nChạy python -m tools.download_models"
            )
        import cv2
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision

        self.cv2, self.mp = cv2, mp
        options = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_poses=1,
        )
        self.landmarker = vision.PoseLandmarker.create_from_options(options)
        try:
            self.cap = cv2.VideoCapture(camera_index)
        except Exception:
            self.landmarker.close()
            raise
        if not self.cap.isOpened():
            self.close()
            raise RuntimeError("Không mở được webcam.")
        self.t_ms = 0

    def read(self):
        """Trả về (khung hình đã lật gương, {tên: ((u, v), độ tin cậy)}).

        Không có người trong khung -> dict rỗng. u, v chuẩn hóa trong [0, 1],
        u đã lật gương (1 - u) để khớp với ảnh hiển thị.
        """
        ok, frame = self.cap.read()
        if not ok:
            return None, {}
        rgb = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        self.t_ms = max(self.t_ms + 1, time.monotonic_ns() // 1_000_000)
        result = self.landmarker.detect_for_video(image, self.t_ms)
        points = {}
        if result.pose_landmarks:
            lm = result.pose_landmarks[0]
            for i, name in PREVIEW_LANDMARKS.items():
                vis = lm[i].visibility if lm[i].visibility is not None else 1.0
                points[name] = ((1.0 - lm[i].x, lm[i].y), vis)
        return self.cv2.flip(frame, 1), points

    def close(self):
        self.cap.release()
        self.landmarker.close()
