"""Phát chuyển động và lưu khung hình mà không khởi tạo PyGame."""

from pathlib import Path

from src.character.image_io import save_image
from src.stage.recording import Recorder


def run_headless(app, source, frames, fps=30, save_every=0, save_dir=None, video=None):
    """Chạy không cửa sổ (không cần PyGame) để kiểm thử hoặc chụp ảnh minh họa."""
    saved = []
    if frames <= 0 or fps <= 0:
        raise ValueError("Số khung hình và tốc độ phát phải dương.")
    recorder = Recorder((app.W, app.H), fps)
    if video:
        recorder.start(video)
    try:
        for i in range(frames):
            angles, root, valid = source.get(app, i / fps, None, {})
            frame, text = app.step(
                angles,
                root,
                valid,
                hips_visible=getattr(source, "hips_visible", True),
                hands_visible=getattr(source, "hands_visible", True),
            )
            if getattr(app, "body", None) is not None and app.body.failed:
                raise ValueError("Tiến trình làm mượt đã dừng. Hãy kiểm tra bộ nhớ và thử lại.")
            recorder.write(frame)
            if save_every and save_dir and i % save_every == 0:
                path = Path(save_dir) / f"{app.mode}_{i:04d}.png"
                save_image(path, frame)
                saved.append(str(path))
    except Exception:
        recorder.stop(discard=True)
        raise
    if recorder.active:
        saved.append(str(recorder.stop()))
    return text, saved
