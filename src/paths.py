"""Tài nguyên dùng chung và đường dẫn được tạo khi lưu kết quả."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT_ROOT / "assets"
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
MOCHI_VIEWS = CHARACTERS / "mochi_views.png"

MODEL_DIR = ASSETS / "models"
RTMPOSE_MODEL = MODEL_DIR / "rtmpose-m.onnx"
SUBJECT_MODEL = MODEL_DIR / "u2netp.onnx"
DETAIL_MODEL = MODEL_DIR / "birefnet-lite-1024.onnx"
PART_MODEL = MODEL_DIR / "bodypix-parts.onnx"
CLOTHING_MODEL = MODEL_DIR / "schp-lip-20-int8.onnx"
SKIN_MODEL = MODEL_DIR / "selfie-multiclass.tflite"
WEBCAM_MODEL = MODEL_DIR / "pose_landmarker_lite.task"

PACKAGED = getattr(sys, "frozen", False)
OUTPUTS = (Path(sys.executable).parent if PACKAGED else PROJECT_ROOT) / "outputs"
SAVED_CHARACTERS = OUTPUTS / "characters"
PREVIEWS = OUTPUTS / "previews"
VIDEOS = OUTPUTS / "videos"
