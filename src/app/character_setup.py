"""Chuẩn bị nhân vật và giữ các chỉnh sửa khi chuyển giữa trình sửa và sân khấu."""

from dataclasses import dataclass

import numpy as np

from src.preprocessing.image_input import load_image
from src.preprocessing.pipeline import PreparedImage, prepare_image
from src.rigging.pose_model import JointEstimate, estimate_joints
from src.samples import MOCHI_JOINTS, mochi
from src.ui.scenery import DEFAULT_SCENE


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


def _prepare(original, photo):
    item = prepare_image(original, photo=photo)
    if item.drawing.shape[2] == 4 and not np.any(item.drawing[..., 3]):
        raise ValueError("Ảnh trong suốt hoàn toàn. Hãy chọn ảnh có nhân vật.")
    return item


def edit_character(screen, project=None, mask_first=True, photo=False):
    """Quay lại từ sân khấu giữ nguyên ảnh nguồn, mặt nạ và khớp đã kéo."""
    from src.ui import screens

    draft = None
    while True:
        if project is None:
            original, filtered, origin = screens.choose_character(
                screen, photo=photo, start=draft is None, previous=draft
            )
            project = Project(_prepare(original, filtered), origin)
            mask_first = True
        prepared = project.prepared
        if mask_first:
            before = prepared.mask.copy()
            mask = screens.run_mask_screen(
                screen,
                prepared.drawing,
                prepared.mask,
                prepared.bounds,
                prepared.cleaned if prepared.photo else None,
            )
            if mask is None:
                draft = prepared.original if project.origin == "draw" else None
                project = None
                continue
            if project.estimate is None or not np.array_equal(before, mask):
                prepared.mask = mask
                screens.show_detection(screen)
                project.detect()
        result = screens.run_joint_screen(
            screen, prepared.drawing, prepared.mask, project.joints, project.estimate
        )
        if result is not None:
            project.joints = result
            return project
        mask_first = True


def open_character(args):
    sample = not args.image
    prepared = _prepare(mochi() if sample else load_image(args.image), args.photo)
    if args.auto and not np.any(prepared.mask):
        raise ValueError("Mặt nạ trống. Kiểm tra ảnh hoặc mở trình sửa mặt nạ.")
    project = Project(prepared, "sample" if sample else "file")
    if args.auto or args.sample:
        project.detect()
    return project
