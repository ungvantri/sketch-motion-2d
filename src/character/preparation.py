"""Dữ liệu bàn giao từ khâu nhập liệu sang chỉnh sửa, dựng xương và xuất PNG."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from src.character.background_removal import character_mask, make_bgra, make_rgba
from src.character.image_filters import (
    denoise,
    fix_lighting,
    resize_keep_ratio,
    scaled_size,
)
from src.character.image_io import save_image
from src.character.subject_mask import SubjectError, needs_subject, subject_mask

WORK_SIZE = (400, 500)  # rộng, cao theo pixel


@dataclass
class PreparedImage:
    original: np.ndarray
    drawing: np.ndarray
    cleaned: np.ndarray
    mask: np.ndarray
    scale: float
    bounds: tuple[int, int, int, int]  # x, y, rộng, cao, không gồm lề
    photo: bool
    mask_note: str = ""

    @property
    def rgba(self):
        """Dùng mặt nạ hiện tại, kể cả khi vừa tô lại hoặc xóa."""
        return make_rgba(self.drawing, self.mask)

    def export(self, folder, joints, scene, prefix="character", include_inputs=True, estimate=None):
        """Lưu ảnh, mặt nạ nhị phân và phép đổi từ ảnh nguồn đến ảnh làm việc."""
        base = Path(folder)
        if include_inputs:
            save_image(base / f"{prefix}_original.png", self.original)
            save_image(base / f"{prefix}_cleaned.png", self.cleaned)
        save_image(base / f"{prefix}_mask.png", self.mask)
        save_image(base / f"{prefix}_rgba.png", make_bgra(self.drawing, self.mask))
        coords = {k: [float(x), float(y)] for k, (x, y) in joints.items()}
        info = {
            "original_size": self.original.shape[1::-1],
            "work_size": self.drawing.shape[1::-1],
            "scale": self.scale,
            "dx": self.bounds[0],
            "dy": self.bounds[1],
            "content_xywh": self.bounds,
            "scene_size": scene,
            "photo": self.photo,
            "coordinates": "px, top-left, +x right, +y down",
            "joint_suffix_by_body_side": {"left": "_r", "right": "_l"},
        }
        if estimate is not None:
            info["joint_estimation"] = {
                "method": estimate.method,
                "initial_uncertain": list(estimate.uncertain),
                "edited": [k for k in joints if tuple(joints[k]) != tuple(estimate.joints[k])],
            }
        for name, data in (("transform", info), ("joints", coords)):
            (base / f"{prefix}_{name}.json").write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )


def prepare_image(original, photo=False, work_size=WORK_SIZE, *, auto_subject=True):
    """Dùng màu gốc khi tách chủ thể và hiển thị. Chỉ lọc bóng trên nhánh ảnh giấy."""
    drawing, scale, dx, dy = resize_keep_ratio(original, *work_size)
    w, h = scaled_size(*original.shape[1::-1], scale)
    area = np.s_[dy : dy + h, dx : dx + w]
    content = drawing[area]
    # Bỏ lề trước khi ước lượng ánh sáng. PNG có sẵn độ trong suốt dùng thẳng alpha.
    photo = photo and not (content.shape[2] == 4 and np.any(content[..., 3] < 255))
    cleaned = drawing.copy()
    if photo:
        cleaned[area] = denoise(fix_lighting(content))
    mask = np.zeros(drawing.shape[:2], np.uint8)
    result = character_mask(cleaned[area])
    note = ""
    if auto_subject and needs_subject(content, result):
        try:
            result = subject_mask(content)
            note = "Đã tách chủ thể bằng U²-NetP."
        except SubjectError as exc:
            note = str(exc)
    mask[area] = result
    return PreparedImage(original, drawing, cleaned, mask, scale, (dx, dy, w, h), photo, note)
