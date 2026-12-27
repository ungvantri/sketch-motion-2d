"""Dữ liệu bàn giao từ khâu nhập liệu sang chỉnh sửa, dựng xương và xuất PNG."""

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from src.character.background_removal import (
    character_mask,
    make_bgra,
    make_rgba,
    paper_figure,
    white_canvas,
)
from src.character.image_filters import (
    denoise,
    fix_lighting,
    resize_keep_ratio,
    scaled_size,
)
from src.character.image_io import save_image
from src.character.subject_mask import SubjectError, needs_subject, subject_mask
from src.paths import OUTPUTS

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
    source_alpha: np.ndarray | None = None

    def infer_subject(self):
        """Tách trước khi thu nhỏ. Không dùng lề trắng của khung 400 × 500."""
        self.source_alpha = subject_mask(self.original)
        if self.original.shape[2] == 4 and np.array_equal(
            self.source_alpha, cv2.compare(self.original[..., 3], 0, cv2.CMP_GT)
        ):
            # Không thu nhỏ mặt nạ hai lần hoặc làm mỏng rìa PNG.
            self.source_alpha = None
            return self.line_mask()
        return self.work_alpha()

    def line_mask(self):
        """Tách nét, giữ phần áo sáng đã được xác nhận trên ảnh chụp."""
        x, y, w, h = self.bounds
        image = self.cleaned[y : y + h, x : x + w]
        lines = paper_figure(image) if self.photo else character_mask(image)
        if self.source_alpha is None or (image.shape[2] == 4 and np.any(image[..., 3] < 255)):
            return lines
        color = self.drawing[y : y + h, x : x + w, :3]
        alpha = self.work_alpha()
        bright = (color.min(axis=2) >= 125) & (np.ptp(color, axis=2) < 65)
        restore = bright & (alpha >= 192) & (lines == 0)
        lines[restore] = alpha[restore]
        # Otsu trên ảnh ngoài trời dễ nhận cả phông tối. Giữ một dải 2 px
        # cho nét sát rìa, không cho mảng phông lớn dính vào người.
        nearby = cv2.dilate(alpha, None, iterations=2)
        spill = (lines != 0) & (nearby < 32)
        if white_canvas(image):
            # Giới hạn các điểm trắng do nén JPEG ở ngoài đường viền.
            # Dùng alpha mềm đã có ở mép nhưng giữ nét tối người dùng chọn.
            fringe = bright & (lines != 0) & (alpha < 192)
            lines[fringe] = alpha[fringe]
            lines[spill] = 0
        elif spill.sum() > 0.12 * np.count_nonzero(alpha >= 128):
            lines[spill] = 0
        return lines

    def work_alpha(self):
        _, _, w, h = self.bounds
        alpha = cv2.resize(self.source_alpha, (w, h), interpolation=cv2.INTER_AREA)
        alpha[alpha < 20] = 0
        alpha[alpha >= 236] = 255
        return alpha

    def cutout(self):
        """Áp các nét sửa lên bản gốc, giữ độ phân giải ở vùng chưa sửa."""
        x, y, w, h = self.bounds
        current = self.mask[y : y + h, x : x + w]
        size = self.original.shape[1::-1]
        if self.source_alpha is not None:
            alpha = self.source_alpha.copy()
            edits = np.uint8(self.work_alpha() != current)
            if edits.any():
                changed = cv2.resize(edits, size, interpolation=cv2.INTER_NEAREST) > 0
                alpha[changed] = cv2.resize(current, size, interpolation=cv2.INTER_NEAREST)[changed]
        else:
            alpha = cv2.resize(current, size, interpolation=cv2.INTER_NEAREST)
        return make_bgra(self.original, alpha)

    def portrait(self, head, torso):
        """Cắt ảnh đầu BGRA ở độ phân giải nguồn và trả kèm chiều cao trên sân khấu."""
        h, w = head.image.shape[:2]
        if self.source_alpha is None or self.scale >= 1 or torso is None:
            return head.image, h
        dx, dy, cw, ch = self.bounds
        height, width = self.original.shape[:2]
        x, y = head.origin
        x0, x1 = np.rint((np.array([x, x + w]) - dx) * width / cw).astype(int)
        y0, y1 = np.rint((np.array([y, y + h]) - dy) * height / ch).astype(int)
        if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
            return head.image, h
        # Chỉ bỏ dải cổ áo khi thân đã che tới đó. Giữ ít nhất 3 px
        # chồng ở cổ để không tạo khoảng trống khi đầu nghiêng.
        overlap = max(0, y + h - torso.origin[1] - 3)
        # Trên hình hoạt họa, miệng thường sát mép dưới của đầu.
        # Chỉ cắt phần trùng cổ áo trên ảnh chụp.
        retain = h if white_canvas(self.original) else h - min(round(0.10 * h), overlap)
        rows = round((y1 - y0) * retain / h)
        area = np.s_[y0:y0 + rows, x0:x1]
        alpha = self.source_alpha[area].copy()
        size = (x1 - x0, y1 - y0)
        layer = cv2.resize(head.image[..., 3], size)[:rows]
        # Khôi phục cả những nét vừa tô lại trên phần nền đã bị tách nhầm.
        old = self.work_alpha()[y - dy:y - dy + h, x - dx:x - dx + w]
        restored = (head.image[..., 3] > old).astype(np.uint8)
        added = cv2.resize(restored, size, interpolation=cv2.INTER_NEAREST)[:rows] != 0
        alpha[added] = layer[added]
        # Giữ biên mịn bản gốc, giới hạn màu theo lớp đầu đã phân vùng.
        alpha[layer < 16] = 0
        if not alpha.any():
            return head.image, h
        return make_bgra(self.original[area], alpha), retain

    def save_cutout(self, folder=None):
        folder = Path(folder) if folder is not None else OUTPUTS / "cutouts"
        path = folder / f"tach-nen-{datetime.now():%Y%m%d-%H%M%S-%f}.png"
        save_image(path, self.cutout())
        return path

    @property
    def rgba(self):
        """Dùng mặt nạ hiện tại, kể cả khi vừa tô lại hoặc xóa."""
        return make_rgba(self.drawing, self.mask)

    def export(self, folder, joints, scene, prefix="character", include_inputs=True, estimate=None):
        """Lưu ảnh, mặt nạ và phép đổi từ ảnh nguồn đến ảnh làm việc."""
        base = Path(folder)
        if include_inputs:
            save_image(base / f"{prefix}_original.png", self.original)
            save_image(base / f"{prefix}_cleaned.png", self.cleaned)
            save_image(base / f"{prefix}_cutout.png", self.cutout())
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
    # Chia cho nền Gaussian trên một mảng màu phẳng sẽ biến cả mặt
    # và tất sáng thành trắng. Giữ ảnh ban đầu cho cả N lẫn Shift+N.
    canvas = photo and white_canvas(content)
    photo = photo and not canvas and not (content.shape[2] == 4 and np.any(content[..., 3] < 255))
    cleaned = drawing.copy()
    if photo:
        cleaned[area] = denoise(fix_lighting(content))
    elif canvas:
        cleaned[area] = denoise(content)
    mask = np.zeros(drawing.shape[:2], np.uint8)
    item = PreparedImage(original, drawing, cleaned, mask, scale, (dx, dy, w, h), photo)
    result = item.line_mask()
    if auto_subject and needs_subject(content, result, paper=photo):
        try:
            result = item.infer_subject()
            item.mask_note = "Đã tách nền. Nhấn S để lưu PNG ở kích thước ảnh gốc."
        except SubjectError as exc:
            item.mask_note = str(exc)
    if canvas:
        item.mask_note = "Nền trắng đã đều. Giữ màu gốc để không mất các chi tiết sáng."
    mask[area] = result
    return item
