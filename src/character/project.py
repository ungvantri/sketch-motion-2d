"""Chuẩn bị nhân vật và giữ các chỉnh sửa khi chuyển giữa trình sửa và sân khấu."""

from dataclasses import dataclass

import numpy as np

from src.character.image_io import load_image
from src.character.mochi import MOCHI_JOINTS, mochi
from src.character.preparation import PreparedImage, prepare_image
from src.rendering.scenery import DEFAULT_SCENE
from src.rigging.image_pose import JointEstimate, estimate_joints


@dataclass
class Project:
    prepared: PreparedImage
    origin: str
    estimate: JointEstimate | None = None
    joints: dict | None = None
    scene: str = DEFAULT_SCENE
    mode: str | None = None
    source: str | None = None

    def detect(self):
        if self.origin == "sample":
            self.estimate = JointEstimate(dict(MOCHI_JOINTS), "Mochi", "Khớp của nhân vật mẫu")
        else:
            self.estimate = estimate_joints(self.prepared.drawing, self.prepared.mask)
        self.joints = self.estimate.joints.copy()


def prepare_drawing(original, photo):
    item = prepare_image(original, photo=photo)
    if item.drawing.shape[2] == 4 and not np.any(item.drawing[..., 3]):
        raise ValueError("Ảnh trong suốt hoàn toàn. Hãy chọn ảnh có nhân vật.")
    return item


def open_character(path=None, *, photo=False, auto=False):
    sample = not path
    prepared = prepare_drawing(mochi() if sample else load_image(path), photo)
    if auto and not np.any(prepared.mask):
        raise ValueError("Mặt nạ trống. Kiểm tra ảnh hoặc mở trình sửa mặt nạ.")
    project = Project(prepared, "sample" if sample else "file")
    if auto or sample:
        project.detect()
    return project
