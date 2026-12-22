"""Trọng số phát hành cho SketchMotion, dùng chung khi tải và khi suy luận."""

import hashlib
from pathlib import Path

from src.paths import RTMPOSE_MODEL, SUBJECT_MODEL, WEBCAM_MODEL

SHA256 = {
    SUBJECT_MODEL.name: "309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8",
    RTMPOSE_MODEL.name: "5c0a4bf67953e6d2ac43ce15e77dc9d5d354ae18430a47d2c5963a7bc5683e3c",
    WEBCAM_MODEL.name: "59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a",
}


def read_model(path, expected_name):
    """Đọc đúng các byte đã kiểm tra, kể cả từ đường dẫn có dấu."""
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256[expected_name]:
        raise ValueError(f"Sai trọng số {expected_name}. Chạy python -m tools.download_models")
    return data
