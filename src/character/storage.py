"""Lưu nhân vật trong một tệp JSON có ảnh PNG nhúng, không ghi lại camera."""

import base64
import json
import math
import struct
from datetime import datetime
from numbers import Real
from pathlib import Path
from tempfile import NamedTemporaryFile

import cv2
import numpy as np

from src.character.mochi import mochi
from src.character.preparation import WORK_SIZE
from src.character.project import Project, prepare_drawing
from src.paths import SAVED_CHARACTERS
from src.rendering.scenery import SCENES, STAGE_SIZE, CustomBackground
from src.rigging.body_parts import PART_NAMES
from src.rigging.image_pose import JointEstimate
from src.rigging.skeleton import BONE_TABLE

EXTENSION = ".sketchmotion"
JOINT_NAMES = {name for _, start, end, *_ in BONE_TABLE for name in (start, end)}
MAX_BYTES = 128 * 1024 * 1024
MAX_PIXELS = 50_000_000


def _encode(image):
    if image.shape[0] * image.shape[1] > MAX_PIXELS:
        raise ValueError("Ảnh gốc quá lớn để lưu nhân vật.")
    ok, png = cv2.imencode(".png", image)
    if not ok:
        raise ValueError("Không thể lưu ảnh nhân vật.")
    return base64.b64encode(png).decode("ascii")


def _decode(text, *, mask=False, parts=False, size=None):
    raw = base64.b64decode(text, validate=True)
    if len(raw) < 24 or not raw.startswith(bytes.fromhex("89504e470d0a1a0a0000000d49484452")):
        raise ValueError("Dữ liệu ảnh không hợp lệ.")
    w, h = struct.unpack(">II", raw[16:24])
    if not 0 < w * h <= MAX_PIXELS or (size and (w, h) != size):
        raise ValueError("Sai kích thước ảnh.")
    image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    if image is None or image.dtype != np.uint8:
        raise ValueError("Không đọc được ảnh.")
    if parts:
        if image.ndim != 2 or image.max() > len(PART_NAMES):
            raise ValueError("Mã bộ phận không hợp lệ.")
    elif mask:
        if (
            image.ndim != 2
            or min(cv2.boundingRect(image)[2:]) < 2
        ):
            raise ValueError("Mặt nạ không hợp lệ.")
    elif image.ndim != 3 or image.shape[2] not in (3, 4):
        raise ValueError("Ảnh nhân vật phải có 3 hoặc 4 kênh.")
    return image


def _joints(data, *, edited):
    if not isinstance(data, dict) or set(data) != JOINT_NAMES:
        raise ValueError("Thiếu khớp.")
    points = {}
    for name, xy in data.items():
        x, y = xy
        if not all(isinstance(v, Real) and not isinstance(v, bool) and math.isfinite(v) for v in (x, y)):
            raise ValueError("Tọa độ không hợp lệ.")
        if not (0 <= x < WORK_SIZE[0] and 0 <= y < WORK_SIZE[1]):
            raise ValueError("Khớp nằm ngoài ảnh.")
        points[name] = (float(x), float(y))
    if edited and any(points[a] == points[b] for _, a, b, *_ in BONE_TABLE):
        raise ValueError("Hai khớp trùng nhau.")
    return points


def save_character(project, scene, folder=None):
    """Mỗi lần lưu tạo bản riêng, chỉ công bố tệp khi đã ghi xong."""
    folder = Path(folder) if folder is not None else SAVED_CHARACTERS
    item = project.prepared
    data = {
        "format": "SketchMotion/1",
        "origin": project.origin,
        "photo": item.photo,
        "original": _encode(item.original),
        "mask": _encode(item.mask),
        "joints": _joints(project.joints, edited=True),
        "suggested": _joints(project.estimate.joints, edited=False),
        "uncertain": list(project.estimate.uncertain),
    }
    if item.source_alpha is not None:
        data["source_alpha"] = _encode(item.source_alpha)
    if project.part_edits is not None and project.part_edits.any():
        data["part_edits"] = _encode(project.part_edits)
    if isinstance(scene, CustomBackground):
        data["scene"] = "custom"
        data["background"] = _encode(scene.bgr)
    elif scene in SCENES:
        data["scene"] = scene
    else:
        raise ValueError("Phông nền không hợp lệ.")
    content = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf8")
    if len(content) > MAX_BYTES:
        raise ValueError("Tệp nhân vật quá lớn.")
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    source = None
    try:
        with NamedTemporaryFile(dir=folder, prefix=f"nhan-vat-{stamp}-", suffix=".tmp", delete=False) as tmp:
            source = Path(tmp.name)
            tmp.write(content)
        return source.rename(source.with_suffix(EXTENSION))
    finally:
        if source is not None:
            source.unlink(missing_ok=True)


def load_character(path):
    """Chỉ đọc dữ liệu của nhân vật. Không mở đường dẫn từ tệp hay tự bật webcam."""
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Tệp nhân vật quá lớn.")
    try:
        data = json.loads(path.read_text(encoding="utf8"))
        if data["format"] != "SketchMotion/1":
            raise ValueError
        scene = data["scene"]
        if scene == "custom":
            scene = CustomBackground(_decode(data["background"], size=STAGE_SIZE))
        elif scene not in SCENES:
            raise ValueError
        original = _decode(data["original"])
        origin = data["origin"]
        if origin not in ("draw", "file", "sample") or not isinstance(data["photo"], bool):
            raise ValueError
        if origin == "sample" and not np.array_equal(original, mochi()):
            origin = "file"
        if origin == "draw" and original.shape != (WORK_SIZE[1], WORK_SIZE[0], 3):
            raise ValueError
        item = prepare_drawing(original, data["photo"], auto_subject=False)
        mask = _decode(data["mask"], mask=True, size=WORK_SIZE)
        x, y, w, h = item.bounds
        if np.count_nonzero(mask) != np.count_nonzero(mask[y : y + h, x : x + w]):
            raise ValueError
        if item.drawing.shape[2] == 4 and np.any((mask > 0) & (item.drawing[..., 3] == 0)):
            raise ValueError
        item.mask = mask
        if "source_alpha" in data:
            item.source_alpha = _decode(data["source_alpha"], mask=True, size=original.shape[1::-1])
        edits = None
        if "part_edits" in data:
            edits = _decode(data["part_edits"], parts=True, size=WORK_SIZE)
            if np.any(edits[mask == 0]):
                raise ValueError("Nét sửa nằm ngoài nhân vật.")
        joints = _joints(data["joints"], edited=True)
        suggested = _joints(data["suggested"], edited=False)
        uncertain = tuple(data["uncertain"])
        if not set(uncertain) <= JOINT_NAMES:
            raise ValueError
        estimate = JointEstimate(suggested, "Đã lưu", "Đã khôi phục các khớp", uncertain)
        return Project(item, origin, estimate, joints, scene=scene, part_edits=edits)
    except (KeyError, TypeError, ValueError, OverflowError, RecursionError, cv2.error) as err:
        raise ValueError("Tệp nhân vật bị lỗi hoặc không đúng phiên bản.") from err
