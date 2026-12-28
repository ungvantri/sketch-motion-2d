"""Tạo và lưu bộ ảnh đầu 2D. Ứng dụng chính không nạp PyTorch."""

import hashlib
import os
import secrets
import subprocess
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from time import monotonic

import cv2
import numpy as np

from src.character.image_io import load_image, save_image
from src.paths import MODEL_DIR, OUTPUTS, PROJECT_ROOT
from src.rendering.views import ANGLES

CACHE = OUTPUTS / "views"
PYTHON = (
    PROJECT_ROOT
    / ".venv-views"
    / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
)
SIDES = tuple(a for a in ANGLES if a)


def head_input(head):
    if head is None or min(head.shape[:2]) < 12:
        raise ValueError("Vùng đầu quá nhỏ. Hãy kiểm tra lại khớp cổ và đỉnh đầu.")
    h, w = head.shape[:2]
    # Để thêm khoảng trắng cho tóc và tai của đầu vẽ có mảng màu phẳng.
    # Mẫu ảnh chụp giữ nguyên tỉ lệ đầu vào của mô hình.
    color = head[..., :3]
    detail = cv2.absdiff(color, cv2.blur(color, (3, 3))).max(axis=2)
    inside = head[..., 3] > 127
    flat = inside.any() and (detail[inside] < 2).mean() > 0.35
    n = round(max(h, w) / (0.76 if flat else 0.8))
    x, y = (n - w) // 2, (n - h) // 2
    image = np.zeros((n, n, 4), np.uint8)
    image[y : y + h, x : x + w] = head
    image[image[..., 3] == 0] = 0
    return image


def extract_head(bgr):
    """Bỏ nền trắng nối với mép ảnh, giữ lại các vùng trắng bên trong nét vẽ."""
    if bgr.shape != (256, 256, 3):
        raise ValueError("Ảnh góc nghiêng sai kích thước.")
    mask = (bgr.min(axis=2) < 221).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    outside = np.pad(mask, 1)
    cv2.floodFill(outside, None, (0, 0), 2)
    filled = (outside[1:-1, 1:-1] != 2).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(filled)
    if count < 2:
        raise ValueError("Ảnh góc nghiêng bị trống. Hãy thử tạo lại.")
    largest = 1 + stats[1:, cv2.CC_STAT_AREA].argmax()
    x, y, w, h, area = stats[largest]
    if area < 5500 or w < h * 0.46 or min(x, y, 256 - x - w, 256 - y - h) < 1:
        raise ValueError("Góc quay bị bẹt hoặc mất nét. Hãy thử tạo lại.")
    alpha = cv2.GaussianBlur((labels == largest).astype(np.uint8) * 255, (3, 3), 0.6)
    result = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    result[..., 3] = alpha
    return result[y : y + h, x : x + w].copy()


def cache_path(head):
    key = hashlib.sha256(f"stable-zero123-views-v1:{head.shape}".encode())
    key.update(head.tobytes())
    return CACHE / (key.hexdigest() + ".npz")


def load_views(head):
    if head is None:
        return {}
    try:
        with np.load(cache_path(head), allow_pickle=False) as data:
            views = {angle: data[str(angle)] for angle in SIDES}
        if all(
            a.ndim == 3
            and a.shape[2] == 4
            and a.dtype == np.uint8
            and 0 < min(a.shape[:2]) <= max(a.shape[:2]) <= 256
            for a in views.values()
        ):
            return views
    except (OSError, KeyError, ValueError, EOFError, zipfile.BadZipFile):
        pass
    return {}


