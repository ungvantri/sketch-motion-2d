"""Đường dẫn dùng chung. Chạy python -m src.paths để tạo thư mục cục bộ."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT_ROOT / "assets"
SAMPLES = ASSETS / "samples"
DRAWINGS = SAMPLES / "drawings"
EXPECTED = SAMPLES / "expected"
CHARACTERS = ASSETS / "characters"
MOTIONS = ASSETS / "motions"
BACKGROUNDS = ASSETS / "backgrounds"
UI = ASSETS / "ui"
GAME_ASSETS = ASSETS / "games"
GAME_SPRITES = {
    "mole": GAME_ASSETS / "whack_a_mole" / "mole.png",
    "box": GAME_ASSETS / "obstacle_course" / "box.png",
    "hit": GAME_ASSETS / "obstacle_course" / "hit.png",
}
MOCHI_IMAGE = CHARACTERS / "mochi.png"
MOCHI_LAYERS = CHARACTERS / "mochi_layers.png"

MODEL_DIR = ASSETS / "models"
RTMPOSE_MODEL = MODEL_DIR / "rtmpose-m.onnx"
SUBJECT_MODEL = MODEL_DIR / "u2netp.onnx"
DETAIL_MODEL = MODEL_DIR / "birefnet-lite-1024.onnx"
PART_MODEL = MODEL_DIR / "bodypix-parts.onnx"
CLOTHING_MODEL = MODEL_DIR / "schp-lip-20-int8.onnx"
SKIN_MODEL = MODEL_DIR / "selfie-multiclass.tflite"
WEBCAM_MODEL = MODEL_DIR / "pose_landmarker_lite.task"
EXPERIMENTS = PROJECT_ROOT / "docs" / "experiments"

PRIVATE = ASSETS / "private"
PACKAGED = getattr(sys, "frozen", False)
OUTPUTS = (Path(sys.executable).parent if PACKAGED else PROJECT_ROOT) / "outputs"
SAVED_CHARACTERS = OUTPUTS / "characters"
PREVIEWS = OUTPUTS / "previews"
VIDEOS = OUTPUTS / "videos"


def prepare_local_dirs() -> None:
    """Tạo các thư mục Git bỏ qua và giữ nguyên dữ liệu đã có."""
    if not PACKAGED:
        PRIVATE.mkdir(parents=True, exist_ok=True)
    PREVIEWS.mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    prepare_local_dirs()
    print("Đã chuẩn bị assets/private/ và outputs/ cho SketchMotion.")
