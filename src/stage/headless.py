"""Phát chuyển động và lưu khung hình mà không khởi tạo PyGame."""

from pathlib import Path

from src.character.image_io import save_image


def run_headless(app, source, frames, fps=30, save_every=0, save_dir=None):
    """Chạy không cửa sổ (không cần PyGame) để kiểm thử hoặc chụp ảnh minh họa."""
    saved = []
    if frames <= 0 or fps <= 0:
        raise ValueError("Số khung hình và tốc độ phát phải dương.")
    for i in range(frames):
        angles, root, valid = source.get(app, i / fps, None, {})
        frame, text = app.step(angles, root, valid)
        if save_every and save_dir and i % save_every == 0:
            path = Path(save_dir) / f"{app.mode}_{i:04d}.png"
            save_image(path, frame)
            saved.append(str(path))
    return text, saved