def save_views(head, folder, angles=SIDES, *, cancelled=None):
    # Khi tạo lại một góc, đọc các góc còn lại ngay trước lúc ghi.
    views = load_views(head) if len(angles) < len(SIDES) else {}
    source_color = cv2.mean(head, mask=cv2.compare(head[..., 3], 127, cv2.CMP_GT))[:3]
    for angle in angles:
        view = extract_head(load_image(folder / f"{angle}.png"))
        # Đôi khi mô hình lặp cả mảng tóc, biến đầu tròn thành một dải dài.
        # Dừng trước khi thay bộ ảnh đang dùng.
        ratio = (view.shape[1] / view.shape[0]) / (head.shape[1] / head.shape[0])
        if not 0.60 <= ratio <= 1.55:
            raise ValueError(f"Góc {angle}° bị kéo méo. Hãy thử tạo lại.")
        color = cv2.mean(view, mask=cv2.compare(view[..., 3], 127, cv2.CMP_GT))[:3]
        if np.abs(np.subtract(color, source_color)).mean() > 76:
            raise ValueError(
                "Màu ảnh vừa tạo khác quá nhiều so với ảnh gốc. Hãy thử tạo lại."
            )
        views[angle] = view
    if set(views) != set(SIDES):
        raise ValueError("Thiếu bộ ảnh gốc. Hãy chọn Chính diện và tạo lại cả bốn góc.")
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=CACHE, delete=False) as temp:
        path = Path(temp.name)
    try:
        with path.open("wb") as dest:
            np.savez_compressed(dest, **{str(k): v for k, v in views.items()})
        if cancelled is not None and cancelled.is_set():
            return None
        path.replace(cache_path(head))
    finally:
        path.unlink(missing_ok=True)
    return views


class ViewJob:
    """Đọc tiến độ ở luồng phụ. Chỉ luồng giao diện thay đổi nhân vật."""

    def __init__(self, head, *, retry=False, angle=0):
        image = head_input(head)
        if not PYTHON.is_file() or not (MODEL_DIR / "stable-zero123" / "unet").is_dir():
            raise ValueError("Thiếu môi trường hoặc mô hình góc nhìn. Chạy lại CaiDatVaChay.bat.")
        self.progress = 0
        self.started = monotonic()
        self.phase = "Đang tải mô hình"
        self.angles = (angle,) if angle else SIDES
        self.cancelled = Event()
        self.folder = None
        self.pool = ThreadPoolExecutor(max_workers=1)
        # Giữ cùng hạt giống ở lần đầu để so sánh được khi sửa đường cắt.
        seed = 2026 if np.any((head[..., 3] > 0) & (head[..., 3] < 255)) else 42
        self.future = self.pool.submit(
            self._run, head, image, secrets.randbits(31) if retry else seed
        )

    def _run(self, head, image, seed):
        CACHE.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            self.folder = folder = Path(tmp)
            source = folder / "input.png"
            save_image(source, image)
            if self.cancelled.is_set():
                return None
            command = [
                str(PYTHON),
                "-B",
                "-m",
                "tools.generate_views",
                str(source),
                tmp,
                "--angles",
                *map(str, self.angles),
                "--seed",
                str(seed),
            ]
            with subprocess.Popen(
                command,
                cwd=PROJECT_ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                env={**os.environ, "PYTHONUTF8": "1"},
                encoding="utf-8",
                errors="replace",
            ) as child:
                for line in child.stdout:
                    if line.startswith("PHASE "):
                        self.phase = line[6:].strip()
                        self.progress = 0
                    elif line.startswith("STEP "):
                        _, done, total = line.split()
                        self.progress = 100 * int(done) // int(total)
                    else:
                        print(line.rstrip())
            if self.cancelled.is_set():
                return None
            if child.returncode:
                raise RuntimeError(
                    "Không tạo được góc nhìn. Kiểm tra bộ nhớ và cài đặt mô hình."
                )
            return save_views(head, folder, self.angles, cancelled=self.cancelled)

    def close(self):
        if not self.future.done():
            self.cancelled.set()
            if self.folder:
                try:
                    (self.folder / "cancel").touch()
                except FileNotFoundError:
                    pass
        self.pool.shutdown(wait=False)
