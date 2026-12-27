"""Theo dõi điểm mốc cơ thể: làm mượt, xử lý điểm mất và đọc webcam bằng MediaPipe."""

import math
import time
from threading import Condition, Event, Thread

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

# Mốc bổ sung cho hình xem trước và tùy chọn quay theo khuôn mặt.
PREVIEW_LANDMARKS = {
    **LANDMARKS,
    0: "nose",
    7: "ear_l",
    8: "ear_r",
    19: "index_l",
    20: "index_r",
    31: "toe_l",
    32: "toe_r",
}


class Smoother:
    """Làm mượt theo hàm mũ:  mới = alpha * đo_được + (1 - alpha) * cũ.

    alpha nhỏ -> mượt, ít rung nhưng trễ.  alpha lớn -> nhạy, nhưng rung nhiều.
    """

    def __init__(self, alpha=0.5, *, adaptive=False):
        self.alpha = alpha
        self.adaptive = adaptive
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
            if self.adaptive:
                distance = math.hypot(point[0] - ox, point[1] - oy)
                # Hạn chế rung khi đứng yên, bám sát hơn khi vung tay.
                a += (0.9 - a) * min(1.0, max(0.0, (distance - 0.02) / 0.06))
            self.state[name] = (
                a * point[0] + (1 - a) * ox,
                a * point[1] + (1 - a) * oy,
            )
        return self.state[name]


class PoseDetector:
    """Nhận BGR và trả ảnh cùng mốc chuẩn hóa. Chỉ lật gương với webcam."""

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

    def detect(self, frame, *, mirror=True, timestamp_ms=None):
        """Cả độ hiện diện lẫn khả năng nhìn thấy đều phải đủ để dùng khớp."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        if timestamp_ms is None:
            timestamp_ms = time.monotonic_ns() // 1_000_000
        self.t_ms = max(self.t_ms + 1, timestamp_ms)
        result = self.landmarker.detect_for_video(image, self.t_ms)
        points = {}
        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]
            for i, name in PREVIEW_LANDMARKS.items():
                point = landmarks[i]
                confidence = min(
                    v if v is not None else 1.0
                    for v in (point.visibility, point.presence)
                )
                # Video chính diện giữ nguyên chiều ảnh. Tay phải của người
                # trong clip nằm bên trái ảnh, tương ứng xương _l của hình vẽ.
                if not mirror and name != "nose":
                    name = name[:-1] + ("l" if name.endswith("_r") else "r")
                x = 1.0 - point.x if mirror else point.x
                points[name] = ((x, point.y), confidence)
        return (cv2.flip(frame, 1) if mirror else frame), points

    def close(self):
        self.landmarker.close()


class PoseTracker:
    """Thu hình và nhận dạng độc lập. Mỗi bước chỉ giữ mẫu mới nhất.

    read() trả None khi chưa có kết quả mới, (None, {}) khi mất hình,
    hoặc cặp (BGR lật gương, mốc chuẩn hóa) của cùng một lần chụp.
    """

    MAX_AGE = 0.20  # giây từ lúc đọc ảnh, không tính từ lúc suy luận xong

    def __init__(self, model_path, camera_index=0):
        self.detector = PoseDetector(model_path)
        try:
            self.cap = cv2.VideoCapture(camera_index)
            if not self.cap.isOpened():
                self.cap.release()
                raise RuntimeError("Không mở được webcam.")
        except Exception:
            self.detector.close()
            raise
        self._stop = Event()
        self._ready = Condition()
        self._pending = self._result = self._error = None
        self._timestamp = time.monotonic()
        self._capture = Thread(target=self._grab, name="webcam", daemon=True)
        self._inference = Thread(target=self._detect, name="mediapipe", daemon=True)
        self._capture.start()
        self._inference.start()

    def _fail(self, error):
        with self._ready:
            self._error = error
            self._stop.set()
            self._ready.notify_all()

    def _grab(self):
        try:
            while not self._stop.is_set():
                ok, frame = self.cap.read()
                if not ok or frame is None or not frame.size:
                    frame = None
                with self._ready:
                    self._pending = time.monotonic(), frame
                    self._ready.notify()
                if frame is None:
                    self._stop.wait(1 / 30)
        except (cv2.error, OSError, RuntimeError, ValueError) as error:
            self._fail(error)
        finally:
            self.cap.release()

    def _detect(self):
        try:
            while True:
                with self._ready:
                    self._ready.wait_for(
                        lambda: self._pending is not None or self._stop.is_set()
                    )
                    if self._stop.is_set():
                        return
                    timestamp, frame = self._pending
                    self._pending = None
                result = (None, {}) if frame is None else self.detector.detect(frame)
                with self._ready:
                    self._timestamp, self._result = timestamp, result
        except (cv2.error, OSError, RuntimeError, ValueError) as error:
            self._fail(error)
        finally:
            self.detector.close()

    def read(self):
        with self._ready:
            if self._error is not None:
                raise RuntimeError("Không đọc được tư thế webcam.") from self._error
            result, self._result = self._result, None
            if time.monotonic() - self._timestamp > self.MAX_AGE:
                return None, {}
            return result

    def close(self):
        with self._ready:
            self._stop.set()
            self._ready.notify_all()
        # Mỗi luồng tự đóng tài nguyên của nó, kể cả khi driver bị kẹt trong read().
        self._capture.join(timeout=0.25)
        self._inference.join(timeout=0.25)
