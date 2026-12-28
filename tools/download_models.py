"""Tải mô hình công khai về assets/models. Không tải ảnh hay gửi dữ liệu người dùng."""

import hashlib
import io
import sys
import urllib.request
import zipfile

from tools.model_download import download, retry, valid
from src.model_files import SHA256
from src.paths import (
    CLOTHING_MODEL,
    DETAIL_MODEL,
    MODEL_DIR,
    PART_MODEL,
    RTMPOSE_MODEL,
    SKIN_MODEL,
    SUBJECT_MODEL,
    WEBCAM_MODEL,
)

WEBCAM_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
)
POSE_URL = (
    "https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/"
    "rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.zip"
)
MODELS = {
    CLOTHING_MODEL.name: (
        (
            "https://huggingface.co/pirocheto/schp-lip-20/resolve/"
            "7c0028fe34dcd8bd534ffa291a9086cdc856e4a9/onnx/schp-lip-20-int8-static.onnx"
        ),
        SHA256[CLOTHING_MODEL.name],
    ),
    PART_MODEL.name: (None, SHA256[PART_MODEL.name]),
    SKIN_MODEL.name: (
        (
            "https://storage.googleapis.com/mediapipe-models/image_segmenter/"
            "selfie_multiclass_256x256/float32/1/selfie_multiclass_256x256.tflite"
        ),
        SHA256[SKIN_MODEL.name],
    ),
    DETAIL_MODEL.name: (
        (
            "https://huggingface.co/AssetFurnace/birefnet-lite-onnx/resolve/"
            "7d8f1d2b2bb8ece3c6feeefc1a10682fd5de53b0/birefnet-lite-1024.onnx"
        ),
        SHA256[DETAIL_MODEL.name],
    ),
    SUBJECT_MODEL.name: (
        "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx",
        SHA256[SUBJECT_MODEL.name],
    ),
    RTMPOSE_MODEL.name: (POSE_URL, SHA256[RTMPOSE_MODEL.name]),
    WEBCAM_MODEL.name: (WEBCAM_URL, SHA256[WEBCAM_MODEL.name]),
}


def converted_model(url, expected):
    if url is None:
        from tools.bodypix import download_parts

        data = download_parts()
    else:
        with urllib.request.urlopen(url, timeout=90) as stream:
            packed = stream.read()
        try:
            with zipfile.ZipFile(io.BytesIO(packed)) as archive:
                data = archive.read(next(k for k in archive.namelist() if k.endswith("/end2end.onnx")))
        except (zipfile.BadZipFile, StopIteration) as exc:
            raise ValueError("Tệp RTMPose-M không đầy đủ") from exc
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("SHA-256 không khớp sau chuyển đổi")
    return data


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in MODELS.items():
        path = MODEL_DIR / name
        if url and not url.endswith(".zip"):
            download(url, path, expected)
        elif valid(path, expected):
            print("Đã có", name)
        else:
            print("Đang tải và chuyển đổi", name, flush=True)
            data = retry(name, lambda: converted_model(url, expected))
            temp = path.with_suffix(".part")
            temp.write_bytes(data)
            temp.replace(path)
            print("Đã tải", path)


if __name__ == "__main__":
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
