"""Đường dẫn dùng chung. Chạy python -m src.paths để tạo thư mục cục bộ."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT_ROOT / "assets"
SAMPLES = ASSETS / "samples"
DRAWINGS = SAMPLES / "drawings"
CHARACTERS = SAMPLES / "characters"
MOTIONS = SAMPLES / "motions"
BACKGROUNDS = ASSETS / "backgrounds"
GAME_ASSETS = ASSETS / "games"

PRIVATE = ASSETS / "private"
OUTPUTS = PROJECT_ROOT / "outputs"
MASKS = OUTPUTS / "masks"
FRAMES = OUTPUTS / "frames"
PREVIEWS = OUTPUTS / "previews"


def prepare_local_dirs() -> None:
    """Tạo các thư mục Git bỏ qua và giữ nguyên dữ liệu đã có."""
    for directory in (PRIVATE, MASKS, FRAMES, PREVIEWS):
        directory.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    prepare_local_dirs()
    print("Đã chuẩn bị assets/private/ và outputs/ cho SketchMotion.")
