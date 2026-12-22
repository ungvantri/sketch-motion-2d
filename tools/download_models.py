"""Tải mô hình công khai về assets/models. Không tải ảnh hay gửi dữ liệu người dùng."""

import hashlib
import io
import urllib.request
import zipfile

from src.model_files import SHA256
from src.paths import MODEL_DIR, RTMPOSE_MODEL, SUBJECT_MODEL, WEBCAM_MODEL

WEBCAM_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
)
POSE_URL = (
    "https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/"
    "rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.zip"
)
MODELS = {
    SUBJECT_MODEL.name: (
        "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx",
        SHA256[SUBJECT_MODEL.name],
    ),
    RTMPOSE_MODEL.name: (POSE_URL, SHA256[RTMPOSE_MODEL.name]),
    WEBCAM_MODEL.name: (WEBCAM_URL, SHA256[WEBCAM_MODEL.name]),
}


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in MODELS.items():
        path = MODEL_DIR / name
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == expected:
            print("Đã có", name)
            continue
        with urllib.request.urlopen(url, timeout=90) as stream:
            data = stream.read()
        if url.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                data = archive.read(next(k for k in archive.namelist() if k.endswith("/end2end.onnx")))
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Tải không hoàn chỉnh hoặc sai phiên bản {name}.")
        temp = path.with_suffix(".part")
        temp.write_bytes(data)
        temp.replace(path)
        print("Đã tải", path)


if __name__ == "__main__":
    main()
