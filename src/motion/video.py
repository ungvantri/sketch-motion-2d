"""Phát tư thế từ một tệp video cục bộ theo đồng hồ sân khấu."""

import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2

from src.motion.pose_mapping import TrackedPose
from src.motion.webcam_tracking import PoseDetector
from src.paths import WEBCAM_MODEL

VIDEO_EXTENSIONS = (".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm")


class VideoSource(TrackedPose):
    """Đọc lần lượt, chuẩn bị trước một khung. Không giữ cả video trong RAM."""

    name = "video"

    def __init__(self, app, path, fps=30):
        super().__init__(app)
        self.path = Path(path)
        if self.path.suffix.lower() not in VIDEO_EXTENSIONS or not self.path.is_file():
            raise ValueError("Hãy chọn tệp video MP4, MOV, M4V, AVI, MKV hoặc WebM.")
        self.cap = cv2.VideoCapture(str(self.path), cv2.CAP_FFMPEG)
        try:
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            count = self.cap.get(cv2.CAP_PROP_FRAME_COUNT)
            ok, frame = self.cap.read()
            if not ok or frame is None or not frame.size:
                raise ValueError("Không đọc được video. Hãy thử tệp MP4 H.264.")
            if not math.isfinite(count) or count < 1 or not 0 < self.fps <= 1000:
                raise ValueError(
                    "Video thiếu thời lượng hoặc tốc độ khung hình hợp lệ."
                )
            self.duration = count / self.fps
            self.stage_fps = fps
            self.frames = max(1, round(self.duration * fps))
            self.detector = PoseDetector(WEBCAM_MODEL)
        except Exception:
            self.cap.release()
            raise
        self._worker = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="video-pose"
        )
        self._first = frame
        self._decoded = -1
        self._pending = None
        self._index = -1
        self._start_ms = 0
        self.position = 0.0
        self._hip_v = None

    def _read(self, index):
        """Đọc đúng khung nguồn. Dùng thời gian clip kể cả khi máy dựng chậm."""
        if self._first is not None and index == 0:
            frame = self._first
        else:
            if index <= self._decoded or self._first is not None:
                if not self.cap.set(cv2.CAP_PROP_POS_FRAMES, index):
                    raise ValueError("Không thể tua lại video.")
            else:
                for _ in range(self._decoded + 1, index):
                    if not self.cap.grab():
                        raise ValueError("Video kết thúc sớm hoặc có khung bị hỏng.")
            ok, frame = self.cap.read()
            if not ok or frame is None:
                raise ValueError("Không đọc được khung hình trong video.")
        self._first = None
        self._decoded = index
        h, w = frame.shape[:2]
        if max(w, h) > 720:
            scale = 720 / max(w, h)
            frame = cv2.resize(
                frame,
                (max(1, round(w * scale)), max(1, round(h * scale))),
                interpolation=cv2.INTER_AREA,
            )
        stamp = self._start_ms + round(index * 1000 / self.fps)
        return self.detector.detect(frame, mirror=False, timestamp_ms=stamp)

    def _input_index(self, step):
        return int(step * self.fps / self.stage_fps + 1e-8)

    def restart(self, app):
        if self._pending is not None:
            self._pending.result()
            self._pending = None
        self._start_ms = self.detector.t_ms + 1000
        self._hip_v = None
        self._index = -1
        self.reset_pose(app)

    def get(self, app, t, mouse, keys):
        step = round(t * self.stage_fps) % self.frames
        index = self._input_index(step)
        self.position = step / self.stage_fps
        if index == self._index:
            return self.pose
        if index < self._index or (self._pending is not None and self._next != index):
            self.restart(app)
        if self._pending is None:
            self._pending = self._worker.submit(self._read, index)
        frame, landmarks = self._pending.result()
        self._pending = None
        self._index = index
        # Khi clip có FPS thấp, nhiều khung sân khấu dùng chung một kết quả.
        next_step = max(
            step + 1, math.ceil((index + 1) * self.stage_fps / self.fps - 1e-8)
        )
        if next_step < self.frames:
            self._next = self._input_index(next_step)
            self._pending = self._worker.submit(self._read, self._next)
        return self.update_pose(app, frame, landmarks)

    def track_root(self, app, points):
        x, y = super().track_root(app, points)
        if not self.hips_visible:
            return x, y
        v = (points["hip_l"][1] + points["hip_r"][1]) / 2
        if self._hip_v is None:
            self._hip_v = v
        # Giữ chuyển động bật nhảy, chừa lề trên đầu và dưới bàn chân.
        lift = (self._hip_v - v) * app.H
        top = app.root0[1] - (app.skel.rest["hip"][1] - app.skel.rest["head_top"][1])
        return x, app.root0[1] - min(max(0, top - 24), max(-16, lift))

    def close(self):
        self._worker.shutdown(wait=True, cancel_futures=True)
        self.cap.release()
        self.detector.close()
