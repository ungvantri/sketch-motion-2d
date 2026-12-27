"""Dựng lại thân nhân vật bằng bộ sinh FOMM và trường chuyển động từ 15 khớp."""

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from time import monotonic

import cv2
import numpy as np

from src.character.view_generation import PYTHON
from src.paths import MODEL_DIR, PROJECT_ROOT

WEIGHTS = MODEL_DIR / "fomm-taichi-2d.safetensors"
SIZE, GRID = 256, 64


def available():
    return WEIGHTS.is_file() and PYTHON.is_file()


class BodyMotion:
    """Một tiến trình cho một nhân vật. Không gửi ảnh hay mở cổng mạng."""

    def __init__(self, drawing, mask, rest):
        self.rest = rest
        x, y, w, h = cv2.boundingRect(mask)
        self.side = max(64, round(1.18 * max(w, h)))
        self.origin = np.array([x + (w - self.side) / 2, y + (h - self.side) / 2])
        source = drawing[..., :3].copy()
        source[mask < 128] = 240
        initial = self._crop(source, self.origin)
        self._closed = False
        self.failed = False
        self.last_input = self.last_output = None
        self.proc = subprocess.Popen(
            [str(PYTHON), "-B", "-m", "tools.body_model"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            cwd=PROJECT_ROOT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="body-motion")
        self.deadline = monotonic() + 45
        self.starting = self.pool.submit(self._exchange, initial.tobytes(), 2)

    def _crop(self, image, origin):
        scale = self.side / SIZE
        matrix = np.array(
            [
                [scale, 0, origin[0] + (scale - 1) / 2],
                [0, scale, origin[1] + (scale - 1) / 2],
            ]
        )
        return cv2.warpAffine(
            image,
            matrix,
            (SIZE, SIZE),
            flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
            borderValue=(240, 240, 240),
        )

    def _exchange(self, data, size):
        self.proc.stdin.write(data)
        self.proc.stdin.flush()
        result = self.proc.stdout.read(size)
        if len(result) != size:
            raise OSError("Tiến trình làm mượt đã dừng.")
        return result

    def ready(self, wait=False):
        if self._closed or self.failed:
            return False
        if not wait and not self.starting.done() and monotonic() < self.deadline:
            return False
        try:
            remaining = max(0, self.deadline - monotonic())
            if (
                self.starting.result(timeout=remaining) == b"OK"
                and self.proc.poll() is None
            ):
                return True
        except (OSError, ValueError, TimeoutError):
            pass
        self.failed = True
        self.close()
        return False

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self.proc.poll() is None:
            self.proc.terminate()
            self.proc.wait()
        self.pool.shutdown(wait=True, cancel_futures=True)
        for stream in (self.proc.stdin, self.proc.stdout):
            if not stream.closed:
                stream.close()

    def begin(self, joints, size, deltas):
        # Khung tham chiếu theo hông. Không đổi tỉ lệ khi nhân vật giơ tay.
        self.top = np.rint(self.origin + joints["hip"] - self.rest["hip"]).astype(int)
        self.labels = np.zeros(size, np.uint8)
        self.maps = [np.zeros((2, 3), np.float32)]
        self.deltas = deltas
        self.rotation = [0.0]
        self.head = 0

    def layer(self, bone, anchor, matrix, opacity, ys, xs):
        # Ma trận ngược đưa mỗi điểm về hệ tọa độ của ảnh gốc. Thứ tự ghi
        # theo đúng lớp nhìn thấy, kể cả khi tay bắt chéo ngực.
        inv = cv2.invertAffineTransform(matrix)
        inv[:, 2] += self.rest[bone["start"]] - anchor - self.origin
        if bone["name"] == "head":
            self.head = len(self.maps)
        self.labels[ys, xs][opacity >= 128] = len(self.maps)
        self.maps.append(inv.astype(np.float32))
        self.rotation.append(self.deltas[bone["name"]])

    def _grid(self):
        axis = (np.arange(GRID, dtype=np.float32) + 0.5) * (self.side / GRID) - 0.5
        x, y = np.meshgrid(axis + float(self.top[0]), axis + float(self.top[1]))
        tag = cv2.remap(self.labels, x, y, cv2.INTER_NEAREST)
        matrix = np.asarray(self.maps)[tag]
        uv = (
            matrix[..., 0] * x[..., None]
            + matrix[..., 1] * y[..., None]
            + matrix[..., 2]
        )
        grid = np.empty((GRID, GRID, 3), np.float32)
        grid[..., :2] = (uv + 0.5) * (2.0 / self.side) - 1
        grid[..., 2] = (tag != 0) & (tag != self.head)
        return grid

    def _joins(self, region, alpha, joints, origin):
        # Tìm đường tiếp giáp giữa hai lớp đang xoay khác nhau. Vùng ảnh
        # nguyên vẹn (chữ trên áo, số áo...) không cần qua bộ sinh 256 px.
        labels = self.labels[region]
        lo, hi = cv2.erode(labels, None), cv2.dilate(labels, None)
        angles = np.asarray(self.rotation, np.float32)
        diff = np.abs((angles[:, None] - angles + 180) % 360 - 180)
        weight = np.minimum(1, diff / 20)
        weight[0] = weight[:, 0] = 0
        weight[self.head] = weight[:, self.head] = 0
        # Mỗi ảnh có tối đa 10 lớp. Tra hai chỉ số lớp cùng lúc với LUT.
        lookup = np.zeros((16, 16), np.float32)
        lookup[: len(angles), : len(angles)] = weight
        seam = cv2.LUT(lo * 16 + hi, lookup.ravel())
        visible = ((alpha[region] > 240) & (labels != self.head)).astype(np.uint8)
        for side in "lr":
            for joint in ("wrist", "ankle"):
                point = np.rint(np.subtract(joints[f"{joint}_{side}"], origin)).astype(
                    int
                )
                cv2.circle(
                    visible, tuple(point), max(4, round(self.side * 0.05)), 0, -1
                )
        visible = cv2.erode(visible, None)
        band = cv2.dilate(seam, np.ones((5, 5), np.uint8))
        soft = cv2.GaussianBlur(band * visible, (13, 13), 2.1)
        return soft * visible

    def apply(self, frame, alpha, joints):
        left, top = self.top
        x, y = max(0, left), max(0, top)
        right = min(frame.shape[1], left + self.side)
        bottom = min(frame.shape[0], top + self.side)
        if right <= x or bottom <= y:
            return
        region = np.s_[y:bottom, x:right]
        # Chỉ trao đổi một khung 256² và một lưới 64². Dùng lại kết quả
        # khi giữ nguyên tư thế hoặc đổi nền trong lúc tạm dừng.
        guide = self._crop(frame, self.top)
        guide[self._crop(alpha, self.top) < 192] = 240
        data = guide.tobytes() + self._grid().tobytes()
        pending = None
        if data != self.last_input:
            pending = self.pool.submit(self._exchange, data, SIZE * SIZE * 3)
        # Tính dải cần thay trên CPU trong lúc GPU đang dựng hình.
        joins = self._joins(region, alpha, joints, (x, y))
        points = cv2.findNonZero(cv2.compare(joins, 0.01, cv2.CMP_GT))
        if pending is not None:
            try:
                result = pending.result(timeout=5)
            except (OSError, ValueError, TimeoutError):
                self.failed = True
                self.close()
                return
            self.last_input = data
            self.last_output = np.frombuffer(result, np.uint8).reshape(SIZE, SIZE, 3)

        if points is None:
            return
        body = frame[region]
        generated = cv2.resize(
            self.last_output, (self.side, self.side), interpolation=cv2.INTER_CUBIC
        )
        generated = generated[y - top : bottom - top, x - left : right - left]
        # Giữ đường bao và chi tiết nhỏ của ảnh nguồn. Khi mô hình đoán
        # khác hẳn màu áo hoặc vị trí bàn tay, ưu tiên ảnh dẫn đã căn khớp.
        xx, yy = points.reshape(-1, 2).T
        base = body[yy, xx].astype(np.float32)
        residual = generated[yy, xx] - base
        error = np.abs(residual).max(axis=1)
        confidence = np.clip((78 - error) / 48, 0, 1)
        mix = (joins[yy, xx] * confidence)[:, None]
        body[yy, xx] = np.rint(base + residual * mix)
