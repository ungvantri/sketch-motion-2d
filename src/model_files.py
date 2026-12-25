"""Trọng số phát hành cho SketchMotion, dùng chung khi tải và khi suy luận."""

import hashlib
from pathlib import Path

from src.paths import (
    CLOTHING_MODEL,
    DETAIL_MODEL,
    PART_MODEL,
    RTMPOSE_MODEL,
    SKIN_MODEL,
    SUBJECT_MODEL,
    WEBCAM_MODEL,
)

SHA256 = {
    CLOTHING_MODEL.name: "871c9e209dc67d6be61c73dcc79cb49e638fcf5bbc35a19b4c7429eba0bfc046",
    SKIN_MODEL.name: "c6748b1253a99067ef71f7e26ca71096cd449baefa8f101900ea23016507e0e0",
    PART_MODEL.name: "f0505cb32b6f9a1528214b9be0d4a013baf28b61b00ef24a675e0638eaf7afef",
    DETAIL_MODEL.name: "a97176abb6fe55525b11113bf5bead5a9b5866b2c0d4ac058186cabb86cadfff",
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
