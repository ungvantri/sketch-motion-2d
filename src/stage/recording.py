"""Ghi từng khung BGR của sân khấu thành MP4 H.264, không thu màn hình hay mic."""

import subprocess
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from src.paths import VIDEOS


class Recorder:
    def __init__(self, size, fps):
        self.size, self.fps = size, fps
        self.process = None
        self.frames = 0
        self.path = None

    @property
    def active(self):
        return self.process is not None

    def start(self, target=None):
        if self.active:
            raise RuntimeError("Đang quay video.")
        try:
            from imageio_ffmpeg import get_ffmpeg_exe

            executable = get_ffmpeg_exe()
        except (ImportError, RuntimeError) as error:
            raise OSError("Thiếu FFmpeg. Cài lại các gói trong requirements.txt.") from error
        path = (
            Path(target) if target else VIDEOS / datetime.now().strftime("SketchMotion-%Y%m%d-%H%M%S-%f.mp4")
        )
        if path.suffix.lower() != ".mp4":
            raise ValueError("Tên video phải có đuôi .mp4.")
        if path.exists():
            raise FileExistsError("Video đã tồn tại. Hãy chọn tên khác.")
        path.parent.mkdir(exist_ok=True, parents=True)
        with NamedTemporaryFile(dir=path.parent, prefix=".quay-", suffix=".tmp", delete=False) as temp:
            self.temp = Path(temp.name)
        width, height = self.size
        # Truyền từng khung để bộ nhớ không tăng theo thời lượng quay.
        command = [
            executable,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr24",
            "-s",
            f"{width}x{height}",
            "-framerate",
            str(self.fps),
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-f",
            "mp4",
            str(self.temp),
        ]
        try:
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except OSError:
            self.temp.unlink(missing_ok=True)
            raise
        self.frames, self.path = 0, path

    def write(self, frame):
        if not self.active:
            return
        if frame.dtype != np.uint8 or frame.shape != (*self.size[::-1], 3):
            self.stop(discard=True)
            raise ValueError("Khung video sai kích thước hoặc định dạng màu.")
        try:
            self.process.stdin.write(np.ascontiguousarray(frame).data)
        except OSError as error:
            self.stop(discard=True)
            raise OSError("Không ghi được video. Kiểm tra dung lượng ổ đĩa.") from error
        self.frames += 1

    def stop(self, *, discard=False):
        """Đóng bộ mã hóa trước khi công bố video. Bỏ tệp tạm nếu chưa có khung."""
        if not self.active:
            return None
        process, self.process = self.process, None
        try:
            try:
                process.stdin.close()
            except OSError:
                if not discard:
                    raise
            try:
                code = process.wait(timeout=30)
            except subprocess.TimeoutExpired as error:
                raise OSError("Bộ mã hóa video không phản hồi.") from error
            if discard or not self.frames:
                return None
            if code or not self.temp.stat().st_size:
                raise OSError("Không xuất được MP4. Kiểm tra FFmpeg và ổ đĩa.")
            if self.path.exists():
                raise FileExistsError("Đã có tệp cùng tên.")
            return self.temp.rename(self.path)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            self.temp.unlink(missing_ok=True)
